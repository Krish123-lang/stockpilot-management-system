from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models

from common.models import TimeStampedModel, UUIDModel


def _grn_number(organization_id):
    import uuid

    return f"GRN-{str(organization_id)[:8]}-{uuid.uuid4().hex[:8].upper()}"


class GoodsReceivedNote(UUIDModel, TimeStampedModel):
    organization = models.ForeignKey(
        "organizations.Organization", on_delete=models.CASCADE, related_name="grns"
    )
    number = models.CharField(max_length=50)
    purchase_order = models.ForeignKey(
        "procurement.PurchaseOrder", on_delete=models.PROTECT, related_name="grns"
    )
    received_date = models.DateField()
    warehouse = models.ForeignKey(
        "warehouses.Warehouse", on_delete=models.PROTECT, related_name="grns"
    )
    location = models.ForeignKey(
        "warehouses.StorageLocation", on_delete=models.PROTECT, related_name="grns"
    )
    received_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True
    )
    notes = models.TextField(blank=True)
    idempotency_key = models.CharField(max_length=128, blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["organization", "number"], name="uniq_grn_number"
            )
        ]
        indexes = [models.Index(fields=["organization", "purchase_order"])]


class GRNItem(UUIDModel, TimeStampedModel):
    organization = models.ForeignKey(
        "organizations.Organization", on_delete=models.CASCADE, related_name="grn_items"
    )
    grn = models.ForeignKey(
        GoodsReceivedNote, on_delete=models.CASCADE, related_name="items"
    )
    po_item = models.ForeignKey(
        "procurement.POItem", on_delete=models.PROTECT, related_name="grn_items"
    )
    received_quantity = models.DecimalField(
        max_digits=18, decimal_places=4, default=0, validators=[MinValueValidator(0)]
    )
    rejected_quantity = models.DecimalField(
        max_digits=18, decimal_places=4, default=0, validators=[MinValueValidator(0)]
    )
    damaged_quantity = models.DecimalField(
        max_digits=18, decimal_places=4, default=0, validators=[MinValueValidator(0)]
    )
    batch_number = models.CharField(max_length=100, blank=True)
    expiry_date = models.DateField(null=True, blank=True)
    location = models.ForeignKey(
        "warehouses.StorageLocation", on_delete=models.PROTECT, related_name="grn_items"
    )

    def __str__(self):
        return f"{self.grn.number} - {self.po_item.variant.sku}"
