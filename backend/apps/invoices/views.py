from rest_framework import generics, status
from rest_framework.exceptions import NotFound
from rest_framework.response import Response

from apps.procurement.models import POItem
from apps.procurement.selectors import purchase_orders_for_organization
from apps.suppliers.selectors import suppliers_for_organization
from common.permissions import HasOrgPermission

from .selectors import invoices_for_organization
from .serializers import InvoiceCreateSerializer, InvoiceSerializer
from .services import create_invoice


def _get_or_404(queryset, pk):
    obj = queryset.filter(pk=pk).first()
    if obj is None:
        raise NotFound("Resource does not exist in this organization.")
    return obj


class ScopedPermissionMixin:
    def get_permissions(self):
        self.required_permission = (
            "invoices.create" if self.request.method == "POST" else "invoices.view"
        )
        return super().get_permissions()


class InvoiceListCreateView(ScopedPermissionMixin, generics.ListCreateAPIView):
    permission_classes = [HasOrgPermission]

    def get_serializer_class(self):
        if self.request.method == "POST":
            return InvoiceCreateSerializer
        return InvoiceSerializer

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):
            from .models import SupplierInvoice

            return SupplierInvoice.objects.none()
        return invoices_for_organization(self.request.organization)

    def create(self, request, *args, **kwargs):
        serializer = InvoiceCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        org = request.organization
        supplier = _get_or_404(suppliers_for_organization(org), data["supplier"])
        purchase_order = None
        if data.get("purchase_order"):
            purchase_order = _get_or_404(
                purchase_orders_for_organization(org), data["purchase_order"]
            )
        items = []
        for item in data["items"]:
            item = dict(item)
            if item.get("po_item"):
                item["po_item"] = _get_or_404(
                    POItem.objects.filter(organization=org), item["po_item"]
                )
            items.append(item)
        invoice = create_invoice(
            org,
            request.user,
            supplier=supplier,
            purchase_order=purchase_order,
            items=items,
            invoice_date=data["invoice_date"],
            due_date=data.get("due_date"),
            currency=data.get("currency", "USD"),
            shipping_cost=data.get("shipping_cost", 0),
            tax=data.get("tax", 0),
            discount=data.get("discount", 0),
            notes=data.get("notes", ""),
            request=request,
        )
        return Response(
            InvoiceSerializer(invoice).data, status=status.HTTP_201_CREATED
        )


class InvoiceDetailView(generics.RetrieveAPIView):
    serializer_class = InvoiceSerializer
    permission_classes = [HasOrgPermission]
    required_permission = "invoices.view"

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):
            from .models import SupplierInvoice

            return SupplierInvoice.objects.none()
        return invoices_for_organization(self.request.organization)
