"""
Family management views.

Provides CRUD for families, membership operations (join, leave, invite,
role changes), and automatic cleanup of empty families + orphaned children.
"""

from rest_framework import viewsets, status, views, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.exceptions import PermissionDenied, ValidationError, NotFound
from django.shortcuts import get_object_or_404
from django.db import transaction
from django.db.models import F


from .models import Family, Membership, FamilyRole, FamilyInvite
from .serializers import (
    FamilySerializer,
    CreateInviteSerializer,
    FamilyRoleSerializer,
    MembershipRoleUpdateSerializer,
    MembershipSerializer,
)
from .services import cleanup_orphaned_family

# --- PERMISSIONS ---

class IsFamilyMember(permissions.BasePermission):
    """Allows access if user is in the family."""
    def has_object_permission(self, request, view, obj):
        return Membership.objects.filter(user=request.user, family=obj).exists()

class IsFamilyAdmin(permissions.BasePermission):
    """
    Allows access only if the user's ROLE in this family 
    has the specific permission to invite others.
    """
    def has_object_permission(self, request, view, obj):
        try:
            membership = Membership.objects.select_related('role').get(user=request.user, family=obj)
        except Membership.DoesNotExist:
            return False

        return membership.role.permissions.filter(codename='add_familyinvite').exists()


# --- VIEWSETS ---

class FamilyViewSet(viewsets.ModelViewSet):
    """
    CRUD viewset for families.

    list/retrieve  - Returns only families the user belongs to.
    create         - Creates a family and auto-assigns the user as Leader.
    invite         - Generates an invite code for the active family.
    leave          - Removes the user from a family (with Leader validation).
    member_detail  - Change role or remove another member.
    set_active     - Marks a family as the user's active session family.
    roles          - Lists all available family roles.
    """
    serializer_class = FamilySerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        """Return only families where the authenticated user has a membership."""
        return Family.objects.filter(members=self.request.user)

    def get_permissions(self):
        if self.action == 'create_invite':
            return [permissions.IsAuthenticated(), IsFamilyAdmin()]
        if self.action in ['retrieve', 'list']:
            return [permissions.IsAuthenticated(), IsFamilyMember()]
        return super().get_permissions()

    @action(detail=False, methods=['get'])
    def roles(self, request):
        roles = FamilyRole.objects.all()
        serializer = FamilyRoleSerializer(roles, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'], url_path='set-active')
    def set_active(self, request, pk=None):
        """
        Sets this family as the active session family for the user.
        """
        family = self.get_object() # Ensures user is a member via get_queryset/permissions
        
        request.user.active_family = family
        request.user.save()
        
        return Response({'status': 'active family updated', 'id': family.id})

    @transaction.atomic
    def perform_create(self, serializer):
        """
        When a User creates a Family, they automatically become the LEADER.
        """
        family = serializer.save()
        
        # 1. Fetch the Leader Role
        admin_role = FamilyRole.objects.get_default_admin_role()
        
        # 2. Create the Membership
        Membership.objects.create(
            user=self.request.user,
            family=family,
            role=admin_role
        )

    @action(detail=True, methods=['post'], url_path='invite')
    def create_invite(self, request, pk=None):
        """
        Endpoint: POST /families/{id}/invite/
        Payload: { "role_id": 2 }
        """
        if not Family.objects.filter(pk=pk).exists():
             raise NotFound(f"Family {pk} does not exist.")
        
        if not Family.objects.filter(pk=pk, members=request.user).exists():
             # This is likely where it fails
             raise NotFound(f"Family {pk} found, but user {request.user.id} ({request.user.username}) is not a member.")

        family = self.get_object()

        serializer = CreateInviteSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        role_id = serializer.validated_data['role_id']
        role = get_object_or_404(FamilyRole, id=role_id)

        invite = FamilyInvite.objects.create(
            family=family,
            role=role,
            created_by=request.user
        )

        return Response({
            "code": invite.code,
            "role": role.name,
            "expires_at": invite.expires_at
        }, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=['post'], url_path='leave')
    def leave_family(self, request, pk=None):
        """
        Remove the requesting user from a family.

        POST /api/v1/families/{id}/leave/

        Guards:
        - A Leader cannot leave if they are the only Leader and other members
          exist (they must transfer leadership first).

        Side-effects:
        - If the family has zero members after leaving, the family and all its
          children are deleted via cleanup_orphaned_family().
        - The user's active_family is reassigned to the next available family.
        """
        family = self.get_object()
        membership = Membership.objects.filter(user=request.user, family=family).first()
        if not membership:
            raise PermissionDenied("You are not a member of this family.")

        if membership.role and membership.role.name == 'Leader':
            other_leader_exists = Membership.objects.filter(
                family=family,
                role__name='Leader'
            ).exclude(user=request.user).exists()
            if not other_leader_exists:
                raise ValidationError({
                    "detail": "You must assign another leader before leaving this family."
                })

        with transaction.atomic():
            membership.delete()

            # If no members remain, delete orphaned children and the family.
            cleanup_orphaned_family(family)

            if request.user.active_family_id == family.id:
                next_membership = (
                    Membership.objects.filter(user=request.user)
                    .select_related('family')
                    .first()
                )
                request.user.active_family = next_membership.family if next_membership else None
                request.user.save(update_fields=['active_family'])

            remaining_count = Membership.objects.filter(user=request.user).count()

        return Response(
            {
                "has_family": remaining_count > 0,
                "family_count": remaining_count,
                "active_family_id": request.user.active_family_id,
            },
            status=status.HTTP_200_OK
        )

    @action(detail=True, methods=['patch', 'delete'], url_path='members/(?P<member_id>[^/.]+)')
    def member_detail(self, request, pk=None, member_id=None):
        """
        Manage a single family member.

        PATCH  /api/v1/families/{id}/members/{mid}/  - Change member's role.
        DELETE /api/v1/families/{id}/members/{mid}/  - Remove member from family.

        Requires change_family or delete_family permission.
        Users cannot modify or remove themselves through this endpoint.
        After removing a member, cleanup_orphaned_family() is called.
        """
        family = self.get_object()
        actor = Membership.objects.select_related('role').filter(
            user=request.user,
            family=family
        ).first()

        if not actor or not (
            actor.has_perm('change_family') or actor.has_perm('delete_family')
        ):
            raise PermissionDenied("You do not have permission to manage family members.")

        membership = get_object_or_404(Membership, id=member_id, family=family)
        if membership.user_id == request.user.id:
            message = (
                "You cannot remove yourself."
                if request.method == 'DELETE'
                else "You cannot change your own role."
            )
            raise ValidationError({"detail": message})

        if request.method == 'DELETE':
            membership.delete()
            # If no members remain, delete orphaned children and the family.
            cleanup_orphaned_family(family)
            return Response(status=status.HTTP_204_NO_CONTENT)

        serializer = MembershipRoleUpdateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        role = get_object_or_404(FamilyRole, id=serializer.validated_data['role_id'])

        membership.role = role
        membership.save(update_fields=['role'])

        return Response(MembershipSerializer(membership).data, status=status.HTTP_200_OK)


class JoinFamilyView(views.APIView):
    """
    Endpoint: POST /families/join/
    Payload: { "code": "ABC1234" }
    """
    permission_classes = [permissions.IsAuthenticated]

    @transaction.atomic
    def post(self, request):
        code = request.data.get('code')
        if not code:
            raise ValidationError({"code": "Invite code is required."})

        try:
            # Lock the invite row so concurrent joins cannot over-consume max_uses.
            invite = FamilyInvite.objects.select_for_update().get(code=code)
        except FamilyInvite.DoesNotExist:
            raise NotFound("Invalid invite code.")

        if not invite.is_valid():
            # Expired/revoked/consumed tokens should not stay in the database.
            invite.delete()
            raise ValidationError({"code": "This invite has expired or is invalid."})

        if Membership.objects.filter(user=request.user, family=invite.family).exists():
            return Response(
                {"message": "You are already a member of this family."}, 
                status=status.HTTP_200_OK
            )

        Membership.objects.create(
            user=request.user,
            family=invite.family,
            role=invite.role
        )

        # F-expression increments in SQL to avoid lost updates under concurrency.
        invite.uses = F('uses') + 1
        invite.save()

        # Remove the token immediately once it can no longer be used.
        invite.refresh_from_db(fields=['uses', 'max_uses'])
        if invite.uses >= invite.max_uses:
            invite.delete()
        
        # Refresh from DB to get the actual int value if you needed to return it, 
        # but here we just return family data.

        # Return the family data
        serializer = FamilySerializer(invite.family)
        return Response(serializer.data, status=status.HTTP_200_OK)

