from decimal import Decimal

from django.core.exceptions import ValidationError
from django.db import transaction

from apps.audit.models import IdempotencyKey
from apps.audit.services import record as record_audit
from apps.invoices.models import SupplierInvoice

from .models import Payment, _payment_number


@transaction.atomic
def record_payment(organization, user, *, invoice, amount, payment_date,
                   method="", reference="", notes="", request=None,
                   idempotency_key=None):
    if idempotency_key:
        existing = IdempotencyKey.objects.filter(
            organization=organization, key=idempotency_key, operation="payment.create"
        ).first()
        if existing:
            return existing.response

    if invoice.organization_id != organization.id:
        raise ValidationError("Invoice does not belong to the active organization.")
    amount = Decimal(amount)
    if amount <= 0:
        raise ValidationError("Payment amount must be positive.")
    if amount > invoice.outstanding:
        raise ValidationError("Payment exceeds the outstanding balance.")

    payment = Payment.objects.create(
        organization=organization,
        number=_payment_number(organization.id),
        invoice=invoice,
        payment_date=payment_date,
        amount=amount,
        method=method,
        reference=reference,
        notes=notes,
        recorded_by=user,
        idempotency_key=idempotency_key or "",
    )
    outstanding = invoice.outstanding
    if outstanding <= 0:
        invoice.status = SupplierInvoice.STATUS_PAID
    elif invoice.paid_amount > 0:
        invoice.status = SupplierInvoice.STATUS_PARTIAL
    invoice.save(update_fields=["status", "updated_at"])
    record_audit(
        organization, "payment.create", "Payment", payment.id,
        actor=user, new_values={"amount": str(amount)}, request=request,
    )
    response = {"payment_id": str(payment.id), "invoice_status": invoice.status}
    if idempotency_key:
        IdempotencyKey.objects.create(
            organization=organization,
            key=idempotency_key,
            operation="payment.create",
            response=response,
        )
    return response
