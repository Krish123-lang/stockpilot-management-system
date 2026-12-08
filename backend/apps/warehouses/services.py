from django.db import transaction

from .models import StorageLocation, Warehouse


def create_warehouse(organization, *, name, code, manager=None, **extra):
    with transaction.atomic():
        warehouse = Warehouse.objects.create(
            organization=organization, name=name, code=code, manager=manager, **extra
        )
        StorageLocation.objects.create(
            organization=organization,
            warehouse=warehouse,
            name="Default",
            code="DEFAULT",
        )
    return warehouse


def create_location(organization, warehouse, *, name, code):
    return StorageLocation.objects.create(
        organization=organization, warehouse=warehouse, name=name, code=code
    )
