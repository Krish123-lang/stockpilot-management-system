from .models import GoodsReceivedNote


def grns_for_organization(organization, purchase_order=None):
    queryset = (
        GoodsReceivedNote.objects.filter(organization=organization)
        .select_related("purchase_order", "warehouse", "location", "received_by")
        .prefetch_related("items")
        .order_by("-created_at")
    )
    if purchase_order is not None:
        queryset = queryset.filter(purchase_order=purchase_order)
    return queryset
