from django.conf import settings
from django.db import models

from common.models import TimeStampedModel, UUIDModel


def _payment_number(organization_id):
    import uuid

    return f"PAY-{str(organization_id)[:8]}-{uuid.uuid4().hex[:8].upper()}"


class Payment(UUIDModel, TimeStampedModel):
    organization = models.ForeignKey(
        "organizations.Organization", on_delete=models.CASCADE, related_name="payments"
    )
    number = models.CharField(max_length=50)
    invoice = models.ForeignKey(
        "invoices.SupplierInvoice", on_delete=models.PROTECT, related_name="payments"
    )
    payment_date = models.DateField()
    amount = models.DecimalField(max_digits=18, decimal_places=2)
    method = models.CharField(max_length=50, blank=True)
    reference = models.CharField(max_length=100, blank=True)
    notes = models.TextField(blank=True)
    recorded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True
    )
    idempotency_key = models.CharField(max_length=128, blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["organization", "number"], name="uniq_payment_number"
            )
        ]
        indexes = [models.Index(fields=["organization", "invoice"])]
