from .models import ApprovalDecision, PurchaseOrder, Requisition


def requisitions_for_organization(organization):
    return (
        Requisition.objects.filter(organization=organization)
        .select_related("warehouse", "requested_by")
        .prefetch_related("items")
        .order_by("-created_at")
    )


def purchase_orders_for_organization(organization):
    return (
        PurchaseOrder.objects.filter(organization=organization)
        .select_related("supplier", "warehouse", "created_by", "approved_by")
        .prefetch_related("items")
        .order_by("-created_at")
    )


def decisions_for_requisition(requisition):
    return ApprovalDecision.objects.filter(requisition=requisition).select_related(
        "decided_by"
    )
