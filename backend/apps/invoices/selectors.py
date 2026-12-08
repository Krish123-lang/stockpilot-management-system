from .models import SupplierInvoice


def invoices_for_organization(organization):
    return (
        SupplierInvoice.objects.filter(organization=organization)
        .select_related("supplier", "purchase_order")
        .prefetch_related("items", "flags", "payments")
        .order_by("-created_at")
    )
