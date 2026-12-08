from decimal import Decimal

from django.core.exceptions import ValidationError
from django.test import TestCase
from rest_framework.test import APIClient

from apps.accounts.models import User
from apps.audit.models import IdempotencyKey
from apps.organizations.models import Membership, Organization, Role
from apps.products.models import Category, Product, ProductVariant
from apps.warehouses.models import StorageLocation, Warehouse

from .. import services
from ..models import InventoryBalance, StockMovement


class InventoryServiceTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email="inventory@example.com", password="Str0ngPass!123"
        )
        self.other = User.objects.create_user(
            email="other3@example.com", password="Str0ngPass!123"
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
        product = Product.objects.create(
            organization=self.org, name="Laptop", category=category
        )
        self.variant = ProductVariant.objects.create(
            organization=self.org, product=product, name="16GB", sku="LAPTOP16"
        )
        self.warehouse = Warehouse.objects.create(
            organization=self.org, name="Main", code="MAIN"
        )
        self.location = StorageLocation.objects.create(
            organization=self.org,
            warehouse=self.warehouse,
            name="Default",
            code="DEFAULT",
        )
        self.other_variant = ProductVariant.objects.create(
            organization=self.other_org,
            product=Product.objects.create(
                organization=self.other_org, name="Secret", category=category
            ),
            name="Secret",
            sku="SECRET",
        )

    def _balance(self):
        return InventoryBalance.objects.get(
            organization=self.org,
            variant=self.variant,
            warehouse=self.warehouse,
            location=self.location,
        )

    def test_receipt_issue_and_ledger(self):
        services.receive_stock(
            self.org,
            variant=self.variant,
            warehouse=self.warehouse,
            location=self.location,
            quantity=Decimal("10"),
            unit_cost=Decimal("50.00"),
            performed_by=self.user,
        )
        balance = self._balance()
        self.assertEqual(balance.on_hand, Decimal("10"))
        self.assertEqual(balance.available, Decimal("10"))

        services.issue_stock(
            self.org,
            variant=self.variant,
            warehouse=self.warehouse,
            location=self.location,
            quantity=Decimal("4"),
            performed_by=self.user,
        )
        balance.refresh_from_db()
        self.assertEqual(balance.on_hand, Decimal("6"))
        self.assertEqual(
            StockMovement.objects.filter(
                organization=self.org, variant=self.variant
            ).count(),
            2,
        )

    def test_issue_cannot_oversell(self):
        with self.assertRaises(ValidationError):
            services.issue_stock(
                self.org,
                variant=self.variant,
                warehouse=self.warehouse,
                location=self.location,
                quantity=Decimal("1"),
            )
        self.assertEqual(StockMovement.objects.filter(organization=self.org).count(), 0)

    def test_adjustment_reserve_damage(self):
        services.receive_stock(
            self.org,
            variant=self.variant,
            warehouse=self.warehouse,
            location=self.location,
            quantity=Decimal("10"),
        )
        services.adjust_stock(
            self.org,
            variant=self.variant,
            warehouse=self.warehouse,
            location=self.location,
            quantity_delta=Decimal("-2"),
            reason="Count correction",
        )
        self.assertEqual(self._balance().on_hand, Decimal("8"))

        services.reserve_stock(
            self.org,
            variant=self.variant,
            warehouse=self.warehouse,
            location=self.location,
            quantity=Decimal("3"),
        )
        self.assertEqual(self._balance().available, Decimal("5"))

        services.mark_damaged(
            self.org,
            variant=self.variant,
            warehouse=self.warehouse,
            location=self.location,
            quantity=Decimal("1"),
        )
        balance = self._balance()
        self.assertEqual(balance.on_hand, Decimal("7"))
        self.assertEqual(balance.damaged, Decimal("1"))

    def test_transfer_moves_stock_between_locations(self):
        dest_warehouse = Warehouse.objects.create(
            organization=self.org, name="Secondary", code="SEC"
        )
        dest_location = StorageLocation.objects.create(
            organization=self.org,
            warehouse=dest_warehouse,
            name="Default",
            code="DEFAULT",
        )
        services.receive_stock(
            self.org,
            variant=self.variant,
            warehouse=self.warehouse,
            location=self.location,
            quantity=Decimal("10"),
        )
        services.transfer_stock(
            self.org,
            variant=self.variant,
            from_warehouse=self.warehouse,
            from_location=self.location,
            to_warehouse=dest_warehouse,
            to_location=dest_location,
            quantity=Decimal("4"),
        )
        self.assertEqual(self._balance().on_hand, Decimal("6"))
        dest_balance = InventoryBalance.objects.get(
            organization=self.org,
            variant=self.variant,
            warehouse=dest_warehouse,
            location=dest_location,
        )
        self.assertEqual(dest_balance.on_hand, Decimal("4"))
        self.assertEqual(
            StockMovement.objects.filter(
                organization=self.org,
                movement_type=StockMovement.TYPE_TRANSFER_OUT,
            ).count(),
            1,
        )

    def test_idempotency_key_prevents_duplicate_receipt(self):
        result_a = services.receive_stock(
            self.org,
            variant=self.variant,
            warehouse=self.warehouse,
            location=self.location,
            quantity=Decimal("5"),
            idempotency_key="grn-abc-123",
        )
        result_b = services.receive_stock(
            self.org,
            variant=self.variant,
            warehouse=self.warehouse,
            location=self.location,
            quantity=Decimal("5"),
            idempotency_key="grn-abc-123",
        )
        self.assertEqual(result_a, result_b)
        self.assertEqual(self._balance().on_hand, Decimal("5"))
        self.assertEqual(IdempotencyKey.objects.filter(organization=self.org).count(), 1)

    def test_cross_tenant_variant_is_rejected(self):
        with self.assertRaises(ValidationError):
            services.receive_stock(
                self.org,
                variant=self.other_variant,
                warehouse=self.warehouse,
                location=self.location,
                quantity=Decimal("1"),
            )

    def test_moving_average_cost(self):
        services.receive_stock(
            self.org,
            variant=self.variant,
            warehouse=self.warehouse,
            location=self.location,
            quantity=Decimal("10"),
            unit_cost=Decimal("50.00"),
        )
        services.receive_stock(
            self.org,
            variant=self.variant,
            warehouse=self.warehouse,
            location=self.location,
            quantity=Decimal("10"),
            unit_cost=Decimal("70.00"),
        )
        self.assertEqual(self._balance().average_cost, Decimal("60.00"))


class InventoryApiTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email="api@example.com", password="Str0ngPass!123"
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

    def test_balance_list_is_empty_and_scoped(self):
        response = self.client.get("/api/v1/inventory", headers=self.headers)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["results"], [])
