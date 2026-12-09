from .models import AuditLog


def audit_logs_for_organization(organization, action=None, resource_type=None,
                                 date_from=None, date_to=None):
    queryset = AuditLog.objects.filter(organization=organization).select_related(
        "actor"
    ).order_by("-created_at")
    if action:
        queryset = queryset.filter(action=action)
    if resource_type:
        queryset = queryset.filter(resource_type=resource_type)
    if date_from:
        queryset = queryset.filter(created_at__date__gte=date_from)
    if date_to:
        queryset = queryset.filter(created_at__date__lte=date_to)
    return queryset
