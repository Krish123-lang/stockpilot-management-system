from .models import AuditLog, IdempotencyKey


def get_client_ip(request):
    if request is None:
        return None
    forwarded = request.META.get("HTTP_X_FORWARDED_FOR")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.META.get("REMOTE_ADDR")


def record(
    organization,
    action,
    resource_type,
    resource_id=None,
    actor=None,
    previous_values=None,
    new_values=None,
    request=None,
    correlation_id="",
):
    return AuditLog.objects.create(
        organization=organization,
        actor=actor,
        action=action,
        resource_type=resource_type,
        resource_id=resource_id,
        previous_values=previous_values or {},
        new_values=new_values or {},
        ip_address=get_client_ip(request),
        correlation_id=correlation_id or getattr(request, "correlation_id", ""),
    )


def consume_key(organization, key, operation, response):
    """Return (existing_response, False) for a replay, or (response, True)."""
    obj, created = IdempotencyKey.objects.get_or_create(
        organization=organization,
        key=key,
        defaults={"operation": operation, "response": response},
    )
    return (obj.response if not created else response), created
