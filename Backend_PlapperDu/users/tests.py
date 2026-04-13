from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.test import APITestCase

from children.models import Child
from families.models import Family, FamilyRole, Membership


class MeDeleteCleanupTests(APITestCase):
    me_url = "/api/v1/users/me/"

    @classmethod
    def setUpTestData(cls):
        cls.leader_role = FamilyRole.objects.create(name="Leader")
        cls.editor_role = FamilyRole.objects.create(name="Editor")

    def _create_user(self, username: str):
        return get_user_model().objects.create_user(
            username=username,
            email=f"{username}@example.com",
            password="test-pass-123",
            is_active=True,
        )

    def test_delete_profile_removes_children_when_family_becomes_empty(self):
        owner = self._create_user("owner_only")
        solo_family = Family.objects.create(name="Solo Family")
        Membership.objects.create(user=owner, family=solo_family, role=self.leader_role)
        child = Child.objects.create(name="Solo Kid", family=solo_family)

        self.client.force_authenticate(user=owner)
        response = self.client.delete(self.me_url)

        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(get_user_model().objects.filter(id=owner.id).exists())
        self.assertFalse(Family.objects.filter(id=solo_family.id).exists())
        self.assertFalse(Child.objects.filter(id=child.id).exists())

    def test_delete_profile_keeps_children_when_family_still_has_members(self):
        owner = self._create_user("owner_shared")
        other_member = self._create_user("other_shared")
        shared_family = Family.objects.create(name="Shared Family")

        Membership.objects.create(user=owner, family=shared_family, role=self.editor_role)
        Membership.objects.create(user=other_member, family=shared_family, role=self.leader_role)
        child = Child.objects.create(name="Shared Kid", family=shared_family)

        self.client.force_authenticate(user=owner)
        response = self.client.delete(self.me_url)

        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(get_user_model().objects.filter(id=owner.id).exists())
        self.assertTrue(Family.objects.filter(id=shared_family.id).exists())
        self.assertTrue(Child.objects.filter(id=child.id).exists())
        self.assertEqual(Membership.objects.filter(family=shared_family).count(), 1)

    def test_delete_profile_only_removes_children_in_families_with_zero_members(self):
        owner = self._create_user("owner_mixed")
        other_member = self._create_user("other_mixed")

        orphaned_family = Family.objects.create(name="Orphaned Family")
        shared_family = Family.objects.create(name="Mixed Shared Family")

        Membership.objects.create(user=owner, family=orphaned_family, role=self.leader_role)
        Membership.objects.create(user=owner, family=shared_family, role=self.editor_role)
        Membership.objects.create(user=other_member, family=shared_family, role=self.leader_role)

        orphaned_child = Child.objects.create(name="Orphaned Kid", family=orphaned_family)
        shared_child = Child.objects.create(name="Shared Kid", family=shared_family)

        self.client.force_authenticate(user=owner)
        response = self.client.delete(self.me_url)

        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Family.objects.filter(id=orphaned_family.id).exists())
        self.assertFalse(Child.objects.filter(id=orphaned_child.id).exists())

        self.assertTrue(Family.objects.filter(id=shared_family.id).exists())
        self.assertTrue(Child.objects.filter(id=shared_child.id).exists())

