import uuid

from django.core.exceptions import ValidationError
from django.http import JsonResponse

from .utilities import get_correlation_id


class CorrelationIdMiddleware:
    """Attach a correlation id to every request and echo it in the response."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        request.correlation_id = (
            request.headers.get("X-Correlation-Id") or str(uuid.uuid4())
        )
        response = self.get_response(request)
        response["X-Correlation-Id"] = request.correlation_id
        return response


class TenantContextMiddleware:
    """
    Resolve the active organization from authenticated membership.

    The client-supplied organization id is validated against active memberships;
    it is never trusted as a source of truth by itself.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        request.organization = None
        request.membership = None

        user = getattr(request, "user", None)
        if (
            user is not None
            and user.is_authenticated
            and request.path.startswith("/api/")
        ):
            from apps.organizations.models import Membership

            memberships = Membership.objects.select_related(
                "organization", "role"
            ).filter(
                user=user,
                is_active=True,
                organization__is_active=True,
            )

            requested_id = request.headers.get("X-Organization-Id")
            if requested_id:
                try:
                    memberships = memberships.filter(organization_id=requested_id)
                    membership = memberships.first()
                except (ValidationError, ValueError):
                    membership = None
                if membership is None:
                    return JsonResponse(
                        {
                            "error": {
                                "code": "invalid_organization",
                                "message": "No active membership for the requested organization.",
                                "details": {},
                                "correlation_id": get_correlation_id(request),
                            }
                        },
                        status=403,
                    )
            else:
                candidates = list(memberships[:2])
                membership = candidates[0] if len(candidates) == 1 else None

            if membership is not None:
                request.organization = membership.organization
                request.membership = membership

        return self.get_response(request)
