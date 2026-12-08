from decimal import Decimal

from django.core.exceptions import ValidationError
from django.test import TestCase

from apps.accounts.models import User
from apps.organizations.models import Membership, Organization, Role
from apps.products.models import Category, Product, ProductVariant
from apps.procurement.models import POItem, PurchaseOrder
from apps.receiving.services import create_grn
from apps.suppliers.models import Supplier
from apps.warehouses.models import StorageLocation, Warehouse

from ..models import SupplierInvoice, ThreeWayMatchFlag
from ..services import create_invoice
from apps.payments.services import record_payment


class FinancialProcurementTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email="finance@example.com", password="Str0ngPass!123"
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
            sku="INV16",
        )
        self.warehouse = Warehouse.objects.create(
            organization=self.org, name="Main", code="MAIN"
        )
        self.location = StorageLocation.objects.create(
            organization=self.org, warehouse=self.warehouse, name="Default", code="DEFAULT"
        )
        self.supplier = Supplier.objects.create(
            organization=self.org, name="Acme", code="ACME"
        )
        self.order = PurchaseOrder.objects.create(
            organization=self.org,
            number="PO-1",
            supplier=self.supplier,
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
        create_grn(
            self.org,
            self.user,
            purchase_order=self.order,
            warehouse=self.warehouse,
            location=self.location,
            items=[
                {
                    "po_item_id": self.po_item.id,
                    "received_quantity": "10",
                    "location": self.location,
                }
            ],
        )

    def _invoice(self, quantity="10", unit_price="50"):
        return create_invoice(
            self.org,
            self.user,
            supplier=self.supplier,
            purchase_order=self.order,
            invoice_date="2026-12-08",
            items=[
                {
                    "po_item": self.po_item,
                    "description": "Laptops",
                    "quantity": quantity,
                    "unit_price": unit_price,
                }
            ],
        )

    def test_invoice_totals_and_three_way_match(self):
        invoice = self._invoice()
        self.assertEqual(invoice.grand_total, Decimal("500.00"))
        self.assertEqual(ThreeWayMatchFlag.objects.filter(invoice=invoice).count(), 0)

    def test_quantity_and_price_discrepancies_are_flagged(self):
        invoice = self._invoice(quantity="12", unit_price="60")
        types = set(ThreeWayMatchFlag.objects.filter(invoice=invoice).values_list("flag_type", flat=True))
        self.assertIn("quantity_exceeds_received", types)
        self.assertIn("price_mismatch", types)

    def test_partial_and_full_payments(self):
        invoice = self._invoice()
        result = record_payment(
            self.org, self.user, invoice=invoice, amount=Decimal("200"),
            payment_date="2026-12-09"
        )
        self.assertEqual(result["invoice_status"], SupplierInvoice.STATUS_PARTIAL)
        invoice.refresh_from_db()
        self.assertEqual(invoice.outstanding, Decimal("300.00"))

        result = record_payment(
            self.org, self.user, invoice=invoice, amount=Decimal("300"),
            payment_date="2026-12-10"
        )
        self.assertEqual(result["invoice_status"], SupplierInvoice.STATUS_PAID)

    def test_overpayment_rejected(self):
        invoice = self._invoice()
        with self.assertRaises(ValidationError):
            record_payment(
                self.org, self.user, invoice=invoice, amount=Decimal("501"),
                payment_date="2026-12-09"
            )

    def test_payment_idempotency(self):
        invoice = self._invoice()
        first = record_payment(
            self.org, self.user, invoice=invoice, amount=Decimal("100"),
            payment_date="2026-12-09", idempotency_key="pay-abc"
        )
        second = record_payment(
            self.org, self.user, invoice=invoice, amount=Decimal("100"),
            payment_date="2026-12-09", idempotency_key="pay-abc"
        )
        self.assertEqual(first, second)
        invoice.refresh_from_db()
        self.assertEqual(invoice.paid_amount, Decimal("100.00"))
