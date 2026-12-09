from celery import shared_task
from django.utils import timezone

from apps.inventory.forecasting import refresh_suggestions
from apps.organizations.models import Organization


@shared_task
def scan_low_stock():
    """Refresh deterministic reorder suggestions for every active organization."""
    total = 0
    for organization in Organization.objects.filter(is_active=True):
        total += len(refresh_suggestions(organization))
    return total


@shared_task
def remind_overdue():
    """Count overdue invoices; notification delivery is added in Phase 11."""
    from apps.invoices.models import SupplierInvoice

    return SupplierInvoice.objects.filter(
        due_date__lt=timezone.now().date(),
        status__in=[
            SupplierInvoice.STATUS_UNPAID,
            SupplierInvoice.STATUS_PARTIAL,
            SupplierInvoice.STATUS_OVERDUE,
        ],
    ).count()
