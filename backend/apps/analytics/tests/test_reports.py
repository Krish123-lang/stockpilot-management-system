from decimal import Decimal

from django.test import TestCase
from rest_framework.test import APIClient

from apps.accounts.models import User
from apps.inventory.services import receive_stock
from apps.organizations.models import Membership, Organization, Role
from apps.products.models import Category, Product, ProductVariant
from apps.suppliers.models import Supplier
from apps.warehouses.models import StorageLocation, Warehouse

from .. import selectors, services


class ReportTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email="reports@example.com", password="Str0ngPass!123"
        )
        role = Role.objects.get(codename="owner", organization=None)
        self.org = Organization.objects.create(name="Org", slug="org", owner=self.user)
        Membership.objects.create(user=self.user, organization=self.org, role=role)

        category = Category.objects.create(
            organization=self.org, name="Electronics", code="ELEC"
        )
        self.variant = ProductVariant.objects.create(
            organization=self.org,
            product=Product.objects.create(
                organization=self.org, name="Laptop", category=category
            ),
            name="16GB",
            sku="REP16",
        )
        self.warehouse = Warehouse.objects.create(
            organization=self.org, name="Main", code="MAIN"
        )
        self.location = StorageLocation.objects.create(
            organization=self.org, warehouse=self.warehouse, name="Default", code="DEFAULT"
        )
        Supplier.objects.create(organization=self.org, name="Acme", code="ACME")
        receive_stock(
            self.org,
            variant=self.variant,
            warehouse=self.warehouse,
            location=self.location,
            quantity=Decimal("10"),
            unit_cost=Decimal("50"),
            performed_by=self.user,
        )
        client = APIClient()
        login = client.post(
            "/api/v1/auth/login",
            {"email": self.user.email, "password": "Str0ngPass!123"},
            format="json",
        )
        client.credentials(HTTP_AUTHORIZATION=f"Bearer {login.data['access']}")
        self.client = client
        self.headers = {"X-Organization-Id": str(self.org.id)}

    def test_stock_valuation_uses_real_balances(self):
        rows = selectors.stock_valuation(self.org)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["sku"], "REP16")
        self.assertEqual(rows[0]["valuation"], "500.00")

    def test_exports_return_files(self):
        rows = selectors.stock_valuation(self.org)
        self.assertEqual(services.to_csv(rows, "valuation").status_code, 200)
        self.assertEqual(services.to_xlsx(rows, "valuation").status_code, 200)
        self.assertEqual(services.to_pdf(rows, "valuation").status_code, 200)

    def test_report_api_and_export(self):
        response = self.client.get(
            "/api/v1/reports/view?report=stock_valuation", headers=self.headers
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["count"], 1)

        response = self.client.get(
            "/api/v1/reports/view?report=stock_valuation&export=csv",
            headers=self.headers,
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn("text/csv", response["Content-Type"])

    def test_dashboard(self):
        response = self.client.get(
            "/api/v1/reports/dashboard", headers=self.headers
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["total_products"], 1)
        self.assertEqual(response.data["inventory_value"], "500.00")
        self.assertIn("monthly_purchasing", response.data)

    def test_unknown_report(self):
        response = self.client.get(
            "/api/v1/reports/view?report=unknown", headers=self.headers
        )
        self.assertEqual(response.status_code, 404)
