from rest_framework import permissions
from families.models import Membership

class HasChildPermission(permissions.BasePermission):
    """
    Custom Permission:
    - Lists: Users see only children from their families (handled by get_queryset).
    - Details/Edit: Users must be a member of the child's family.
    """

    def has_object_permission(self, request, view, obj):
        # 'obj' is the Child instance
        # We check if the requesting user has a Membership in the child's family
        return Membership.objects.filter(
            user=request.user, 
            family=obj.family
        ).exists()

