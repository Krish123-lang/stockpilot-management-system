from drf_spectacular.utils import extend_schema
from rest_framework import generics, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response

from common.permissions import HasOrgPermission

from .models import Supplier
from .selectors import suppliers_for_organization
from .serializers import SupplierSerializer
from .services import archive_supplier, create_supplier


class ScopedPermissionMixin:
    view_codename = "suppliers.view"
    write_codename = "suppliers.update"

    def get_permissions(self):
        self.required_permission = (
            self.write_codename
            if self.request.method in {"POST", "PUT", "PATCH", "DELETE"}
            else self.view_codename
        )
        return super().get_permissions()


class SupplierListCreateView(ScopedPermissionMixin, generics.ListCreateAPIView):
    serializer_class = SupplierSerializer
    permission_classes = [HasOrgPermission]
    write_codename = "suppliers.create"
    search_fields = ["name", "code", "email"]
    ordering_fields = ["name", "created_at"]

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):
            return Supplier.objects.none()
        return suppliers_for_organization(self.request.organization)

    def perform_create(self, serializer):
        supplier = create_supplier(
            self.request.organization,
            user=self.request.user,
            request=self.request,
            **serializer.validated_data,
        )
        serializer.instance = supplier


class SupplierDetailView(ScopedPermissionMixin, generics.RetrieveUpdateAPIView):
    serializer_class = SupplierSerializer
    permission_classes = [HasOrgPermission]

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):
            return Supplier.objects.none()
        return suppliers_for_organization(self.request.organization)


@extend_schema(request=None, responses={200: None})
@api_view(["POST"])
@permission_classes([HasOrgPermission])
def archive_supplier_view(request, pk):
    if not request.membership.has_permission("suppliers.update"):
        return Response({"detail": "Permission denied."}, status=403)
    supplier = suppliers_for_organization(request.organization).filter(pk=pk).first()
    if supplier is None:
        return Response(status=status.HTTP_404_NOT_FOUND)
    archive_supplier(supplier, user=request.user, request=request)
    return Response({"status": "inactive"})
