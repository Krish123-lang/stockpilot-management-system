from decimal import Decimal

from django.core.exceptions import ValidationError
from django.test import TestCase
from rest_framework.test import APIClient

from apps.accounts.models import User
from apps.inventory.models import InventoryBalance, StockMovement
from apps.organizations.models import Membership, Organization, Role
from apps.products.models import Category, Product, ProductVariant
from apps.procurement.models import POItem, PurchaseOrder
from apps.suppliers.models import Supplier
from apps.warehouses.models import StorageLocation, Warehouse

from ..models import GoodsReceivedNote
from ..services import create_grn


class GoodsReceivingTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email="receiving@example.com", password="Str0ngPass!123"
        )
        self.other = User.objects.create_user(
            email="other6@example.com", password="Str0ngPass!123"
        )
        role = Role.objects.get(codename="owner", organization=None)
        self.org = Organization.objects.create(name="Org", slug="org", owner=self.user)
        self.other_org = Organization.objects.create(
            name="Other", slug="other", owner=self.other
        )
        Membership.objects.create(user=self.user, organization=self.org, role=role)
        Membership.objects.create(user=self.other, organization=self.other_org, role=role)

        category = Category.objects.create(
            organization=self.org, name="Electronics", code="ELEC"
        )
        self.variant = ProductVariant.objects.create(
            organization=self.org,
            product=Product.objects.create(
                organization=self.org, name="Laptop", category=category
            ),
            name="16GB",
            sku="GRN16",
        )
        self.warehouse = Warehouse.objects.create(
            organization=self.org, name="Main", code="MAIN"
        )
        self.location = StorageLocation.objects.create(
            organization=self.org, warehouse=self.warehouse, name="Default", code="DEFAULT"
        )
        supplier = Supplier.objects.create(
            organization=self.org, name="Acme", code="ACME"
        )
        self.order = PurchaseOrder.objects.create(
            organization=self.org,
            number="PO-1",
            supplier=supplier,
            warehouse=self.warehouse,
            order_date="2026-12-08",
            status=PurchaseOrder.STATUS_APPROVED,
        )
        self.po_item = POItem.objects.create(
            organization=self.org,
            order=self.order,
            variant=self.variant,
            ordered_quantity=Decimal("10"),
            unit_cost=Decimal("50"),
            line_total=Decimal("500"),
        )
        self.other_order = PurchaseOrder.objects.create(
            organization=self.other_org,
            number="PO-OTHER",
            supplier=Supplier.objects.create(
                organization=self.other_org, name="B", code="B"
            ),
            warehouse=Warehouse.objects.create(
                organization=self.other_org, name="B", code="BW"
            ),
            order_date="2026-12-08",
            status=PurchaseOrder.STATUS_APPROVED,
        )

    def _receive(self, good=0, rejected=0, damaged=0, key=None, order=None, user=None):
        return create_grn(
            self.org,
            user or self.user,
            purchase_order=order or self.order,
            warehouse=self.warehouse,
            location=self.location,
            items=[
                {
                    "po_item_id": self.po_item.id,
                    "received_quantity": str(good),
                    "rejected_quantity": str(rejected),
                    "damaged_quantity": str(damaged),
                    "location": self.location,
                }
            ],
            idempotency_key=key,
        )

    def test_partial_then_complete_receiving(self):
        result = self._receive(good=4)
        self.assertEqual(result["order_status"], PurchaseOrder.STATUS_PARTIALLY_RECEIVED)
        balance = InventoryBalance.objects.get(organization=self.org, variant=self.variant)
        self.assertEqual(balance.on_hand, Decimal("4"))
        self.po_item.refresh_from_db()
        self.assertEqual(self.po_item.received_quantity, Decimal("4"))

        result = self._receive(good=6)
        self.assertEqual(result["order_status"], PurchaseOrder.STATUS_FULLY_RECEIVED)
        balance.refresh_from_db()
        self.assertEqual(balance.on_hand, Decimal("10"))

    def test_rejected_and_damaged_quantities(self):
        self._receive(good=3, rejected=1, damaged=1)
        balance = InventoryBalance.objects.get(organization=self.org, variant=self.variant)
        self.assertEqual(balance.on_hand, Decimal("3"))
        self.assertEqual(balance.damaged, Decimal("1"))
        self.assertTrue(
            StockMovement.objects.filter(
                organization=self.org, movement_type=StockMovement.TYPE_DAMAGE_IN
            ).exists()
        )
        self.po_item.refresh_from_db()
        self.assertEqual(self.po_item.rejected_quantity, Decimal("1"))
        self.assertEqual(self.po_item.received_quantity, Decimal("4"))

    def test_cannot_receive_twice(self):
        self._receive(good=10)
        with self.assertRaises(ValidationError):
            self._receive(good=1)

    def test_idempotency_key_prevents_duplicate_grn(self):
        first = self._receive(good=5, key="delivery-abc")
        second = self._receive(good=5, key="delivery-abc")
        self.assertEqual(first, second)
        self.assertEqual(GoodsReceivedNote.objects.filter(organization=self.org).count(), 1)
        balance = InventoryBalance.objects.get(organization=self.org, variant=self.variant)
        self.assertEqual(balance.on_hand, Decimal("5"))

    def test_cross_tenant_order_is_rejected(self):
        with self.assertRaises(ValidationError):
            create_grn(
                self.org,
                self.user,
                purchase_order=self.other_order,
                warehouse=self.warehouse,
                location=self.location,
                items=[{"po_item_id": self.po_item.id, "received_quantity": "1"}],
            )


class GoodsReceivingApiTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email="grnapi@example.com", password="Str0ngPass!123"
        )
        role = Role.objects.get(codename="owner", organization=None)
        self.org = Organization.objects.create(name="Org", slug="org", owner=self.user)
        Membership.objects.create(user=self.user, organization=self.org, role=role)
        client = APIClient()
        login = client.post(
            "/api/v1/auth/login",
            {"email": self.user.email, "password": "Str0ngPass!123"},
            format="json",
        )
        client.credentials(HTTP_AUTHORIZATION=f"Bearer {login.data['access']}")
        self.client = client
        self.headers = {"X-Organization-Id": str(self.org.id)}

    def test_grn_list_is_scoped(self):
        response = self.client.get("/api/v1/goods-received-notes", headers=self.headers)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["results"], [])
