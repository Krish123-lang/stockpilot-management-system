from drf_spectacular.utils import extend_schema
from rest_framework import generics, status
from rest_framework.exceptions import NotFound
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.products.selectors import variants_for_organization
from apps.suppliers.selectors import suppliers_for_organization
from apps.warehouses.selectors import warehouses_for_organization
from common.permissions import HasOrgPermission

from .selectors import purchase_orders_for_organization, requisitions_for_organization
from .serializers import (
    PurchaseOrderCreateSerializer,
    PurchaseOrderSerializer,
    RequisitionCreateSerializer,
    RequisitionSerializer,
)
from . import services


def _get_or_404(queryset, pk):
    obj = queryset.filter(pk=pk).first()
    if obj is None:
        raise NotFound("Resource does not exist in this organization.")
    return obj


class ScopedPermissionMixin:
    def get_permissions(self):
        write = self.request.method in {"POST", "PUT", "PATCH", "DELETE"}
        self.required_permission = (
            self.write_codename if write else self.view_codename
        )
        return super().get_permissions()


class RequisitionListCreateView(ScopedPermissionMixin, generics.ListCreateAPIView):
    permission_classes = [HasOrgPermission]
    view_codename = "requisitions.view"
    write_codename = "requisitions.create"

    def get_serializer_class(self):
        if self.request.method == "POST":
            return RequisitionCreateSerializer
        return RequisitionSerializer

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):
            from .models import Requisition

            return Requisition.objects.none()
        return requisitions_for_organization(self.request.organization)

    def create(self, request, *args, **kwargs):
        serializer = RequisitionCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        org = request.organization
        warehouse = _get_or_404(warehouses_for_organization(org), data["warehouse"])
        requisition = services.create_requisition(
            org,
            request.user,
            warehouse=warehouse,
            items=data["items"],
            required_date=data.get("required_date"),
            justification=data.get("justification", ""),
        )
        return Response(
            RequisitionSerializer(requisition).data, status=status.HTTP_201_CREATED
        )


class RequisitionDetailView(generics.RetrieveAPIView):
    serializer_class = RequisitionSerializer
    permission_classes = [HasOrgPermission]
    required_permission = "requisitions.view"

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):
            from .models import Requisition

            return Requisition.objects.none()
        return requisitions_for_organization(self.request.organization)


class RequisitionActionView(APIView):
    permission_classes = [HasOrgPermission]

    def get_permissions(self):
        self.required_permission = (
            "requisitions.approve"
            if self.kwargs.get("action") in {"approve", "reject"}
            else "requisitions.create"
        )
        return super().get_permissions()

    @extend_schema(request=None, responses={200: None}, operation_id="requisition_action")
    def post(self, request, pk, action):
        requisition = _get_or_404(
            requisitions_for_organization(request.organization), pk
        )
        if action == "submit":
            result = services.submit_requisition(requisition, request.user, request)
        elif action in {"approve", "reject"}:
            decision = "approved" if action == "approve" else "rejected"
            result = services.decide_requisition(
                requisition, decision, request.user,
                request.data.get("note", ""), request,
            )
        elif action == "cancel":
            result = services.cancel_requisition(requisition, request.user, request)
        else:
            return Response({"detail": "Unknown action."}, status=400)
        return Response({"status": result.status})


class PurchaseOrderListCreateView(ScopedPermissionMixin, generics.ListCreateAPIView):
    permission_classes = [HasOrgPermission]
    view_codename = "purchase_orders.view"
    write_codename = "purchase_orders.create"

    def get_serializer_class(self):
        if self.request.method == "POST":
            return PurchaseOrderCreateSerializer
        return PurchaseOrderSerializer

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):
            from .models import PurchaseOrder

            return PurchaseOrder.objects.none()
        return purchase_orders_for_organization(self.request.organization)

    def create(self, request, *args, **kwargs):
        serializer = PurchaseOrderCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        org = request.organization
        supplier = _get_or_404(suppliers_for_organization(org), data["supplier"])
        warehouse = _get_or_404(warehouses_for_organization(org), data["warehouse"])
        requisition = None
        if data.get("requisition"):
            requisition = _get_or_404(
                requisitions_for_organization(org), data["requisition"]
            )
        items = []
        for item in data["items"]:
            item = dict(item)
            item["variant"] = _get_or_404(
                variants_for_organization(org), item["variant"]
            )
            items.append(item)
        order = services.create_purchase_order(
            org,
            request.user,
            supplier=supplier,
            warehouse=warehouse,
            requisition=requisition,
            items=items,
            order_date=data["order_date"],
            expected_date=data.get("expected_date"),
            currency=data.get("currency", "USD"),
            payment_terms=data.get("payment_terms", ""),
            shipping_cost=data.get("shipping_cost", 0),
            tax=data.get("tax", 0),
            discount=data.get("discount", 0),
            notes=data.get("notes", ""),
        )
        return Response(
            PurchaseOrderSerializer(order).data, status=status.HTTP_201_CREATED
        )


class PurchaseOrderDetailView(generics.RetrieveAPIView):
    serializer_class = PurchaseOrderSerializer
    permission_classes = [HasOrgPermission]
    required_permission = "purchase_orders.view"

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):
            from .models import PurchaseOrder

            return PurchaseOrder.objects.none()
        return purchase_orders_for_organization(self.request.organization)


class PurchaseOrderActionView(APIView):
    permission_classes = [HasOrgPermission]

    def get_permissions(self):
        self.required_permission = (
            "purchase_orders.approve"
            if self.kwargs.get("action") == "approve"
            else "purchase_orders.create"
        )
        return super().get_permissions()

    @extend_schema(request=None, responses={200: None}, operation_id="purchase_order_action")
    def post(self, request, pk, action):
        order = _get_or_404(
            purchase_orders_for_organization(request.organization), pk
        )
        result = services.transition_purchase_order(
            order, action, request.user, request
        )
        return Response({"status": result.status})
