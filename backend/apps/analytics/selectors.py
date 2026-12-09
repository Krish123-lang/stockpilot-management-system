from collections import OrderedDict
from decimal import Decimal, ROUND_HALF_UP

from django.db.models import Sum
from django.db.models.functions import TruncMonth

from apps.inventory.forecasting import stock_alerts
from apps.inventory.models import InventoryBalance, StockMovement
from apps.invoices.models import SupplierInvoice
from apps.procurement.models import PurchaseOrder


def stock_valuation(organization):
    rows = []
    balances = InventoryBalance.objects.filter(organization=organization).select_related(
        "variant", "warehouse", "location"
    )
    for balance in balances:
        rows.append(
            {
                "sku": balance.variant.sku,
                "variant": balance.variant.name,
                "warehouse": balance.warehouse.name,
                "location": balance.location.name,
                "on_hand": str(balance.on_hand),
                "available": str(balance.available),
                "average_cost": str(balance.average_cost),
                "valuation": str(
                    (balance.on_hand * balance.average_cost).quantize(
                        Decimal("0.01"), rounding=ROUND_HALF_UP
                    )
                ),
            }
        )
    return rows


def low_stock_report(organization):
    return [
        alert
        for alert in stock_alerts(organization)
        if alert["type"] in {"low_stock", "out_of_stock"}
    ]


def stock_movement_report(organization, date_from=None, date_to=None,
                          movement_type=None, variant=None):
    queryset = StockMovement.objects.filter(organization=organization).select_related(
        "variant", "warehouse"
    )
    if date_from:
        queryset = queryset.filter(created_at__date__gte=date_from)
    if date_to:
        queryset = queryset.filter(created_at__date__lte=date_to)
    if movement_type:
        queryset = queryset.filter(movement_type=movement_type)
    if variant:
        queryset = queryset.filter(variant_id=variant)
    return [
        {
            "created_at": str(movement.created_at),
            "sku": movement.variant.sku,
            "warehouse": movement.warehouse.name,
            "movement_type": movement.movement_type,
            "quantity": str(movement.quantity),
            "unit_cost": str(movement.unit_cost),
        }
        for movement in queryset.order_by("-created_at")
    ]


def purchase_order_report(organization, date_from=None, date_to=None, status=None,
                          supplier=None):
    queryset = PurchaseOrder.objects.filter(organization=organization).select_related(
        "supplier", "warehouse"
    )
    if date_from:
        queryset = queryset.filter(order_date__gte=date_from)
    if date_to:
        queryset = queryset.filter(order_date__lte=date_to)
    if status:
        queryset = queryset.filter(status=status)
    if supplier:
        queryset = queryset.filter(supplier_id=supplier)
    return [
        {
            "number": order.number,
            "supplier": order.supplier.name,
            "warehouse": order.warehouse.name,
            "order_date": str(order.order_date),
            "status": order.status,
            "grand_total": str(order.grand_total),
        }
        for order in queryset.order_by("-created_at")
    ]


def supplier_spending(organization):
    rows = (
        PurchaseOrder.objects.filter(organization=organization)
        .values("supplier__name")
        .annotate(total=Sum("grand_total"))
        .order_by("-total")
    )
    return [
        {
            "supplier": row["supplier__name"],
            "total": str(row["total"] or Decimal("0")),
        }
        for row in rows
    ]


def outstanding_invoices(organization):
    return [
        {
            "number": invoice.number,
            "supplier": invoice.supplier.name,
            "due_date": str(invoice.due_date) if invoice.due_date else "",
            "grand_total": str(invoice.grand_total),
            "paid_amount": str(invoice.paid_amount),
            "outstanding": str(invoice.outstanding),
            "status": invoice.status,
        }
        for invoice in SupplierInvoice.objects.filter(organization=organization)
        .select_related("supplier")
        .prefetch_related("payments")
        .order_by("-created_at")
    ]


def expenditure_over_time(organization):
    rows = (
        PurchaseOrder.objects.filter(organization=organization)
        .annotate(month=TruncMonth("order_date"))
        .values("month")
        .annotate(total=Sum("grand_total"))
        .order_by("month")
    )
    return [
        {"month": row["month"].strftime("%Y-%m") if row["month"] else "", "total": str(row["total"] or 0)}
        for row in rows
    ]
