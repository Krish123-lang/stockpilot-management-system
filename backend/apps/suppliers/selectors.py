from .models import Supplier, SupplierProduct


def suppliers_for_organization(organization):
    return (
        Supplier.objects.filter(organization=organization)
        .prefetch_related("products")
        .order_by("created_at")
    )


def supplier_products_for_organization(organization, supplier=None):
    queryset = SupplierProduct.objects.filter(organization=organization).select_related(
        "supplier", "variant"
    )
    if supplier is not None:
        queryset = queryset.filter(supplier=supplier)
    return queryset
