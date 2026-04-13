"""
Family domain models.

Core entities:
- FamilyRole  – Permission template (Leader / Editor / Viewer).
- Family      – Groups users; children belong to a family.
- Membership  – Links User + Family + Role (unique per user/family pair).
- FamilyInvite – Shareable invite code with role, expiry, and use-limit.

When a family has zero remaining members, it should be deleted along with
its children.  This cleanup is performed by cleanup_orphaned_families()
in families.views.
"""

from django.db import models
from django.conf import settings
from django.utils import timezone
from django.utils.crypto import get_random_string

from django.contrib.auth.models import Permission


class FamilyRoleManager(models.Manager):
    def seed_roles(self):
        roles_config = {
            "Leader": [
                ('view_familyinvite', 'families'),
                ('add_familyinvite', 'families'),
                ('change_family', 'families'),
                ('delete_family', 'families'),
                ('add_child', 'children'),
                ('change_child', 'children'),
                ('delete_child', 'children'),
                ('add_assessmenthistory', 'assessments'),
                ('view_assessmenthistory', 'assessments'),
                ('add_diaryentry', 'diary'),
            ],
            "Editor": [
                ('view_familyinvite', 'families'),
                ('add_child', 'children'),
                ('change_child', 'children'),
                ('view_assessmenthistory', 'assessments'),
                ('add_diaryentry', 'diary'),
            ],
            "Viewer": [
                ('view_family', 'families'),
                ('view_child', 'children'),
                ('view_assessmenthistory', 'assessments'),
                ('add_diaryentry', 'diary'),
            ]
        }

        created_roles = []
        for role_name, perms in roles_config.items():
            role, created = self.get_or_create(name=role_name)
            # Re-seeding is idempotent: reset permissions before re-assigning.
            role.permissions.clear()
            
            for codename, app_label in perms:
                try:
                    perm = Permission.objects.get(codename=codename, content_type__app_label=app_label)
                    role.permissions.add(perm)
                except Permission.DoesNotExist:
                    continue
            created_roles.append(role)
        
        return created_roles

    def get_default_admin_role(self):
        role, _ = self.get_or_create(name="Leader")
        return role
    
class FamilyRole(models.Model):
    """
    Bundles standard Django permissions but scopes them to a Family.
    Example: 'Family Admin', 'Child', 'Nanny'
    """
    # Roles are shared templates (e.g., Leader, Editor, Viewer).
    name = models.CharField(max_length=50)

    # Link role templates to Django's native permission set.
    permissions = models.ManyToManyField(Permission, blank=True)

    objects = FamilyRoleManager()

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name

class Family(models.Model):
    name = models.CharField(max_length=100)
    created_at = models.DateTimeField(auto_now_add=True)
    
    members = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        through='Membership',
        related_name='families'
    )

    class Meta:
        verbose_name = "Family"
        verbose_name_plural = "Families"

    def __str__(self):
        return self.name

class Membership(models.Model):
    """
    The Link: User + Family + Role.
    This is where we check permissions!
    """
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='memberships')
    family = models.ForeignKey(Family, on_delete=models.CASCADE, related_name='memberships')
    role = models.ForeignKey(FamilyRole, on_delete=models.PROTECT)
    
    # Tracks which child profile this member currently has selected.
    current_child = models.ForeignKey(
        'children.Child', 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True,
        related_name='memberships_active'
    )
    
    joined_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'family')

    def __str__(self):
        return f"{self.user} in {self.family} as {self.role}"
    
    def has_perm(self, perm_codename):
        """
        Check a permission codename in the context of this family membership.
        """
        return self.role.permissions.filter(codename=perm_codename).exists()

def _default_invite_code():
    return get_random_string(8).upper()

class FamilyInvite(models.Model):
    code = models.CharField(max_length=16, unique=True, default=_default_invite_code)
    
    family = models.ForeignKey(Family, on_delete=models.CASCADE, related_name='invites')
    role = models.ForeignKey(FamilyRole, on_delete=models.CASCADE) 
    
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='created_invites'
    )
    
    email = models.EmailField(blank=True, null=True) 
    expires_at = models.DateTimeField(blank=True, null=True)
    max_uses = models.PositiveIntegerField(default=1)
    uses = models.PositiveIntegerField(default=0)
    revoked = models.BooleanField(default=False)
    
    created_at = models.DateTimeField(auto_now_add=True)

    def is_valid(self):
        # Validity is evaluated at read time to support revoke/expiry/use-limit checks.
        if self.revoked:
            return False
        if self.expires_at and timezone.now() > self.expires_at:
            return False
        if self.uses >= self.max_uses:
            return False
        return True

    def __str__(self):
        return f"Invite {self.code} for {self.family} ({self.role})"

