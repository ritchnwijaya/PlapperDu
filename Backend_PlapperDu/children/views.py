"""
Child profile management views.

Children belong to a Family.  Access is scoped to the user's family
memberships, and mutations require the appropriate role permissions
(add_child, change_child, delete_child).
"""

from rest_framework import viewsets, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.exceptions import ValidationError, PermissionDenied
from rest_framework.decorators import action

from .models import Child
from .serializers import ChildSerializer
from families.models import Membership


class ChildViewSet(viewsets.ModelViewSet):
    """
    CRUD viewset for child profiles.

    list       - Returns children from all families the user belongs to.
    create     - Creates a child in the specified (or default) family.
    update     - Partial update of child fields (name, birthdate, etc.).
    destroy    - Deletes a child and reassigns active-child pointers.
    set_active - Sets this child as the user's currently selected child.
    """
    serializer_class = ChildSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        """
        SAFE QUERY: Avoids the complex join error (ValueError: Must be Family instance).
        """
        # 1. Get the IDs of families where this user is a member
        family_ids = Membership.objects.filter(
            user=self.request.user
        ).values_list('family_id', flat=True)

        # 2. Return children in those families
        return Child.objects.filter(family_id__in=family_ids)

    def perform_create(self, serializer):
        """
        Assigns the child to the specified family (or default one) if authorized.
        """
        user = self.request.user
        # 1. Determine which family to use
        # The serializer has already validated that 'family' (mapped from family_id) exists if provided.
        # We access it from validated_data.
        target_family = serializer.validated_data.get('family')

        if target_family:
            # User explicitly selected a family. Check membership in THAT family.
            membership = Membership.objects.filter(user=user, family=target_family).first()
            if not membership:
                raise PermissionDenied("You are not a member of the selected family.")
        else:
            # Fallback: Use the user's first family (legacy behavior / default)
            membership = Membership.objects.filter(user=user).first()
            if not membership:
                raise ValidationError({"detail": "You must belong to a family to create a child."})
            target_family = membership.family

        # 2. Permission Check: Does this role allow adding children?
        if not membership.has_perm('add_child'):
            raise PermissionDenied("You do not have permission to add children to this family.")

        # 3. Save the child linked to that family
        child = serializer.save(family=target_family)

        # 4. Auto-set as active if it's the first child
        if target_family.children.count() == 1 or not membership.current_child:
            membership.current_child = child
            membership.save()

    def perform_destroy(self, instance):
        """
        Checks if the user has permission to delete this child.
        """
        user = self.request.user
        # 1. Find the membership for the child's family
        membership = Membership.objects.filter(user=user, family=instance.family).first()

        # 2. Permission Check
        if not membership or not membership.has_perm('delete_child'):
            raise PermissionDenied("You do not have permission to delete children in this family.")

        # Find another child to be active (if any) before deleting
        next_child = instance.family.children.exclude(id=instance.id).first()
        
        # Keep track of memberships that need updating
        affected_memberships_ids = list(Membership.objects.filter(current_child=instance).values_list('id', flat=True))

        # 3. Delete
        instance.delete()
        
        # 4. Reassign active child for affected users
        if next_child and affected_memberships_ids:
            Membership.objects.filter(id__in=affected_memberships_ids).update(current_child=next_child)

    @action(detail=True, methods=['post'], url_path='set-active')
    def set_active(self, request, pk=None):
        """
        Sets the current child pointer for this user in this family.
        Refactored: Now updates user-scope state (Membership.current_child) 
        instead of global state (Child.is_active).
        """
        child = self.get_object()
        user = self.request.user
        
        # 1. Verify user belongs to this child's family
        membership = Membership.objects.filter(user=user, family=child.family).first()
        if not membership:
            raise PermissionDenied("You do not have access to this family.")

        # 2. Update the pointer
        membership.current_child = child
        membership.save()

        # 3. Return the updated child data
        serializer = self.get_serializer(child)
        return Response(serializer.data, status=status.HTTP_200_OK)

