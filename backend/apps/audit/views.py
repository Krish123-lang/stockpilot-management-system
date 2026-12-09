from rest_framework import generics

from common.permissions import HasOrgPermission

from .selectors import audit_logs_for_organization
from .serializers import AuditLogSerializer


class AuditLogListView(generics.ListAPIView):
    serializer_class = AuditLogSerializer
    permission_classes = [HasOrgPermission]
    required_permission = "audit.view"

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):
            from .models import AuditLog

            return AuditLog.objects.none()
        params = self.request.query_params
        return audit_logs_for_organization(
            self.request.organization,
            action=params.get("action"),
            resource_type=params.get("resource_type"),
            date_from=params.get("date_from"),
            date_to=params.get("date_to"),
        )
