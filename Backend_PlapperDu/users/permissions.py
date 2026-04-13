from rest_framework import permissions
from .models import Membership

class IsFamilyMember(permissions.BasePermission):
    """
    Allows access only to users who are members of the family object being accessed.
    Assumes the View is working with a 'Family' object or has 'family_id' in kwargs.
    """
    def has_object_permission(self, request, view, obj):
        # 1. Read Permissions (GET, HEAD, OPTIONS)
        # Check if the user has a Membership for this specific family
        return Membership.objects.filter(
            user=request.user, 
            family=obj
        ).exists()

class IsFamilyAdmin(permissions.BasePermission):
    """
    Allows access only if the user has a Role with 'is_admin' or specific admin permissions.
    """
    def has_object_permission(self, request, view, obj):
        # Look up the membership
        try:
            membership = Membership.objects.select_related('role').get(
                user=request.user, 
                family=obj
            )
            # Check for a specific permission codename in their Role
            # For example, let's say Admin role has 'can_manage_family' permission
            return membership.role.permissions.filter(codename='can_manage_family').exists()
        except Membership.DoesNotExist:
            return False

