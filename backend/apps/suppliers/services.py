from django.core.exceptions import ValidationError
from django.db import transaction

from .models import Supplier, SupplierProduct


def create_supplier(organization, *, name, code, **extra):
    return Supplier.objects.create(
        organization=organization, name=name, code=code, **extra
    )


def archive_supplier(supplier):
    """Suppliers with purchase history are archived, never deleted."""
    supplier.status = Supplier.STATUS_INACTIVE
    supplier.save(update_fields=["status", "updated_at"])
    return supplier


def add_supplier_product(organization, supplier, variant, *, supplier_code="",
                         unit_price=0, is_preferred=False, lead_time_days=0):
    if supplier.organization_id != organization.id:
        raise ValidationError("Supplier does not belong to the active organization.")
    if variant.organization_id != organization.id:
        raise ValidationError("Variant does not belong to the active organization.")
    with transaction.atomic():
        if is_preferred:
            SupplierProduct.objects.filter(
                organization=organization, variant=variant, is_preferred=True
            ).update(is_preferred=False)
        return SupplierProduct.objects.create(
            organization=organization,
            supplier=supplier,
            variant=variant,
            supplier_code=supplier_code,
            unit_price=unit_price,
            is_preferred=is_preferred,
            lead_time_days=lead_time_days,
        )
