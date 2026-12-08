from .models import Payment


def payments_for_organization(organization):
    return (
        Payment.objects.filter(organization=organization)
        .select_related("invoice", "recorded_by")
        .order_by("-created_at")
    )
