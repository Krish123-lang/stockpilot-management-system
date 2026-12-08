from django.core.exceptions import ValidationError
from django.test import TestCase
from rest_framework.test import APIClient

from apps.accounts.models import User
from apps.organizations.models import Membership, Organization, Role
from apps.products.models import Category, Product, ProductVariant

from ..models import Supplier, SupplierProduct
from ..services import add_supplier_product, archive_supplier


class SupplierTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email="supplier@example.com", password="Str0ngPass!123"
        )
        self.other = User.objects.create_user(
            email="other4@example.com", password="Str0ngPass!123"
        )
        role = Role.objects.get(codename="owner", organization=None)
        self.viewer_role = Role.objects.get(codename="viewer", organization=None)
        self.org = Organization.objects.create(name="Org", slug="org", owner=self.user)
        self.other_org = Organization.objects.create(
            name="Other", slug="other", owner=self.other
        )
        Membership.objects.create(user=self.user, organization=self.org, role=role)
        Membership.objects.create(user=self.other, organization=self.other_org, role=role)
        self.client = self._client_for(self.user)
        self.headers = {"X-Organization-Id": str(self.org.id)}

        category = Category.objects.create(
            organization=self.org, name="Electronics", code="ELEC"
        )
        self.variant = ProductVariant.objects.create(
            organization=self.org,
            product=Product.objects.create(
                organization=self.org, name="Laptop", category=category
            ),
            name="16GB",
            sku="SUP16",
        )

    def _client_for(self, user):
        client = APIClient()
        login = client.post(
            "/api/v1/auth/login",
            {"email": user.email, "password": "Str0ngPass!123"},
            format="json",
        )
        client.credentials(HTTP_AUTHORIZATION=f"Bearer {login.data['access']}")
        return client

    def test_create_supplier(self):
        response = self.client.post(
            "/api/v1/suppliers",
            {
                "name": "Acme Supplies",
                "code": "ACME",
                "email": "sales@acme.test",
                "payment_terms_days": 30,
                "lead_time_days": 7,
            },
            format="json",
            headers=self.headers,
        )
        self.assertEqual(response.status_code, 201, response.data)
        self.assertEqual(Supplier.objects.filter(organization=self.org).count(), 1)

    def test_cross_tenant_suppliers_are_hidden(self):
        Supplier.objects.create(organization=self.org, name="A supplier", code="A")
        Supplier.objects.create(organization=self.other_org, name="B secret", code="B")
        response = self.client.get("/api/v1/suppliers", headers=self.headers)
        names = [item["name"] for item in response.data["results"]]
        self.assertIn("A supplier", names)
        self.assertNotIn("B secret", names)

    def test_viewer_cannot_create_supplier(self):
        Membership.objects.filter(user=self.user, organization=self.org).update(
            role=self.viewer_role
        )
        response = self.client.post(
            "/api/v1/suppliers",
            {"name": "No access", "code": "NO"},
            format="json",
            headers=self.headers,
        )
        self.assertEqual(response.status_code, 403)

    def test_archive_supplier_keeps_record(self):
        supplier = Supplier.objects.create(
            organization=self.org, name="Old", code="OLD"
        )
        response = self.client.post(
            f"/api/v1/suppliers/{supplier.id}/archive", headers=self.headers
        )
        self.assertEqual(response.status_code, 200)
        supplier.refresh_from_db()
        self.assertEqual(supplier.status, Supplier.STATUS_INACTIVE)
        self.assertTrue(Supplier.objects.filter(pk=supplier.pk).exists())

    def test_preferred_product_is_unique_per_variant(self):
        supplier_a = Supplier.objects.create(
            organization=self.org, name="A", code="A"
        )
        supplier_b = Supplier.objects.create(
            organization=self.org, name="B", code="B"
        )
        first = add_supplier_product(
            self.org, supplier_a, self.variant, unit_price=100, is_preferred=True
        )
        second = add_supplier_product(
            self.org, supplier_b, self.variant, unit_price=90, is_preferred=True
        )
        first.refresh_from_db()
        self.assertFalse(first.is_preferred)
        self.assertTrue(second.is_preferred)
        self.assertEqual(
            SupplierProduct.objects.filter(variant=self.variant, is_preferred=True).count(),
            1,
        )

    def test_cross_tenant_supplier_cannot_be_linked(self):
        supplier = Supplier.objects.create(
            organization=self.other_org, name="B", code="B"
        )
        with self.assertRaises(ValidationError):
            add_supplier_product(self.org, supplier, self.variant)
