import uuid


def get_correlation_id(request):
    """Return the correlation id attached to the request, or a fresh one."""
    return getattr(request, "correlation_id", None) or str(uuid.uuid4())
