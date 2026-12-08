from drf_spectacular.utils import extend_schema
from rest_framework import generics, status
from rest_framework.exceptions import NotFound
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.procurement.selectors import purchase_orders_for_organization
from apps.warehouses.selectors import locations_for_organization, warehouses_for_organization
from common.permissions import HasOrgPermission

from .selectors import grns_for_organization
from .serializers import GRNCreateSerializer, GRNSerializer
from .services import create_grn


def _get_or_404(queryset, pk):
    obj = queryset.filter(pk=pk).first()
    if obj is None:
        raise NotFound("Resource does not exist in this organization.")
    return obj


class GRNListCreateView(generics.ListCreateAPIView):
    permission_classes = [HasOrgPermission]
    required_permission = "purchase_orders.receive"

    def get_serializer_class(self):
        if self.request.method == "POST":
            return GRNCreateSerializer
        return GRNSerializer

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):
            from .models import GoodsReceivedNote

            return GoodsReceivedNote.objects.none()
        return grns_for_organization(self.request.organization)

    def create(self, request, *args, **kwargs):
        serializer = GRNCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        org = request.organization
        order = _get_or_404(purchase_orders_for_organization(org), data["purchase_order"])
        warehouse = _get_or_404(warehouses_for_organization(org), data["warehouse"])
        location = _get_or_404(locations_for_organization(org, warehouse), data["location"])

        items = []
        for item in data["items"]:
            item = dict(item)
            if item.get("location"):
                item["location"] = _get_or_404(
                    locations_for_organization(org, warehouse), item["location"]
                )
            else:
                item["location"] = location
            items.append(item)

        result = create_grn(
            org,
            request.user,
            purchase_order=order,
            warehouse=warehouse,
            location=location,
            items=items,
            received_date=data.get("received_date"),
            notes=data.get("notes", ""),
            request=request,
            idempotency_key=data.get("idempotency_key") or None,
        )
        return Response(result, status=status.HTTP_201_CREATED)


@extend_schema(responses={200: None})
class GRNDetailView(generics.RetrieveAPIView):
    serializer_class = GRNSerializer
    permission_classes = [HasOrgPermission]
    required_permission = "purchase_orders.receive"

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):
            from .models import GoodsReceivedNote

            return GoodsReceivedNote.objects.none()
        return grns_for_organization(self.request.organization)
