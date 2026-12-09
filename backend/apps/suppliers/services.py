from django.core.exceptions import ValidationError
from django.db import transaction

from apps.audit.services import record as record_audit

from .models import Supplier, SupplierProduct


def create_supplier(organization, *, name, code, user=None, request=None, **extra):
    supplier = Supplier.objects.create(
        organization=organization, name=name, code=code, **extra
    )
    record_audit(
        organization, "supplier.create", "Supplier", supplier.id,
        actor=user, new_values={"name": name, "code": code}, request=request,
    )
    return supplier


def archive_supplier(supplier, user=None, request=None):
    """Suppliers with purchase history are archived, never deleted."""
    previous = supplier.status
    supplier.status = Supplier.STATUS_INACTIVE
    supplier.save(update_fields=["status", "updated_at"])
    record_audit(
        supplier.organization, "supplier.archive", "Supplier", supplier.id,
        actor=user, previous_values={"status": previous},
        new_values={"status": supplier.status}, request=request,
    )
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
