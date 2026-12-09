from datetime import timedelta
from decimal import Decimal

from django.core.management.base import BaseCommand
from django.utils import timezone

from apps.accounts.models import User
from apps.invoices.services import create_invoice
from apps.organizations.models import Membership, Organization, Role
from apps.payments.services import record_payment
from apps.products.models import Brand, Category, Product, ProductVariant
from apps.procurement.models import PurchaseOrder
from apps.procurement.services import (
    create_purchase_order,
    create_requisition,
    submit_requisition,
)
from apps.receiving.services import create_grn
from apps.suppliers.models import Supplier
from apps.warehouses.models import StorageLocation, Warehouse
from apps.warehouses.services import create_warehouse

from apps.inventory.services import receive_stock

EMAIL = "demo@example.com"
PASSWORD = "Str0ngPass!123"
SLUG = "demo-company"


class Command(BaseCommand):
    help = "Seed a realistic demo organization so the app is usable immediately."

    def handle(self, *args, **options):
        if Organization.objects.filter(slug=SLUG).exists():
            self.stdout.write(self.style.WARNING("Demo data already exists. Nothing to do."))
            return

        user, _ = User.objects.get_or_create(
            email=EMAIL,
            defaults={"first_name": "Demo", "last_name": "User"},
        )
        user.set_password(PASSWORD)
        user.save(update_fields=["password", "first_name", "last_name"])

        org = Organization.objects.create(
            name="Demo Company", slug=SLUG, owner=user,
            configuration={"industry": "Retail and office supplies"},
        )
        owner_role = Role.objects.get(codename="owner", organization=None)
        Membership.objects.create(user=user, organization=org, role=owner_role)

        electronics = Category.objects.create(
            organization=org, name="Electronics", code="ELECTRONICS"
        )
        furniture = Category.objects.create(
            organization=org, name="Furniture", code="FURNITURE"
        )
        office = Category.objects.create(
            organization=org, name="Office Supplies", code="OFFICE"
        )
        acme_brand = Brand.objects.create(organization=org, name="Acme", code="ACME")
        northwind_brand = Brand.objects.create(
            organization=org, name="Northwind", code="NORTHWIND"
        )

        laptop = Product.objects.create(
            organization=org, name="Laptop", category=electronics, brand=acme_brand,
            description="Business laptop with independent variant stock.",
        )
        laptop_8 = ProductVariant.objects.create(
            organization=org, product=laptop, name="8GB / 256GB", sku="LAPTOP-8-256",
            cost_price=Decimal("500.00"), selling_price=Decimal("750.00"),
            min_stock_level=Decimal("10"), reorder_level=Decimal("15"),
            max_stock_level=Decimal("100"), safety_stock=Decimal("10"),
            minimum_order_quantity=Decimal("5"), lead_time_days=7,
        )
        laptop_16 = ProductVariant.objects.create(
            organization=org, product=laptop, name="16GB / 512GB", sku="LAPTOP-16-512",
            cost_price=Decimal("700.00"), selling_price=Decimal("950.00"),
            min_stock_level=Decimal("8"), reorder_level=Decimal("12"),
            safety_stock=Decimal("8"), minimum_order_quantity=Decimal("5"),
            lead_time_days=7,
        )
        chair = Product.objects.create(
            organization=org, name="Office Chair", category=furniture,
            brand=northwind_brand, description="Ergonomic office chair.",
        )
        chair_variant = ProductVariant.objects.create(
            organization=org, product=chair, name="Black", sku="CHAIR-BLACK",
            cost_price=Decimal("120.00"), selling_price=Decimal("220.00"),
            min_stock_level=Decimal("10"), reorder_level=Decimal("15"),
            safety_stock=Decimal("10"), minimum_order_quantity=Decimal("10"),
            lead_time_days=14,
        )
        ProductVariant.objects.create(
            organization=org,
            product=Product.objects.create(
                organization=org, name="A4 Paper", category=office, brand=acme_brand
            ),
            name="500 sheets",
            sku="PAPER-A4",
            cost_price=Decimal("4.00"),
            selling_price=Decimal("8.00"),
            min_stock_level=Decimal("50"),
            reorder_level=Decimal("80"),
            safety_stock=Decimal("40"),
        )

        main = create_warehouse(
            org, name="Main Warehouse", code="MAIN", city="Lagos"
        )
        main_location = StorageLocation.objects.get(warehouse=main, code="DEFAULT")
        StorageLocation.objects.create(
            organization=org, warehouse=main, name="Rack A", code="RACK-A"
        )
        secondary = create_warehouse(
            org, name="Secondary Store", code="SECONDARY", city="Abuja"
        )
        StorageLocation.objects.get(warehouse=secondary, code="DEFAULT")

        supplier = Supplier.objects.create(
            organization=org,
            name="Acme Supplies",
            code="ACME-SUP",
            email="sales@acme.test",
            payment_terms_days=30,
            lead_time_days=7,
        )
        Supplier.objects.create(
            organization=org, name="Northwind Traders", code="NORTHWIND-SUP",
            payment_terms_days=15, lead_time_days=14,
        )

        for variant, quantity in [(laptop_8, 40), (laptop_16, 25), (chair_variant, 30)]:
            receive_stock(
                org,
                variant=variant,
                warehouse=main,
                location=main_location,
                quantity=Decimal(quantity),
                unit_cost=variant.cost_price,
                performed_by=user,
                note="Demo opening stock",
            )

        requisition = create_requisition(
            org,
            user,
            warehouse=main,
            items=[{"variant": laptop_16, "quantity": Decimal("10")}],
            justification="Demo replenishment request",
            required_date=timezone.now().date() + timedelta(days=7),
        )
        submit_requisition(requisition, user)

        order = create_purchase_order(
            org,
            user,
            supplier=supplier,
            warehouse=main,
            requisition=requisition,
            order_date=timezone.now().date(),
            expected_date=timezone.now().date() + timedelta(days=7),
            items=[
                {
                    "variant": laptop_16,
                    "ordered_quantity": Decimal("10"),
                    "unit_cost": Decimal("700.00"),
                }
            ],
        )
        order.status = PurchaseOrder.STATUS_APPROVED
        order.save(update_fields=["status", "updated_at"])

        po_item = order.items.first()
        create_grn(
            org,
            user,
            purchase_order=order,
            warehouse=main,
            location=main_location,
            items=[
                {
                    "po_item_id": po_item.id,
                    "received_quantity": "6",
                    "rejected_quantity": "1",
                    "damaged_quantity": "1",
                    "location": main_location,
                }
            ],
            received_date=timezone.now().date(),
            notes="Demo partial delivery",
            idempotency_key="demo-grn-1",
        )

        invoice = create_invoice(
            org,
            user,
            supplier=supplier,
            purchase_order=order,
            invoice_date=timezone.now().date(),
            items=[
                {
                    "po_item": po_item,
                    "description": "Laptops",
                    "quantity": "7",
                    "unit_price": "700.00",
                }
            ],
        )
        record_payment(
            org,
            user,
            invoice=invoice,
            amount=Decimal("1000.00"),
            payment_date=timezone.now().date(),
            method="bank_transfer",
            idempotency_key="demo-payment-1",
        )

        self.stdout.write(
            self.style.SUCCESS(
                f"Demo ready! Login with {EMAIL} / {PASSWORD}. "
                "Open http://localhost:5173"
            )
        )
