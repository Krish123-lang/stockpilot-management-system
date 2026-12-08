from django.test import TestCase
from rest_framework.test import APIClient

from apps.accounts.models import User

from ..models import Membership, Organization, Role


class OrganizationIsolationTests(TestCase):
    def setUp(self):
        self.user_a = User.objects.create_user(
            email="a@example.com", password="Str0ngPass!123"
        )
        self.user_b = User.objects.create_user(
            email="b@example.com", password="Str0ngPass!123"
        )
        self.owner_role = Role.objects.get(codename="owner", organization=None)
        self.org_a = Organization.objects.create(
            name="Org A", slug="org-a", owner=self.user_a
        )
        self.org_b = Organization.objects.create(
            name="Org B", slug="org-b", owner=self.user_b
        )
        Membership.objects.create(
            user=self.user_a, organization=self.org_a, role=self.owner_role
        )
        Membership.objects.create(
            user=self.user_b, organization=self.org_b, role=self.owner_role
        )

    def _client_for(self, user):
        client = APIClient()
        response = client.post(
            "/api/v1/auth/login",
            {"email": user.email, "password": "Str0ngPass!123"},
            format="json",
        )
        self.assertEqual(response.status_code, 200)
        client.credentials(HTTP_AUTHORIZATION=f"Bearer {response.data['access']}")
        return client

    def test_user_only_lists_own_organizations(self):
        client = self._client_for(self.user_a)
        response = client.get("/api/v1/organizations")
        self.assertEqual(response.status_code, 200)
        ids = {item["id"] for item in response.data}
        self.assertEqual(ids, {str(self.org_a.id)})

    def test_other_organization_detail_is_not_found(self):
        client = self._client_for(self.user_a)
        response = client.get(
            f"/api/v1/organizations/{self.org_b.id}",
            headers={"X-Organization-Id": str(self.org_a.id)},
        )
        self.assertEqual(response.status_code, 404)

    def test_membership_list_requires_matching_header(self):
        client = self._client_for(self.user_a)
        response = client.get(
            "/api/v1/memberships",
            headers={"X-Organization-Id": str(self.org_b.id)},
        )
        self.assertEqual(response.status_code, 401)

    def test_owner_can_list_members_of_own_organization(self):
        client = self._client_for(self.user_a)
        response = client.get(
            "/api/v1/memberships",
            headers={"X-Organization-Id": str(self.org_a.id)},
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)
