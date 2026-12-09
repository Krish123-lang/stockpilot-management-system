from celery import shared_task
from django.utils import timezone

from apps.inventory.forecasting import refresh_suggestions
from apps.organizations.models import Membership, Organization

from .services import enabled, notify


@shared_task
def scan_low_stock():
    """Refresh suggestions and notify members who opted into low-stock alerts."""
    total = 0
    for organization in Organization.objects.filter(is_active=True):
        suggestions = refresh_suggestions(organization)
        total += len(suggestions)
        for suggestion in suggestions:
            if suggestion.suggested_order_quantity <= 0:
                continue
            for membership in Membership.objects.filter(
                organization=organization, is_active=True
            ).select_related("user"):
                if not enabled(organization, membership.user, "low_stock"):
                    continue
                notify(
                    organization,
                    membership.user,
                    "low_stock",
                    f"Low stock: {suggestion.variant.sku}",
                    (
                        f"Available {suggestion.available}, suggested order "
                        f"{suggestion.suggested_order_quantity}."
                    ),
                    resource_type="ReorderSuggestion",
                    resource_id=suggestion.id,
                    dedupe_key=f"low-stock-{suggestion.id}-{timezone.now().date()}",
                )
    return total


@shared_task
def remind_overdue():
    """Notify organization owners about overdue supplier invoices."""
    from apps.invoices.models import SupplierInvoice

    count = 0
    invoices = SupplierInvoice.objects.filter(
        due_date__lt=timezone.now().date(),
        status__in=[
            SupplierInvoice.STATUS_UNPAID,
            SupplierInvoice.STATUS_PARTIAL,
            SupplierInvoice.STATUS_OVERDUE,
        ],
    ).select_related("organization", "supplier")
    for invoice in invoices:
        for membership in Membership.objects.filter(
            organization=invoice.organization, is_active=True, role__codename="owner"
        ).select_related("user"):
            if not enabled(invoice.organization, membership.user, "invoice_due"):
                continue
            notify(
                invoice.organization,
                membership.user,
                "invoice_due",
                f"Overdue invoice: {invoice.number}",
                f"{invoice.supplier.name} · outstanding {invoice.outstanding}",
                resource_type="SupplierInvoice",
                resource_id=invoice.id,
                dedupe_key=f"overdue-invoice-{invoice.id}-{timezone.now().date()}",
            )
            count += 1
    return count
