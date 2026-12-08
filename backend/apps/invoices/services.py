from decimal import Decimal

from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models import Sum

from apps.audit.services import record as record_audit

from .models import InvoiceItem, SupplierInvoice, ThreeWayMatchFlag, _invoice_number


def _owned(organization, obj, label):
    if obj.organization_id != organization.id:
        raise ValidationError(f"{label} does not belong to the active organization.")
    return obj


@transaction.atomic
def create_invoice(organization, user, *, supplier, purchase_order=None, items,
                   invoice_date, due_date=None, currency="USD", shipping_cost=0,
                   tax=0, discount=0, notes="", request=None):
    _owned(organization, supplier, "Supplier")
    if purchase_order is not None:
        _owned(organization, purchase_order, "Purchase order")
        if purchase_order.supplier_id != supplier.id:
            raise ValidationError("Invoice supplier does not match the purchase order.")
    if not items:
        raise ValidationError("An invoice needs at least one item.")

    invoice = SupplierInvoice.objects.create(
        organization=organization,
        number=_invoice_number(organization.id),
        supplier=supplier,
        purchase_order=purchase_order,
        invoice_date=invoice_date,
        due_date=due_date,
        currency=currency,
        shipping_cost=Decimal(shipping_cost),
        tax=Decimal(tax),
        discount=Decimal(discount),
        notes=notes,
        created_by=user,
    )
    subtotal = Decimal("0")
    for item in items:
        description = item.get("description") or "Invoice item"
        quantity = Decimal(item.get("quantity", 0))
        unit_price = Decimal(item.get("unit_price", 0))
        item_tax = Decimal(item.get("tax", 0))
        item_discount = Decimal(item.get("discount", 0))
        line_total = quantity * unit_price + item_tax - item_discount
        subtotal += line_total
        po_item = item.get("po_item")
        if po_item is not None:
            _owned(organization, po_item, "PO item")
            if purchase_order is None or po_item.order_id != purchase_order.id:
                raise ValidationError("PO item does not belong to the invoice order.")
        invoice_item = InvoiceItem.objects.create(
            organization=organization,
            invoice=invoice,
            po_item=po_item,
            description=description,
            quantity=quantity,
            unit_price=unit_price,
            tax=item_tax,
            discount=item_discount,
            line_total=line_total,
        )
        if po_item is not None:
            _three_way_match(organization, invoice, invoice_item, po_item)

    invoice.subtotal = subtotal
    invoice.grand_total = subtotal + invoice.shipping_cost + invoice.tax - invoice.discount
    invoice.save(update_fields=["subtotal", "grand_total", "updated_at"])
    record_audit(
        organization, "invoice.create", "SupplierInvoice", invoice.id,
        actor=user, new_values={"grand_total": str(invoice.grand_total)}, request=request,
    )
    return invoice


def _three_way_match(organization, invoice, invoice_item, po_item):
    from apps.receiving.models import GRNItem

    received = GRNItem.objects.filter(po_item=po_item, organization=organization).aggregate(
        total=Sum("received_quantity") + Sum("damaged_quantity")
    )["total"] or Decimal("0")
    if invoice_item.quantity > received:
        ThreeWayMatchFlag.objects.create(
            organization=organization,
            invoice=invoice,
            invoice_item=invoice_item,
            flag_type="quantity_exceeds_received",
            message=(
                f"Invoiced {invoice_item.quantity} but only {received} received "
                f"for {po_item.variant.sku}."
            ),
        )
    if po_item.unit_cost and invoice_item.unit_price != po_item.unit_cost:
        ThreeWayMatchFlag.objects.create(
            organization=organization,
            invoice=invoice,
            invoice_item=invoice_item,
            flag_type="price_mismatch",
            message=(
                f"Invoice price {invoice_item.unit_price} differs from PO price "
                f"{po_item.unit_cost} for {po_item.variant.sku}."
            ),
        )
