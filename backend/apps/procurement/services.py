from decimal import Decimal

from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone

from apps.audit.services import record as record_audit

from .models import (
    ApprovalDecision,
    POItem,
    PurchaseOrder,
    Requisition,
    RequisitionItem,
    _number,
)


def _owned(organization, obj, label):
    if obj.organization_id != organization.id:
        raise ValidationError(f"{label} does not belong to the active organization.")
    return obj


@transaction.atomic
def create_requisition(organization, user, *, warehouse, items,
                       required_date=None, justification=""):
    _owned(organization, warehouse, "Warehouse")
    if not items:
        raise ValidationError("A requisition needs at least one item.")
    requisition = Requisition.objects.create(
        organization=organization,
        number=_number("REQ", organization.id),
        requested_by=user,
        warehouse=warehouse,
        required_date=required_date,
        justification=justification,
    )
    for item in items:
        variant = _owned(organization, item["variant"], "Variant")
        quantity = Decimal(item["quantity"])
        if quantity <= 0:
            raise ValidationError("Quantity must be positive.")
        RequisitionItem.objects.create(
            organization=organization,
            requisition=requisition,
            variant=variant,
            quantity=quantity,
            note=item.get("note", ""),
        )
    return requisition


@transaction.atomic
def submit_requisition(requisition, user=None, request=None):
    if requisition.status != Requisition.STATUS_DRAFT:
        raise ValidationError("Only a draft requisition can be submitted.")
    requisition.status = Requisition.STATUS_SUBMITTED
    requisition.save(update_fields=["status", "updated_at"])
    record_audit(
        requisition.organization, "requisition.submit", "Requisition",
        requisition.id, actor=user,
        new_values={"status": requisition.status}, request=request,
    )
    return requisition


@transaction.atomic
def decide_requisition(requisition, decision, user, note="", request=None):
    if requisition.status != Requisition.STATUS_SUBMITTED:
        raise ValidationError("Requisition is not awaiting a decision.")
    if user is not None and requisition.requested_by_id == user.id:
        raise ValidationError("You cannot approve your own requisition.")
    if decision not in (ApprovalDecision.DECISION_APPROVED, ApprovalDecision.DECISION_REJECTED):
        raise ValidationError("Invalid decision.")

    requisition.status = (
        Requisition.STATUS_APPROVED
        if decision == ApprovalDecision.DECISION_APPROVED
        else Requisition.STATUS_REJECTED
    )
    requisition.save(update_fields=["status", "updated_at"])
    ApprovalDecision.objects.create(
        organization=requisition.organization,
        requisition=requisition,
        decided_by=user,
        decision=decision,
        note=note,
    )
    record_audit(
        requisition.organization, f"requisition.{decision}", "Requisition",
        requisition.id, actor=user,
        new_values={"status": requisition.status}, request=request,
    )
    if requisition.requested_by is not None:
        from apps.notifications.services import enabled, notify

        if enabled(requisition.organization, requisition.requested_by, "approvals"):
            notify(
                requisition.organization,
                requisition.requested_by,
                "requisition_decision",
                f"Requisition {requisition.number} {decision}",
                resource_type="Requisition",
                resource_id=requisition.id,
                dedupe_key=f"requisition-{decision}-{requisition.id}",
            )
    return requisition


@transaction.atomic
def cancel_requisition(requisition, user=None, request=None):
    if requisition.status not in (Requisition.STATUS_DRAFT, Requisition.STATUS_SUBMITTED):
        raise ValidationError("This requisition cannot be cancelled.")
    requisition.status = Requisition.STATUS_CANCELLED
    requisition.save(update_fields=["status", "updated_at"])
    record_audit(
        requisition.organization, "requisition.cancel", "Requisition",
        requisition.id, actor=user, request=request,
    )
    return requisition


@transaction.atomic
def create_purchase_order(organization, user, *, supplier, warehouse, items,
                          order_date, expected_date=None, requisition=None,
                          currency="USD", payment_terms="", shipping_cost=0,
                          tax=0, discount=0, notes=""):
    _owned(organization, supplier, "Supplier")
    _owned(organization, warehouse, "Warehouse")
    if requisition is not None:
        _owned(organization, requisition, "Requisition")
    if not items:
        raise ValidationError("A purchase order needs at least one item.")

    order = PurchaseOrder.objects.create(
        organization=organization,
        number=_number("PO", organization.id),
        supplier=supplier,
        warehouse=warehouse,
        requisition=requisition,
        order_date=order_date,
        expected_date=expected_date,
        currency=currency,
        payment_terms=payment_terms,
        shipping_cost=Decimal(shipping_cost),
        tax=Decimal(tax),
        discount=Decimal(discount),
        notes=notes,
        created_by=user,
    )
    subtotal = Decimal("0")
    for item in items:
        variant = _owned(organization, item["variant"], "Variant")
        ordered = Decimal(item["ordered_quantity"])
        if ordered <= 0:
            raise ValidationError("Ordered quantity must be positive.")
        unit_cost = Decimal(item.get("unit_cost", 0))
        item_tax = Decimal(item.get("tax", 0))
        item_discount = Decimal(item.get("discount", 0))
        line_total = ordered * unit_cost + item_tax - item_discount
        subtotal += line_total
        POItem.objects.create(
            organization=organization,
            order=order,
            variant=variant,
            ordered_quantity=ordered,
            unit_cost=unit_cost,
            tax=item_tax,
            discount=item_discount,
            line_total=line_total,
        )
    order.subtotal = subtotal
    order.grand_total = subtotal + order.shipping_cost + order.tax - order.discount
    order.save(update_fields=["subtotal", "grand_total", "updated_at"])
    record_audit(
        organization, "purchase_order.create", "PurchaseOrder", order.id,
        actor=user, new_values={"grand_total": str(order.grand_total)},
    )
    return order


TRANSITIONS = {
    "submit": {PurchaseOrder.STATUS_DRAFT: PurchaseOrder.STATUS_PENDING_APPROVAL},
    "approve": {PurchaseOrder.STATUS_PENDING_APPROVAL: PurchaseOrder.STATUS_APPROVED},
    "reject": {PurchaseOrder.STATUS_PENDING_APPROVAL: PurchaseOrder.STATUS_CANCELLED},
    "send": {PurchaseOrder.STATUS_APPROVED: PurchaseOrder.STATUS_SENT},
    "acknowledge": {PurchaseOrder.STATUS_SENT: PurchaseOrder.STATUS_ACKNOWLEDGED},
    "cancel": {
        PurchaseOrder.STATUS_DRAFT: PurchaseOrder.STATUS_CANCELLED,
        PurchaseOrder.STATUS_PENDING_APPROVAL: PurchaseOrder.STATUS_CANCELLED,
        PurchaseOrder.STATUS_APPROVED: PurchaseOrder.STATUS_CANCELLED,
        PurchaseOrder.STATUS_SENT: PurchaseOrder.STATUS_CANCELLED,
        PurchaseOrder.STATUS_ACKNOWLEDGED: PurchaseOrder.STATUS_CANCELLED,
    },
    "close": {PurchaseOrder.STATUS_FULLY_RECEIVED: PurchaseOrder.STATUS_CLOSED},
}


@transaction.atomic
def transition_purchase_order(order, action, user=None, request=None):
    allowed = TRANSITIONS.get(action, {})
    target = allowed.get(order.status)
    if target is None:
        raise ValidationError(
            f"Cannot '{action}' a purchase order in status '{order.status}'."
        )
    if action == "approve" and user is not None and order.created_by_id == user.id:
        raise ValidationError("You cannot approve your own purchase order.")

    previous = order.status
    order.status = target
    if action == "approve":
        order.approved_by = user
        order.approved_at = timezone.now()
    order.save(update_fields=["status", "approved_by", "approved_at", "updated_at"])
    record_audit(
        order.organization, f"purchase_order.{action}", "PurchaseOrder",
        order.id, actor=user, previous_values={"status": previous},
        new_values={"status": target}, request=request,
    )
    if order.created_by is not None:
        from apps.notifications.services import enabled, notify

        if enabled(order.organization, order.created_by, "purchase_order_status"):
            notify(
                order.organization,
                order.created_by,
                "purchase_order_status",
                f"Purchase order {order.number} is now {target}",
                resource_type="PurchaseOrder",
                resource_id=order.id,
                dedupe_key=f"po-status-{order.id}-{target}",
            )
    return order
