"""Deterministic stock forecasting.

This module is intentionally separate from views and services so a better
algorithm can be introduced later without touching the API layer.
"""

from datetime import timedelta
from decimal import Decimal

from django.db import transaction
from django.db.models import Sum
from django.utils import timezone

from apps.procurement.models import POItem, PurchaseOrder

from .models import InventoryBalance, ReorderSuggestion, StockMovement

OUTBOUND_TYPES = [
    StockMovement.TYPE_ISSUE,
    StockMovement.TYPE_DAMAGE_OUT,
    StockMovement.TYPE_TRANSFER_OUT,
]
OPEN_PO_STATUSES = [
    PurchaseOrder.STATUS_APPROVED,
    PurchaseOrder.STATUS_SENT,
    PurchaseOrder.STATUS_ACKNOWLEDGED,
    PurchaseOrder.STATUS_PARTIALLY_RECEIVED,
]


def average_daily_demand(organization, variant, days=30):
    since = timezone.now().date() - timedelta(days=days)
    total = (
        StockMovement.objects.filter(
            organization=organization,
            variant=variant,
            movement_type__in=OUTBOUND_TYPES,
            created_at__date__gte=since,
        ).aggregate(total=Sum("quantity"))["total"]
        or Decimal("0")
    )
    return total / Decimal(days)


def incoming_quantity(organization, variant):
    items = POItem.objects.filter(
        organization=organization,
        variant=variant,
        order__status__in=OPEN_PO_STATUSES,
    )
    total = sum(
        (item.ordered_quantity - item.received_quantity - item.rejected_quantity)
        for item in items
    )
    return max(total, Decimal("0"))


def reorder_point(variant, avg_daily_demand):
    lead_time = Decimal(variant.lead_time_days or 30)
    safety_stock = variant.safety_stock or variant.min_stock_level
    return avg_daily_demand * lead_time + safety_stock


def suggested_quantity(point, available, incoming, minimum_order_quantity):
    shortfall = point - available - incoming
    if shortfall <= 0:
        return Decimal("0")
    return max(shortfall, minimum_order_quantity)


@transaction.atomic
def refresh_suggestions(organization, days=30):
    suggestions = []
    balances = InventoryBalance.objects.filter(organization=organization).select_related(
        "variant", "warehouse", "location"
    )
    for balance in balances:
        avg = average_daily_demand(organization, balance.variant, days)
        point = reorder_point(balance.variant, avg)
        incoming = incoming_quantity(organization, balance.variant)
        suggested = suggested_quantity(
            point,
            balance.available,
            incoming,
            balance.variant.minimum_order_quantity,
        )
        suggestion, _ = ReorderSuggestion.objects.update_or_create(
            organization=organization,
            variant=balance.variant,
            warehouse=balance.warehouse,
            location=balance.location,
            defaults={
                "available": balance.available,
                "average_daily_demand": avg,
                "daily_demand_window_days": days,
                "lead_time_days": balance.variant.lead_time_days,
                "safety_stock": balance.variant.safety_stock or balance.variant.min_stock_level,
                "reorder_point": point,
                "incoming_quantity": incoming,
                "suggested_order_quantity": suggested,
            },
        )
        suggestions.append(suggestion)
    return suggestions


def stock_alerts(organization, window_days=30, slow_days=30, dead_days=90):
    alerts = []
    today = timezone.now().date()
    balances = InventoryBalance.objects.filter(organization=organization).select_related(
        "variant", "warehouse"
    )
    for balance in balances:
        sku = balance.variant.sku
        warehouse = balance.warehouse.name
        base = {"sku": sku, "warehouse": warehouse}
        if balance.available <= 0:
            alerts.append({**base, "type": "out_of_stock", "quantity": str(balance.available)})
        else:
            threshold = max(balance.variant.reorder_level, balance.variant.safety_stock)
            if threshold and balance.available <= threshold:
                alerts.append({**base, "type": "low_stock", "quantity": str(balance.available)})

        if balance.variant.max_stock_level and balance.on_hand > balance.variant.max_stock_level:
            alerts.append({**base, "type": "overstock", "quantity": str(balance.on_hand)})

        last_outbound = (
            StockMovement.objects.filter(
                organization=organization,
                variant=balance.variant,
                movement_type=StockMovement.TYPE_ISSUE,
            )
            .order_by("-created_at")
            .first()
        )
        idle_days = (today - last_outbound.created_at.date()).days if last_outbound else None
        if balance.on_hand > 0 and (idle_days is None or idle_days >= dead_days):
            alerts.append({**base, "type": "dead_stock", "idle_days": idle_days})
        elif idle_days is not None and idle_days >= slow_days:
            alerts.append({**base, "type": "slow_moving", "idle_days": idle_days})
    return alerts
