from drf_spectacular.utils import extend_schema
from rest_framework import generics, status
from rest_framework.exceptions import NotFound
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.products.selectors import variants_for_organization
from apps.warehouses.selectors import locations_for_organization, warehouses_for_organization
from common.permissions import HasOrgPermission

from .forecasting import refresh_suggestions, stock_alerts
from .selectors import (
    adjustments_for_organization,
    balances_for_organization,
    movements_for_organization,
    transfers_for_organization,
)
from .serializers import (
    AdjustmentActionSerializer,
    InventoryBalanceSerializer,
    ReorderSuggestionSerializer,
    StockAdjustmentSerializer,
    StockMovementActionSerializer,
    StockMovementSerializer,
    StockTransferSerializer,
    TransferActionSerializer,
)
from . import services


def _resolve(organization, queryset, uid):
    obj = queryset.filter(pk=uid).first()
    if obj is None:
        raise NotFound("Referenced resource does not exist in this organization.")
    return obj


class ReadView(generics.ListAPIView):
    permission_classes = [HasOrgPermission]
    required_permission = "inventory.view"


class BalanceListView(ReadView):
    serializer_class = InventoryBalanceSerializer

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):
            from .models import InventoryBalance

            return InventoryBalance.objects.none()
        return balances_for_organization(self.request.organization)


class MovementListView(ReadView):
    serializer_class = StockMovementSerializer

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):
            from .models import StockMovement

            return StockMovement.objects.none()
        queryset = movements_for_organization(self.request.organization)
        variant = self.request.query_params.get("variant")
        movement_type = self.request.query_params.get("movement_type")
        date_from = self.request.query_params.get("date_from")
        date_to = self.request.query_params.get("date_to")
        if variant:
            queryset = queryset.filter(variant_id=variant)
        if movement_type:
            queryset = queryset.filter(movement_type=movement_type)
        if date_from:
            queryset = queryset.filter(created_at__date__gte=date_from)
        if date_to:
            queryset = queryset.filter(created_at__date__lte=date_to)
        return queryset


class AdjustmentListView(ReadView):
    serializer_class = StockAdjustmentSerializer

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):
            from .models import StockAdjustment

            return StockAdjustment.objects.none()
        return adjustments_for_organization(self.request.organization)


class TransferListView(ReadView):
    serializer_class = StockTransferSerializer

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):
            from .models import StockTransfer

            return StockTransfer.objects.none()
        return transfers_for_organization(self.request.organization)


class StockAlertView(APIView):
    permission_classes = [HasOrgPermission]
    required_permission = "inventory.view"

    @extend_schema(request=None, responses={200: None})
    def get(self, request):
        return Response(stock_alerts(request.organization))


class ReorderSuggestionListView(generics.ListAPIView):
    serializer_class = ReorderSuggestionSerializer
    permission_classes = [HasOrgPermission]
    required_permission = "inventory.view"

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):
            from .models import ReorderSuggestion

            return ReorderSuggestion.objects.none()
        from .models import ReorderSuggestion

        return (
            ReorderSuggestion.objects.filter(organization=self.request.organization)
            .select_related("variant", "warehouse")
            .order_by("suggested_order_quantity")
        )


@extend_schema(request=None, responses={200: None})
class RefreshReorderSuggestionsView(APIView):
    permission_classes = [HasOrgPermission]
    required_permission = "inventory.adjust"

    def post(self, request):
        suggestions = refresh_suggestions(request.organization)
        return Response({"count": len(suggestions)})


class BaseActionView(APIView):
    permission_classes = [HasOrgPermission]
    required_permission = "inventory.adjust"
    serializer_class = StockMovementActionSerializer

    def _objects(self, request, data):
        org = request.organization
        variant = _resolve(org, variants_for_organization(org), data["variant"])
        warehouse = _resolve(org, warehouses_for_organization(org), data["warehouse"])
        location = _resolve(
            org, locations_for_organization(org, warehouse), data["location"]
        )
        return variant, warehouse, location

    def _movement_action(self, request, service, http_status=status.HTTP_201_CREATED):
        serializer = StockMovementActionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        variant, warehouse, location = self._objects(request, data)
        result = service(
            request.organization,
            variant=variant,
            warehouse=warehouse,
            location=location,
            quantity=data["quantity"],
            performed_by=request.user,
            request=request,
        )
        if isinstance(result, dict):
            payload = result
        else:
            payload = {
                "balance_id": str(result.id),
                "on_hand": str(result.on_hand),
                "reserved": str(result.reserved),
                "damaged": str(result.damaged),
            }
        return Response(payload, status=http_status)


@extend_schema(request=StockMovementActionSerializer, responses={201: None})
class ReceiptView(BaseActionView):
    def post(self, request):
        serializer = StockMovementActionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        variant, warehouse, location = self._objects(request, data)
        result = services.receive_stock(
            request.organization,
            variant=variant,
            warehouse=warehouse,
            location=location,
            quantity=data["quantity"],
            unit_cost=data["unit_cost"],
            performed_by=request.user,
            reference_type=data["reference_type"],
            note=data["note"],
            request=request,
            idempotency_key=data.get("idempotency_key") or None,
        )
        return Response(result, status=status.HTTP_201_CREATED)


@extend_schema(request=StockMovementActionSerializer, responses={201: None})
class IssueView(BaseActionView):
    def post(self, request):
        serializer = StockMovementActionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        variant, warehouse, location = self._objects(request, data)
        result = services.issue_stock(
            request.organization,
            variant=variant,
            warehouse=warehouse,
            location=location,
            quantity=data["quantity"],
            performed_by=request.user,
            reference_type=data["reference_type"],
            note=data["note"],
            request=request,
            idempotency_key=data.get("idempotency_key") or None,
        )
        return Response(result, status=status.HTTP_201_CREATED)


@extend_schema(request=StockMovementActionSerializer, responses={200: None})
class ReserveView(BaseActionView):
    def post(self, request):
        return self._movement_action(request, services.reserve_stock, status.HTTP_200_OK)


@extend_schema(request=StockMovementActionSerializer, responses={200: None})
class ReleaseView(BaseActionView):
    def post(self, request):
        return self._movement_action(request, services.release_stock, status.HTTP_200_OK)


@extend_schema(request=StockMovementActionSerializer, responses={200: None})
class DamageView(BaseActionView):
    def post(self, request):
        return self._movement_action(request, services.mark_damaged, status.HTTP_200_OK)


@extend_schema(request=AdjustmentActionSerializer, responses={201: None})
class AdjustmentCreateView(BaseActionView):
    def post(self, request):
        serializer = AdjustmentActionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        variant, warehouse, location = self._objects(request, data)
        adjustment = services.adjust_stock(
            request.organization,
            variant=variant,
            warehouse=warehouse,
            location=location,
            quantity_delta=data["quantity_delta"],
            reason=data["reason"],
            performed_by=request.user,
            request=request,
        )
        return Response(
            {"adjustment_id": str(adjustment.id)}, status=status.HTTP_201_CREATED
        )


class TransferCreateView(APIView):
    permission_classes = [HasOrgPermission]
    required_permission = "inventory.transfer"
    serializer_class = TransferActionSerializer

    def post(self, request):
        serializer = TransferActionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        org = request.organization
        variant = _resolve(org, variants_for_organization(org), data["variant"])
        from_warehouse = _resolve(
            org, warehouses_for_organization(org), data["from_warehouse"]
        )
        to_warehouse = _resolve(
            org, warehouses_for_organization(org), data["to_warehouse"]
        )
        from_location = _resolve(
            org, locations_for_organization(org, from_warehouse), data["from_location"]
        )
        to_location = _resolve(
            org, locations_for_organization(org, to_warehouse), data["to_location"]
        )
        transfer = services.transfer_stock(
            org,
            variant=variant,
            from_warehouse=from_warehouse,
            from_location=from_location,
            to_warehouse=to_warehouse,
            to_location=to_location,
            quantity=data["quantity"],
            performed_by=request.user,
            request=request,
        )
        return Response(
            {"transfer_id": str(transfer.id)}, status=status.HTTP_201_CREATED
        )
