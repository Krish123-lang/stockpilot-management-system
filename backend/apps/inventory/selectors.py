from .models import InventoryBalance, StockAdjustment, StockMovement, StockTransfer


def balances_for_organization(organization):
    return (
        InventoryBalance.objects.filter(organization=organization)
        .select_related("variant", "warehouse", "location")
        .order_by("created_at")
    )


def movements_for_organization(organization):
    return (
        StockMovement.objects.filter(organization=organization)
        .select_related("variant", "warehouse", "location", "performed_by")
        .order_by("-created_at")
    )


def adjustments_for_organization(organization):
    return (
        StockAdjustment.objects.filter(organization=organization)
        .select_related("variant", "warehouse", "location")
        .order_by("-created_at")
    )


def transfers_for_organization(organization):
    return (
        StockTransfer.objects.filter(organization=organization)
        .select_related("variant", "from_warehouse", "to_warehouse")
        .order_by("-created_at")
    )
