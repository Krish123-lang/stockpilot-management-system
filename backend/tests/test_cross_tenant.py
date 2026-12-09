from decimal import Decimal

from django.test import TestCase
from rest_framework.test import APIClient

from apps.accounts.models import User
from apps.inventory.models import StockMovement
from apps.notifications.services import notify
from apps.organizations.models import Membership, Organization, Role
from apps.products.models import Category, Product, ProductVariant
from apps.procurement.models import PurchaseOrder
from apps.invoices.models import SupplierInvoice
from apps.suppliers.models import Supplier
from apps.warehouses.models import StorageLocation, Warehouse


class CrossTenantIsolationTests(TestCase):
    """One organization's client must never observe another's records."""

    def setUp(self):
        self.user_a = User.objects.create_user(
            email="tenant-a@example.com", password="Str0ngPass!123"
        )
        self.user_b = User.objects.create_user(
            email="tenant-b@example.com", password="Str0ngPass!123"
        )
        owner = Role.objects.get(codename="owner", organization=None)
        self.org_a = Organization.objects.create(name="A", slug="tenant-a", owner=self.user_a)
        self.org_b = Organization.objects.create(name="B", slug="tenant-b", owner=self.user_b)
        Membership.objects.create(user=self.user_a, organization=self.org_a, role=owner)
        Membership.objects.create(user=self.user_b, organization=self.org_b, role=owner)

        category = Category.objects.create(
            organization=self.org_b, name="B secret category", code="BSEC"
        )
        product = Product.objects.create(
            organization=self.org_b, name="B secret product", category=category
        )
        self.variant = ProductVariant.objects.create(
            organization=self.org_b, product=product, name="B secret variant", sku="BSECRET"
        )
        warehouse = Warehouse.objects.create(
            organization=self.org_b, name="B secret warehouse", code="BWH"
        )
        location = StorageLocation.objects.create(
            organization=self.org_b, warehouse=warehouse, name="Default", code="DEFAULT"
        )
        supplier = Supplier.objects.create(
            organization=self.org_b, name="B secret supplier", code="BSUP"
        )
        self.order = PurchaseOrder.objects.create(
            organization=self.org_b,
            number="PO-BSECRET",
            supplier=supplier,
            warehouse=warehouse,
            order_date="2026-12-08",
            grand_total=Decimal("100"),
        )
        SupplierInvoice.objects.create(
            organization=self.org_b,
            number="INV-BSECRET",
            supplier=supplier,
            invoice_date="2026-12-08",
            grand_total=Decimal("100"),
        )
        StockMovement.objects.create(
            organization=self.org_b,
            variant=self.variant,
            warehouse=warehouse,
            location=location,
            movement_type=StockMovement.TYPE_RECEIPT,
            quantity=Decimal("1"),
        )
        notify(
            self.org_b,
            self.user_b,
            "low_stock",
            "B secret notification",
            dedupe_key="b-secret-notification",
        )

        client = APIClient()
        login = client.post(
            "/api/v1/auth/login",
            {"email": self.user_a.email, "password": "Str0ngPass!123"},
            format="json",
        )
        client.credentials(HTTP_AUTHORIZATION=f"Bearer {login.data['access']}")
        self.client = client
        self.headers = {"X-Organization-Id": str(self.org_a.id)}

    def test_list_endpoints_do_not_leak_other_tenant_data(self):
        endpoints = [
            "/api/v1/categories",
            "/api/v1/products",
            "/api/v1/warehouses",
            "/api/v1/suppliers",
            "/api/v1/requisitions",
            "/api/v1/purchase-orders",
            "/api/v1/supplier-invoices",
            "/api/v1/inventory",
            "/api/v1/inventory/movements",
            "/api/v1/notifications",
            "/api/v1/reports/view?report=stock_valuation",
        ]
        for endpoint in endpoints:
            with self.subTest(endpoint=endpoint):
                response = self.client.get(endpoint, headers=self.headers)
                self.assertEqual(response.status_code, 200)
                self.assertNotIn("B secret", str(response.data))

    def test_detail_endpoint_returns_404_for_other_tenant(self):
        response = self.client.get(
            f"/api/v1/purchase-orders/{self.order.id}", headers=self.headers
        )
        self.assertEqual(response.status_code, 404)
