from django.test import TestCase
from rest_framework.test import APIClient

from apps.accounts.models import User
from apps.organizations.models import Membership, Organization, Role

from ..models import StorageLocation, Warehouse


class WarehouseApiTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email="warehouse@example.com", password="Str0ngPass!123"
        )
        self.other = User.objects.create_user(
            email="other2@example.com", password="Str0ngPass!123"
        )
        self.owner_role = Role.objects.get(codename="owner", organization=None)
        self.org_a = Organization.objects.create(
            name="Org A", slug="org-a", owner=self.user
        )
        self.org_b = Organization.objects.create(
            name="Org B", slug="org-b", owner=self.other
        )
        Membership.objects.create(
            user=self.user, organization=self.org_a, role=self.owner_role
        )
        Membership.objects.create(
            user=self.other, organization=self.org_b, role=self.owner_role
        )
        self.client = self._client_for(self.user)
        self.headers_a = {"X-Organization-Id": str(self.org_a.id)}

    def _client_for(self, user):
        client = APIClient()
        login = client.post(
            "/api/v1/auth/login",
            {"email": user.email, "password": "Str0ngPass!123"},
            format="json",
        )
        client.credentials(HTTP_AUTHORIZATION=f"Bearer {login.data['access']}")
        return client

    def test_create_warehouse_creates_default_location(self):
        response = self.client.post(
            "/api/v1/warehouses",
            {"name": "Main warehouse", "code": "MAIN", "city": "Lagos"},
            format="json",
            headers=self.headers_a,
        )
        self.assertEqual(response.status_code, 201, response.data)
        warehouse = Warehouse.objects.get(organization=self.org_a, code="MAIN")
        self.assertEqual(warehouse.locations.count(), 1)
        self.assertEqual(warehouse.locations.first().code, "DEFAULT")

    def test_cross_tenant_warehouse_is_hidden(self):
        Warehouse.objects.create(
            organization=self.org_a, name="A warehouse", code="AWH"
        )
        Warehouse.objects.create(
            organization=self.org_b, name="B secret warehouse", code="BWH"
        )
        response = self.client.get("/api/v1/warehouses", headers=self.headers_a)
        self.assertEqual(response.status_code, 200)
        names = [item["name"] for item in response.data["results"]]
        self.assertIn("A warehouse", names)
        self.assertNotIn("B secret warehouse", names)

    def test_location_create_requires_own_warehouse(self):
        warehouse_a = Warehouse.objects.create(
            organization=self.org_a, name="A warehouse", code="AWH"
        )
        response = self.client.post(
            f"/api/v1/warehouses/{warehouse_a.id}/locations",
            {"name": "Rack 1", "code": "R1"},
            format="json",
            headers=self.headers_a,
        )
        self.assertEqual(response.status_code, 201, response.data)
        self.assertTrue(
            StorageLocation.objects.filter(warehouse=warehouse_a, code="R1").exists()
        )
