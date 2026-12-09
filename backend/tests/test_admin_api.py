from django.test import TestCase
from rest_framework.test import APIClient

from apps.accounts.models import User
from apps.audit.models import AuditLog
from apps.audit.services import record
from apps.organizations.models import Membership, Organization, Role


class AdminApiTests(TestCase):
    def setUp(self):
        self.owner = User.objects.create_user(
            email="admin@example.com", password="Str0ngPass!123"
        )
        self.employee = User.objects.create_user(
            email="member@example.com", password="Str0ngPass!123"
        )
        owner_role = Role.objects.get(codename="owner", organization=None)
        self.viewer_role = Role.objects.get(codename="viewer", organization=None)
        self.org = Organization.objects.create(
            name="Org", slug="org", owner=self.owner
        )
        Membership.objects.create(
            user=self.owner, organization=self.org, role=owner_role
        )
        self.membership = Membership.objects.create(
            user=self.employee, organization=self.org, role=self.viewer_role
        )
        client = APIClient()
        login = client.post(
            "/api/v1/auth/login",
            {"email": self.owner.email, "password": "Str0ngPass!123"},
            format="json",
        )
        client.credentials(HTTP_AUTHORIZATION=f"Bearer {login.data['access']}")
        self.client = client
        self.headers = {"X-Organization-Id": str(self.org.id)}

    def test_owner_can_change_member_role(self):
        response = self.client.patch(
            f"/api/v1/memberships/{self.membership.id}",
            {"role": str(self.viewer_role.id), "is_active": True},
            format="json",
            headers=self.headers,
        )
        self.assertEqual(response.status_code, 200, response.data)

    def test_audit_log_endpoint_is_scoped(self):
        record(self.org, "settings.manage", "Organization", self.org.id, actor=self.owner)
        response = self.client.get("/api/v1/audit-logs", headers=self.headers)
        self.assertEqual(response.status_code, 200)
        self.assertTrue(
            any(row["action"] == "settings.manage" for row in response.data["results"])
        )
        self.assertEqual(AuditLog.objects.count(), 1)

    def test_organization_settings_requires_permission(self):
        response = self.client.patch(
            f"/api/v1/organizations/{self.org.id}",
            {"name": "Renamed"},
            format="json",
            headers=self.headers,
        )
        self.assertEqual(response.status_code, 200, response.data)
