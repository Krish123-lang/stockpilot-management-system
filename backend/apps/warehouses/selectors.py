from .models import StorageLocation, Warehouse


def warehouses_for_organization(organization):
    return (
        Warehouse.objects.filter(organization=organization)
        .select_related("manager")
        .order_by("created_at")
    )


def locations_for_organization(organization, warehouse=None):
    queryset = StorageLocation.objects.filter(organization=organization).select_related(
        "warehouse"
    )
    if warehouse is not None:
        queryset = queryset.filter(warehouse=warehouse)
    return queryset
