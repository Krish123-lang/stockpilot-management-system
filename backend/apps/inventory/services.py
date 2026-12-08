from decimal import Decimal, ROUND_HALF_UP

from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction

from apps.audit.models import IdempotencyKey
from apps.audit.services import record as record_audit

from .models import InventoryBalance, StockAdjustment, StockMovement, StockTransfer


def _ensure_owned(organization, obj, label):
    if obj.organization_id != organization.id:
        raise ValidationError(f"{label} does not belong to the active organization.")


def _locked_balance(organization, variant, warehouse, location):
    """Get the balance row under a row lock, creating it safely if absent."""
    _ensure_owned(organization, variant, "Variant")
    _ensure_owned(organization, warehouse, "Warehouse")
    _ensure_owned(organization, location, "Location")
    if location.warehouse_id != warehouse.id:
        raise ValidationError("Location does not belong to the warehouse.")

    lookup = dict(
        organization=organization,
        variant=variant,
        warehouse=warehouse,
        location=location,
    )
    try:
        return InventoryBalance.objects.select_for_update().get(**lookup)
    except InventoryBalance.DoesNotExist:
        try:
            with transaction.atomic():
                return InventoryBalance.objects.create(**lookup)
        except IntegrityError:
            return InventoryBalance.objects.select_for_update().get(**lookup)


def _positive(quantity):
    value = Decimal(quantity)
    if value <= 0:
        raise ValidationError("Quantity must be greater than zero.")
    return value


def _replay(organization, key, operation):
    if not key:
        return None
    existing = IdempotencyKey.objects.filter(organization=organization, key=key).first()
    if existing:
        return existing.response
    return None


def _store_key(organization, key, operation, response):
    if key:
        IdempotencyKey.objects.create(
            organization=organization, key=key, operation=operation, response=response
        )


def _movement(organization, variant, warehouse, location, movement_type, quantity,
              unit_cost, performed_by, reference_type, reference_id, note):
    return StockMovement.objects.create(
        organization=organization,
        variant=variant,
        warehouse=warehouse,
        location=location,
        movement_type=movement_type,
        quantity=quantity,
        unit_cost=unit_cost,
        performed_by=performed_by,
        reference_type=reference_type or "",
        reference_id=reference_id,
        note=note or "",
    )


@transaction.atomic
def receive_stock(organization, *, variant, warehouse, location, quantity,
                  unit_cost=0, performed_by=None, reference_type="", reference_id=None,
                  note="", request=None, idempotency_key=None):
    replay = _replay(organization, idempotency_key, "inventory.receive")
    if replay is not None:
        return replay

    quantity = _positive(quantity)
    unit_cost = Decimal(unit_cost)
    balance = _locked_balance(organization, variant, warehouse, location)
    before = str(balance.on_hand)

    total_before = balance.on_hand
    total_cost = (total_before * balance.average_cost) + (quantity * unit_cost)
    total_after = total_before + quantity
    balance.average_cost = (total_cost / total_after).quantize(
        Decimal("0.01"), rounding=ROUND_HALF_UP
    )
    balance.on_hand = total_after
    balance.save(update_fields=["on_hand", "average_cost", "updated_at"])

    movement = _movement(
        organization, variant, warehouse, location, StockMovement.TYPE_RECEIPT,
        quantity, unit_cost, performed_by, reference_type, reference_id, note,
    )
    record_audit(
        organization, "inventory.receive", "StockMovement", movement.id,
        actor=performed_by, previous_values={"on_hand": before},
        new_values={"on_hand": str(balance.on_hand)}, request=request,
    )
    response = {"movement_id": str(movement.id)}
    _store_key(organization, idempotency_key, "inventory.receive", response)
    return response


@transaction.atomic
def issue_stock(organization, *, variant, warehouse, location, quantity,
                performed_by=None, reference_type="", reference_id=None, note="",
                request=None, idempotency_key=None):
    replay = _replay(organization, idempotency_key, "inventory.issue")
    if replay is not None:
        return replay

    quantity = _positive(quantity)
    balance = _locked_balance(organization, variant, warehouse, location)
    if balance.available < quantity:
        raise ValidationError(
            f"Insufficient available stock: {balance.available} < {quantity}"
        )
    before = str(balance.on_hand)
    balance.on_hand -= quantity
    balance.save(update_fields=["on_hand", "updated_at"])

    movement = _movement(
        organization, variant, warehouse, location, StockMovement.TYPE_ISSUE,
        quantity, balance.average_cost, performed_by, reference_type, reference_id, note,
    )
    record_audit(
        organization, "inventory.issue", "StockMovement", movement.id,
        actor=performed_by, previous_values={"on_hand": before},
        new_values={"on_hand": str(balance.on_hand)}, request=request,
    )
    response = {"movement_id": str(movement.id)}
    _store_key(organization, idempotency_key, "inventory.issue", response)
    return response


@transaction.atomic
def adjust_stock(organization, *, variant, warehouse, location, quantity_delta,
                 reason, performed_by=None, request=None):
    delta = Decimal(quantity_delta)
    if delta == 0:
        raise ValidationError("Adjustment delta cannot be zero.")
    balance = _locked_balance(organization, variant, warehouse, location)
    before = str(balance.on_hand)
    movement_type = (
        StockMovement.TYPE_ADJUSTMENT_IN if delta > 0 else StockMovement.TYPE_ADJUSTMENT_OUT
    )
    quantity = abs(delta)
    if delta < 0 and balance.available < quantity:
        raise ValidationError("Adjustment would make available stock negative.")

    adjustment = StockAdjustment.objects.create(
        organization=organization,
        variant=variant,
        warehouse=warehouse,
        location=location,
        quantity_delta=delta,
        reason=reason,
        requested_by=performed_by,
        status=StockAdjustment.STATUS_COMPLETED,
        approved_by=performed_by,
    )
    balance.on_hand += delta
    balance.save(update_fields=["on_hand", "updated_at"])
    _movement(
        organization, variant, warehouse, location, movement_type, quantity,
        balance.average_cost, performed_by, "StockAdjustment", adjustment.id, reason,
    )
    record_audit(
        organization, "inventory.adjust", "StockAdjustment", adjustment.id,
        actor=performed_by, previous_values={"on_hand": before},
        new_values={"on_hand": str(balance.on_hand), "delta": str(delta)}, request=request,
    )
    return adjustment


@transaction.atomic
def reserve_stock(organization, *, variant, warehouse, location, quantity,
                  performed_by=None, request=None):
    quantity = _positive(quantity)
    balance = _locked_balance(organization, variant, warehouse, location)
    if balance.available < quantity:
        raise ValidationError("Insufficient available stock to reserve.")
    before = str(balance.reserved)
    balance.reserved += quantity
    balance.save(update_fields=["reserved", "updated_at"])
    _movement(
        organization, variant, warehouse, location, StockMovement.TYPE_RESERVE,
        quantity, balance.average_cost, performed_by, "", None, "Reservation",
    )
    record_audit(
        organization, "inventory.reserve", "InventoryBalance", balance.id,
        actor=performed_by, previous_values={"reserved": before},
        new_values={"reserved": str(balance.reserved)}, request=request,
    )
    return balance


@transaction.atomic
def release_stock(organization, *, variant, warehouse, location, quantity,
                  performed_by=None, request=None):
    quantity = _positive(quantity)
    balance = _locked_balance(organization, variant, warehouse, location)
    if balance.reserved < quantity:
        raise ValidationError("Cannot release more than reserved.")
    before = str(balance.reserved)
    balance.reserved -= quantity
    balance.save(update_fields=["reserved", "updated_at"])
    _movement(
        organization, variant, warehouse, location, StockMovement.TYPE_RELEASE,
        quantity, balance.average_cost, performed_by, "", None, "Release",
    )
    record_audit(
        organization, "inventory.release", "InventoryBalance", balance.id,
        actor=performed_by, previous_values={"reserved": before},
        new_values={"reserved": str(balance.reserved)}, request=request,
    )
    return balance


@transaction.atomic
def mark_damaged(organization, *, variant, warehouse, location, quantity,
                 performed_by=None, request=None):
    quantity = _positive(quantity)
    balance = _locked_balance(organization, variant, warehouse, location)
    if balance.available < quantity:
        raise ValidationError("Insufficient stock to mark as damaged.")
    balance.on_hand -= quantity
    balance.damaged += quantity
    balance.save(update_fields=["on_hand", "damaged", "updated_at"])
    _movement(
        organization, variant, warehouse, location, StockMovement.TYPE_DAMAGE_IN,
        quantity, balance.average_cost, performed_by, "", None, "Damaged stock",
    )
    record_audit(
        organization, "inventory.damage", "InventoryBalance", balance.id,
        actor=performed_by, new_values={"damaged": str(balance.damaged)}, request=request,
    )
    return balance


@transaction.atomic
def transfer_stock(organization, *, variant, from_warehouse, from_location,
                   to_warehouse, to_location, quantity, performed_by=None, request=None):
    quantity = _positive(quantity)
    if from_warehouse.id == to_warehouse.id and from_location.id == to_location.id:
        raise ValidationError("Source and destination must differ.")

    source = _locked_balance(organization, variant, from_warehouse, from_location)
    dest = _locked_balance(organization, variant, to_warehouse, to_location)
    if source.available < quantity:
        raise ValidationError("Insufficient stock to transfer.")

    source.on_hand -= quantity
    dest.on_hand += quantity
    source.save(update_fields=["on_hand", "updated_at"])
    dest.save(update_fields=["on_hand", "updated_at"])

    transfer = StockTransfer.objects.create(
        organization=organization,
        variant=variant,
        from_warehouse=from_warehouse,
        from_location=from_location,
        to_warehouse=to_warehouse,
        to_location=to_location,
        quantity=quantity,
        status=StockTransfer.STATUS_COMPLETED,
        created_by=performed_by,
    )
    _movement(
        organization, variant, from_warehouse, from_location, StockMovement.TYPE_TRANSFER_OUT,
        quantity, source.average_cost, performed_by, "StockTransfer", transfer.id, "Transfer",
    )
    _movement(
        organization, variant, to_warehouse, to_location, StockMovement.TYPE_TRANSFER_IN,
        quantity, source.average_cost, performed_by, "StockTransfer", transfer.id, "Transfer",
    )
    record_audit(
        organization, "inventory.transfer", "StockTransfer", transfer.id,
        actor=performed_by, new_values={"quantity": str(quantity)}, request=request,
    )
    return transfer
