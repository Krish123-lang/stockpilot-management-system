from django.utils.crypto import constant_time_compare
from rest_framework.permissions import BasePermission


class IsOrganizationMember(BasePermission):
    message = "An active organization membership is required."

    def has_permission(self, request, view):
        return bool(
            getattr(request, "organization", None)
            and getattr(request, "membership", None)
            and request.membership.is_active
        )


class HasOrgPermission(IsOrganizationMember):
    """Check a codename from the active membership's role.

    A view can override with ``required_permission = "products.create"``.
    """

    required_codename = None

    def has_permission(self, request, view):
        if not super().has_permission(request, view):
            return False
        codename = getattr(view, "required_permission", self.required_codename)
        if not codename:
            return True
        return request.membership.has_permission(codename)


class CSRFCookieRequired(BasePermission):
    """Double-submit CSRF check for cookie-dependent auth endpoints.

    Access tokens are held in memory, so only refresh/logout (which depend on
    the HttpOnly refresh cookie) require this explicit check.
    """

    message = "CSRF token missing or invalid."

    def has_permission(self, request, view):
        cookie = request.COOKIES.get("csrftoken")
        header = request.headers.get("X-CSRFToken")
        return bool(cookie and header and constant_time_compare(cookie, header))
