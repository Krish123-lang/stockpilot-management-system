from django.core.exceptions import ValidationError
from rest_framework.exceptions import AuthenticationFailed
from rest_framework_simplejwt.authentication import JWTAuthentication


class TenantJWTAuthentication(JWTAuthentication):
    """JWT auth that binds the token to a validated active membership.

    DRF authenticates after Django middleware runs, so tenant context for JWT
    requests must be established here, not only in TenantContextMiddleware.
    """

    def authenticate(self, request):
        result = super().authenticate(request)
        if result is None:
            return None

        user, token = result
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
                membership = memberships.filter(organization_id=requested_id).first()
            except (ValidationError, ValueError):
                membership = None
            if membership is None:
                raise AuthenticationFailed(
                    "No active membership for the requested organization."
                )
        else:
            candidates = list(memberships[:2])
            membership = candidates[0] if len(candidates) == 1 else None

        request.organization = membership.organization if membership else None
        request.membership = membership
        underlying = getattr(request, "_request", None)
        if underlying is not None:
            underlying.organization = request.organization
            underlying.membership = membership

        return user, token
