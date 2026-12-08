from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models

from common.models import TimeStampedModel, UUIDModel


def _invoice_number(organization_id):
    import uuid

    return f"INV-{str(organization_id)[:8]}-{uuid.uuid4().hex[:8].upper()}"


class SupplierInvoice(UUIDModel, TimeStampedModel):
    STATUS_UNPAID = "unpaid"
    STATUS_PARTIAL = "partially_paid"
    STATUS_PAID = "paid"
    STATUS_OVERDUE = "overdue"
    STATUS_DISPUTED = "disputed"
    STATUS_CHOICES = [
        (STATUS_UNPAID, "Unpaid"),
        (STATUS_PARTIAL, "Partially paid"),
        (STATUS_PAID, "Paid"),
        (STATUS_OVERDUE, "Overdue"),
        (STATUS_DISPUTED, "Disputed"),
    ]

    organization = models.ForeignKey(
        "organizations.Organization", on_delete=models.CASCADE, related_name="invoices"
    )
    number = models.CharField(max_length=50)
    supplier = models.ForeignKey(
        "suppliers.Supplier", on_delete=models.PROTECT, related_name="invoices"
    )
    purchase_order = models.ForeignKey(
        "procurement.PurchaseOrder", on_delete=models.SET_NULL, null=True, blank=True,
        related_name="invoices",
    )
    invoice_date = models.DateField()
    due_date = models.DateField(null=True, blank=True)
    currency = models.CharField(max_length=10, default="USD")
    shipping_cost = models.DecimalField(max_digits=18, decimal_places=2, default=0)
    tax = models.DecimalField(max_digits=18, decimal_places=2, default=0)
    discount = models.DecimalField(max_digits=18, decimal_places=2, default=0)
    subtotal = models.DecimalField(max_digits=18, decimal_places=2, default=0)
    grand_total = models.DecimalField(max_digits=18, decimal_places=2, default=0)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_UNPAID)
    notes = models.TextField(blank=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["organization", "number"], name="uniq_invoice_number"
            )
        ]
        indexes = [
            models.Index(fields=["organization", "status"]),
            models.Index(fields=["organization", "supplier"]),
        ]

    @property
    def paid_amount(self):
        return sum((payment.amount for payment in self.payments.all()), 0)

    @property
    def outstanding(self):
        return self.grand_total - self.paid_amount


class InvoiceItem(UUIDModel, TimeStampedModel):
    organization = models.ForeignKey(
        "organizations.Organization", on_delete=models.CASCADE, related_name="invoice_items"
    )
    invoice = models.ForeignKey(
        SupplierInvoice, on_delete=models.CASCADE, related_name="items"
    )
    po_item = models.ForeignKey(
        "procurement.POItem", on_delete=models.SET_NULL, null=True, blank=True,
        related_name="invoice_items",
    )
    description = models.CharField(max_length=200)
    quantity = models.DecimalField(
        max_digits=18, decimal_places=4, default=0, validators=[MinValueValidator(0)]
    )
    unit_price = models.DecimalField(max_digits=18, decimal_places=2, default=0)
    tax = models.DecimalField(max_digits=18, decimal_places=2, default=0)
    discount = models.DecimalField(max_digits=18, decimal_places=2, default=0)
    line_total = models.DecimalField(max_digits=18, decimal_places=2, default=0)


class ThreeWayMatchFlag(UUIDModel, TimeStampedModel):
    organization = models.ForeignKey(
        "organizations.Organization", on_delete=models.CASCADE, related_name="match_flags"
    )
    invoice = models.ForeignKey(
        SupplierInvoice, on_delete=models.CASCADE, related_name="flags"
    )
    invoice_item = models.ForeignKey(
        InvoiceItem, on_delete=models.CASCADE, related_name="flags", null=True, blank=True
    )
    flag_type = models.CharField(max_length=50)
    message = models.TextField()
    severity = models.CharField(max_length=20, default="warning")
    reviewed = models.BooleanField(default=False)
