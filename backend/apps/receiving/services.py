from decimal import Decimal

from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone

from apps.audit.models import IdempotencyKey
from apps.audit.services import record as record_audit
from apps.inventory import services as inventory_services
from apps.procurement.models import POItem, PurchaseOrder

from .models import GRNItem, GoodsReceivedNote, _grn_number


ALLOWED_ORDER_STATUSES = {
    PurchaseOrder.STATUS_APPROVED,
    PurchaseOrder.STATUS_SENT,
    PurchaseOrder.STATUS_ACKNOWLEDGED,
    PurchaseOrder.STATUS_PARTIALLY_RECEIVED,
}


@transaction.atomic
def create_grn(organization, user, *, purchase_order, warehouse, location, items,
               received_date=None, notes="", request=None, idempotency_key=None):
    if idempotency_key:
        existing = IdempotencyKey.objects.filter(
            organization=organization, key=idempotency_key, operation="grn.create"
        ).first()
        if existing:
            return existing.response

    if purchase_order.organization_id != organization.id:
        raise ValidationError("Purchase order does not belong to this organization.")
    if purchase_order.status not in ALLOWED_ORDER_STATUSES:
        raise ValidationError("This purchase order cannot receive goods.")
    if warehouse.organization_id != organization.id or location.organization_id != organization.id:
        raise ValidationError("Warehouse/location does not belong to this organization.")
    if not items:
        raise ValidationError("A GRN needs at least one item.")

    grn = GoodsReceivedNote.objects.create(
        organization=organization,
        number=_grn_number(organization.id),
        purchase_order=purchase_order,
        received_date=received_date or timezone.now().date(),
        warehouse=warehouse,
        location=location,
        received_by=user,
        notes=notes,
        idempotency_key=idempotency_key or "",
    )

    fully_received = True
    for item in items:
        po_item = purchase_order.items.filter(pk=item["po_item_id"], organization=organization).first()
        if po_item is None:
            raise ValidationError("PO item does not belong to this purchase order.")
        good = Decimal(item.get("received_quantity", 0))
        rejected = Decimal(item.get("rejected_quantity", 0))
        damaged = Decimal(item.get("damaged_quantity", 0))
        for value in (good, rejected, damaged):
            if value < 0:
                raise ValidationError("Quantities cannot be negative.")
        remaining = (
            po_item.ordered_quantity
            - po_item.received_quantity
            - po_item.rejected_quantity
        )
        if good + rejected + damaged > remaining:
            raise ValidationError(
                f"Received quantity exceeds remaining quantity for {po_item.variant.sku}."
            )

        GRNItem.objects.create(
            organization=organization,
            grn=grn,
            po_item=po_item,
            received_quantity=good,
            rejected_quantity=rejected,
            damaged_quantity=damaged,
            batch_number=item.get("batch_number", ""),
            expiry_date=item.get("expiry_date"),
            location=item.get("location", location),
        )

        if good > 0:
            inventory_services.receive_stock(
                organization,
                variant=po_item.variant,
                warehouse=warehouse,
                location=item.get("location", location),
                quantity=good,
                unit_cost=po_item.unit_cost,
                performed_by=user,
                reference_type="GoodsReceivedNote",
                reference_id=grn.id,
                note=f"GRN {grn.number}",
                request=request,
            )
        if damaged > 0:
            inventory_services.receive_stock(
                organization,
                variant=po_item.variant,
                warehouse=warehouse,
                location=item.get("location", location),
                quantity=damaged,
                unit_cost=po_item.unit_cost,
                performed_by=user,
                reference_type="GoodsReceivedNote",
                reference_id=grn.id,
                note=f"GRN {grn.number} damaged",
                request=request,
            )
            inventory_services.mark_damaged(
                organization,
                variant=po_item.variant,
                warehouse=warehouse,
                location=item.get("location", location),
                quantity=damaged,
                performed_by=user,
                request=request,
            )

        po_item.received_quantity += good + damaged
        po_item.rejected_quantity += rejected
        po_item.save(update_fields=["received_quantity", "rejected_quantity", "updated_at"])
        if po_item.received_quantity + po_item.rejected_quantity < po_item.ordered_quantity:
            fully_received = False

    previous_status = purchase_order.status
    purchase_order.status = (
        PurchaseOrder.STATUS_FULLY_RECEIVED
        if fully_received
        else PurchaseOrder.STATUS_PARTIALLY_RECEIVED
    )
    purchase_order.save(update_fields=["status", "updated_at"])
    record_audit(
        organization, "grn.create", "GoodsReceivedNote", grn.id,
        actor=user, previous_values={"order_status": previous_status},
        new_values={"order_status": purchase_order.status}, request=request,
    )
    if purchase_order.created_by is not None:
        from apps.notifications.services import enabled, notify

        if enabled(organization, purchase_order.created_by, "purchase_order_status"):
            notify(
                organization,
                purchase_order.created_by,
                "goods_received",
                f"Goods received for {purchase_order.number}",
                f"GRN {grn.number} · order now {purchase_order.status}",
                resource_type="GoodsReceivedNote",
                resource_id=grn.id,
                dedupe_key=f"grn-{grn.id}",
            )
    response = {"grn_id": str(grn.id), "order_status": purchase_order.status}
    if idempotency_key:
        IdempotencyKey.objects.create(
            organization=organization,
            key=idempotency_key,
            operation="grn.create",
            response=response,
        )
    return response
