from datetime import timedelta
from decimal import Decimal

from django.core.management.base import BaseCommand
from django.utils import timezone

from apps.accounts.models import User
from apps.inventory.services import receive_stock
from apps.invoices.services import create_invoice
from apps.organizations.models import Membership, Organization, Role
from apps.payments.services import record_payment
from apps.products.models import Brand, Category, Product, ProductVariant
from apps.procurement.models import POItem, PurchaseOrder, Requisition
from apps.procurement.services import create_purchase_order, create_requisition, submit_requisition
from apps.receiving.services import create_grn
from apps.suppliers.models import Supplier
from apps.warehouses.models import StorageLocation, Warehouse

EMAIL = "demo@example.com"
MANAGER_EMAIL = "manager@example.com"
PASSWORD = "Str0ngPass!123"


class Command(BaseCommand):
    help = "Seed the active demo organization with usable example data."

    def handle(self, *args, **options):
        user, _ = User.objects.get_or_create(
            email=EMAIL, defaults={"first_name": "Demo", "last_name": "User"}
        )
        user.set_password(PASSWORD)
        user.save(update_fields=["password", "first_name", "last_name"])

        manager, _ = User.objects.get_or_create(
            email=MANAGER_EMAIL, defaults={"first_name": "Demo", "last_name": "Manager"}
        )
        manager.set_password(PASSWORD)
        manager.save(update_fields=["password", "first_name", "last_name"])

        org = (
            Organization.objects.filter(memberships__user=user, is_active=True)
            .order_by("created_at")
            .first()
        )
        if org is None:
            org = Organization.objects.create(name="Demo Company", slug="demo-company", owner=user)

        owner_role = Role.objects.get(codename="owner", organization=None)
        manager_role = Role.objects.get(codename="procurement_manager", organization=None)
        Membership.objects.get_or_create(
            user=user, organization=org, defaults={"role": owner_role}
        )
        Membership.objects.get_or_create(
            user=manager, organization=org, defaults={"role": manager_role}
        )

        electronics, _ = Category.objects.get_or_create(
            organization=org, name="Electronics", code="ELECTRONICS"
        )
        furniture, _ = Category.objects.get_or_create(
            organization=org, name="Furniture", code="FURNITURE"
        )
        office, _ = Category.objects.get_or_create(
            organization=org, name="Office Supplies", code="OFFICE"
        )
        acme_brand, _ = Brand.objects.get_or_create(
            organization=org, name="Acme", code="ACME-BRAND"
        )
        northwind_brand, _ = Brand.objects.get_or_create(
            organization=org, name="Northwind", code="NORTHWIND-BRAND"
        )

        laptop = Product.objects.filter(organization=org, name="Laptop").first()
        if laptop is None:
            laptop = Product.objects.create(
                organization=org, name="Laptop", category=electronics, brand=acme_brand,
                description="Business laptop with independent variant stock.",
            )
        laptop_8, _ = ProductVariant.objects.get_or_create(
            organization=org, sku="LAPTOP-8-256",
            defaults={
                "product": laptop, "name": "8GB / 256GB",
                "cost_price": Decimal("500.00"), "selling_price": Decimal("750.00"),
                "min_stock_level": Decimal("10"), "reorder_level": Decimal("15"),
                "max_stock_level": Decimal("100"), "safety_stock": Decimal("10"),
                "minimum_order_quantity": Decimal("5"), "lead_time_days": 7,
            },
        )
        laptop_16, _ = ProductVariant.objects.get_or_create(
            organization=org, sku="LAPTOP-16-512",
            defaults={
                "product": laptop, "name": "16GB / 512GB",
                "cost_price": Decimal("700.00"), "selling_price": Decimal("950.00"),
                "min_stock_level": Decimal("8"), "reorder_level": Decimal("12"),
                "safety_stock": Decimal("8"), "minimum_order_quantity": Decimal("5"),
                "lead_time_days": 7,
            },
        )
        chair = Product.objects.filter(organization=org, name="Office Chair").first()
        if chair is None:
            chair = Product.objects.create(
                organization=org, name="Office Chair", category=furniture,
                brand=northwind_brand, description="Ergonomic office chair.",
            )
        chair_variant, _ = ProductVariant.objects.get_or_create(
            organization=org, sku="CHAIR-BLACK",
            defaults={
                "product": chair, "name": "Black",
                "cost_price": Decimal("120.00"), "selling_price": Decimal("220.00"),
                "min_stock_level": Decimal("10"), "reorder_level": Decimal("15"),
                "safety_stock": Decimal("10"), "minimum_order_quantity": Decimal("10"),
                "lead_time_days": 14,
            },
        )
        paper = Product.objects.filter(organization=org, name="A4 Paper").first()
        if paper is None:
            paper = Product.objects.create(
                organization=org, name="A4 Paper", category=office, brand=acme_brand
            )
        paper_variant, _ = ProductVariant.objects.get_or_create(
            organization=org, sku="PAPER-A4",
            defaults={
                "product": paper, "name": "500 sheets",
                "cost_price": Decimal("4.00"), "selling_price": Decimal("8.00"),
                "min_stock_level": Decimal("50"), "reorder_level": Decimal("80"),
                "safety_stock": Decimal("40"),
            },
        )

        main, main_created = Warehouse.objects.get_or_create(
            organization=org, code="MAIN",
            defaults={"name": "Main Warehouse", "city": "Lagos"},
        )
        if main_created:
            StorageLocation.objects.create(
                organization=org, warehouse=main, name="Default", code="DEFAULT"
            )
        main_location = StorageLocation.objects.get(warehouse=main, code="DEFAULT")
        StorageLocation.objects.get_or_create(
            organization=org, warehouse=main, name="Rack A", code="RACK-A"
        )
        secondary, secondary_created = Warehouse.objects.get_or_create(
            organization=org, code="SECONDARY",
            defaults={"name": "Secondary Store", "city": "Abuja"},
        )
        if secondary_created:
            StorageLocation.objects.create(
                organization=org, warehouse=secondary, name="Default", code="DEFAULT"
            )

        supplier, _ = Supplier.objects.get_or_create(
            organization=org, code="ACME-SUP",
            defaults={
                "name": "Acme Supplies", "email": "sales@acme.test",
                "payment_terms_days": 30, "lead_time_days": 7,
            },
        )
        Supplier.objects.get_or_create(
            organization=org, code="NORTHWIND-SUP",
            defaults={"name": "Northwind Traders", "payment_terms_days": 15,
                      "lead_time_days": 14},
        )

        for variant, quantity in [
            (laptop_8, 40), (laptop_16, 25), (chair_variant, 30), (paper_variant, 200)
        ]:
            receive_stock(
                org,
                variant=variant,
                warehouse=main,
                location=main_location,
                quantity=Decimal(quantity),
                unit_cost=variant.cost_price,
                performed_by=user,
                note="Demo opening stock",
                idempotency_key=f"demo-opening-{variant.sku}",
            )

        # A submitted requisition created by the manager so the owner can approve it.
        if not Requisition.objects.filter(
            organization=org, justification="Demo replenishment request"
        ).exists():
            requisition = create_requisition(
                org,
                manager,
                warehouse=main,
                items=[{"variant": laptop_16, "quantity": Decimal("10")}],
                justification="Demo replenishment request",
                required_date=timezone.now().date() + timedelta(days=7),
            )
            submit_requisition(requisition, manager)

        # An approved PO with a partial delivery so Goods Receiving is immediately usable.
        if not PurchaseOrder.objects.filter(organization=org, status="partially_received").exists():
            order = create_purchase_order(
                org,
                manager,
                supplier=supplier,
                warehouse=main,
                order_date=timezone.now().date(),
                expected_date=timezone.now().date() + timedelta(days=7),
                items=[{
                    "variant": laptop_16,
                    "ordered_quantity": Decimal("10"),
                    "unit_cost": Decimal("700.00"),
                }],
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
                items=[{
                    "po_item_id": po_item.id,
                    "received_quantity": "6",
                    "rejected_quantity": "1",
                    "damaged_quantity": "1",
                    "location": main_location,
                }],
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
                items=[{
                    "po_item": po_item,
                    "description": "Laptops",
                    "quantity": "7",
                    "unit_price": "700.00",
                }],
            )
            record_payment(
                org, user, invoice=invoice, amount=Decimal("1000.00"),
                payment_date=timezone.now().date(), method="bank_transfer",
                idempotency_key="demo-payment-1",
            )

        self.stdout.write(self.style.SUCCESS(
            f"Demo ready in '{org.name}'. Login: {EMAIL} or {MANAGER_EMAIL} / {PASSWORD}"
        ))
