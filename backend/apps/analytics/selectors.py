from collections import OrderedDict
from datetime import date, timedelta
from decimal import Decimal, ROUND_HALF_UP

from django.db.models import Sum
from django.db.models.functions import TruncMonth

from apps.inventory.forecasting import stock_alerts
from apps.inventory.models import InventoryBalance, StockMovement
from apps.invoices.models import SupplierInvoice
from apps.products.models import Product, ProductVariant
from apps.procurement.models import PurchaseOrder
from apps.suppliers.models import Supplier
from apps.warehouses.models import Warehouse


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


def _as_date(value):
    if not value:
        return None
    try:
        return date.fromisoformat(str(value)[:10])
    except ValueError:
        return None


def dashboard(organization, date_from=None, date_to=None, warehouse=None, category=None):
    start = _as_date(date_from)
    end = _as_date(date_to)

    products = Product.objects.filter(organization=organization)
    variants = ProductVariant.objects.filter(
        organization=organization, is_active=True, product__status=Product.STATUS_ACTIVE
    )
    if category:
        products = products.filter(category_id=category)
        variants = variants.filter(product__category_id=category)

    balances = InventoryBalance.objects.filter(organization=organization)
    if warehouse:
        balances = balances.filter(warehouse_id=warehouse)

    movements = StockMovement.objects.filter(organization=organization)
    if warehouse:
        movements = movements.filter(warehouse_id=warehouse)
    if category:
        movements = movements.filter(variant__product__category_id=category)
    if start:
        movements = movements.filter(created_at__date__gte=start)
    if end:
        movements = movements.filter(created_at__date__lte=end)

    orders = PurchaseOrder.objects.filter(organization=organization)
    if warehouse:
        orders = orders.filter(warehouse_id=warehouse)
    if start:
        orders = orders.filter(order_date__gte=start)
    if end:
        orders = orders.filter(order_date__lte=end)

    inventory_value = sum(
        (b.on_hand * b.average_cost for b in balances), Decimal("0")
    ).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    alerts = stock_alerts(organization)

    recent_movements = [
        {
            "date": str(movement.created_at.date()),
            "type": movement.movement_type,
            "sku": movement.variant.sku,
            "quantity": str(movement.quantity),
        }
        for movement in movements.select_related("variant").order_by("-created_at")[:5]
    ]
    recent_orders = [
        {
            "number": order.number,
            "supplier": order.supplier.name,
            "status": order.status,
            "grand_total": str(order.grand_total),
        }
        for order in orders.select_related("supplier").order_by("-created_at")[:5]
    ]
    top_issued = [
        {"sku": row["variant__sku"], "quantity": str(row["total"] or 0)}
        for row in movements.filter(movement_type=StockMovement.TYPE_ISSUE)
        .values("variant__sku")
        .annotate(total=Sum("quantity"))
        .order_by("-total")[:5]
    ]

    issue_cost = sum(
        (m.quantity * m.unit_cost for m in movements.filter(movement_type=StockMovement.TYPE_ISSUE)),
        Decimal("0"),
    )
    turnover = (issue_cost / inventory_value).quantize(
        Decimal("0.01"), rounding=ROUND_HALF_UP
    ) if inventory_value > 0 else Decimal("0")

    monthly = [
        {
            "month": row["month"].strftime("%Y-%m") if row["month"] else "",
            "total": str(row["total"] or 0),
        }
        for row in orders.annotate(month=TruncMonth("order_date"))
        .values("month")
        .annotate(total=Sum("grand_total"))
        .order_by("month")
    ]

    previous_orders = orders.count()
    previous_movements = movements.count()
    if start and end:
        span = (end - start).days or 1
        previous_start = start - timedelta(days=span)
        previous_end = start - timedelta(days=1)
        previous_orders = PurchaseOrder.objects.filter(
            organization=organization,
            order_date__gte=previous_start,
            order_date__lte=previous_end,
        ).count()
        previous_movements = StockMovement.objects.filter(
            organization=organization,
            created_at__date__gte=previous_start,
            created_at__date__lte=previous_end,
        ).count()

    return {
        "total_products": products.count(),
        "active_skus": variants.count(),
        "total_suppliers": Supplier.objects.filter(organization=organization).count(),
        "total_warehouses": Warehouse.objects.filter(organization=organization).count(),
        "inventory_value": str(inventory_value),
        "low_stock": sum(1 for a in alerts if a["type"] == "low_stock"),
        "out_of_stock": sum(1 for a in alerts if a["type"] == "out_of_stock"),
        "pending_orders": orders.filter(
            status__in=[
                PurchaseOrder.STATUS_APPROVED,
                PurchaseOrder.STATUS_SENT,
                PurchaseOrder.STATUS_ACKNOWLEDGED,
                PurchaseOrder.STATUS_PARTIALLY_RECEIVED,
            ]
        ).count(),
        "awaiting_approval": orders.filter(status=PurchaseOrder.STATUS_PENDING_APPROVAL).count(),
        "partially_received": orders.filter(status=PurchaseOrder.STATUS_PARTIALLY_RECEIVED).count(),
        "recent_movements": recent_movements,
        "recent_orders": recent_orders,
        "top_issued": top_issued,
        "fast_moving": top_issued[:3],
        "slow_moving": [
            {"sku": a["sku"], "idle_days": a.get("idle_days")}
            for a in alerts
            if a["type"] in {"slow_moving", "dead_stock"}
        ],
        "inventory_turnover": str(turnover),
        "monthly_purchasing": monthly,
        "comparison": {
            "orders_current": orders.count(),
            "orders_previous": previous_orders,
            "movements_current": movements.count(),
            "movements_previous": previous_movements,
        },
    }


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
