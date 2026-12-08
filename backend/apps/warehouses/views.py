from rest_framework import generics

from common.permissions import HasOrgPermission

from .models import StorageLocation, Warehouse
from .selectors import locations_for_organization, warehouses_for_organization
from .serializers import StorageLocationSerializer, WarehouseSerializer
from .services import create_location


class ScopedPermissionMixin:
    view_codename = "warehouses.view"
    write_codename = "warehouses.update"

    def get_permissions(self):
        self.required_permission = (
            self.write_codename
            if self.request.method in {"POST", "PUT", "PATCH", "DELETE"}
            else self.view_codename
        )
        return super().get_permissions()


class WarehouseListCreateView(ScopedPermissionMixin, generics.ListCreateAPIView):
    serializer_class = WarehouseSerializer
    permission_classes = [HasOrgPermission]
    search_fields = ["name", "code", "city"]
    ordering_fields = ["name", "created_at"]

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):
            return Warehouse.objects.none()
        return warehouses_for_organization(self.request.organization)


class WarehouseDetailView(ScopedPermissionMixin, generics.RetrieveUpdateAPIView):
    serializer_class = WarehouseSerializer
    permission_classes = [HasOrgPermission]

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):
            return Warehouse.objects.none()
        return warehouses_for_organization(self.request.organization)


class LocationListCreateView(ScopedPermissionMixin, generics.ListCreateAPIView):
    serializer_class = StorageLocationSerializer
    permission_classes = [HasOrgPermission]

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):
            return StorageLocation.objects.none()
        return locations_for_organization(self.request.organization)

    def perform_create(self, serializer):
        warehouse = warehouses_for_organization(self.request.organization).filter(
            pk=self.kwargs["warehouse_pk"]
        ).first()
        if warehouse is None:
            from rest_framework.exceptions import NotFound

            raise NotFound("Warehouse not found.")
        create_location(
            self.request.organization,
            warehouse,
            name=serializer.validated_data["name"],
            code=serializer.validated_data["code"],
        )
        serializer.instance = (
            locations_for_organization(self.request.organization, warehouse)
            .filter(code=serializer.validated_data["code"])
            .first()
        )

