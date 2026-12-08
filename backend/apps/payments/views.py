from rest_framework import generics, status
from rest_framework.exceptions import NotFound
from rest_framework.response import Response

from apps.invoices.selectors import invoices_for_organization
from common.permissions import HasOrgPermission

from .selectors import payments_for_organization
from .serializers import PaymentCreateSerializer, PaymentSerializer
from .services import record_payment


class PaymentListCreateView(generics.ListCreateAPIView):
    permission_classes = [HasOrgPermission]

    def get_permissions(self):
        self.required_permission = (
            "payments.create" if self.request.method == "POST" else "invoices.view"
        )
        return super().get_permissions()

    def get_serializer_class(self):
        if self.request.method == "POST":
            return PaymentCreateSerializer
        return PaymentSerializer

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):
            from .models import Payment

            return Payment.objects.none()
        return payments_for_organization(self.request.organization)

    def create(self, request, *args, **kwargs):
        serializer = PaymentCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        org = request.organization
        invoice = invoices_for_organization(org).filter(pk=data["invoice"]).first()
        if invoice is None:
            raise NotFound("Invoice does not exist in this organization.")
        result = record_payment(
            org,
            request.user,
            invoice=invoice,
            amount=data["amount"],
            payment_date=data["payment_date"],
            method=data.get("method", ""),
            reference=data.get("reference", ""),
            notes=data.get("notes", ""),
            request=request,
            idempotency_key=data.get("idempotency_key") or None,
        )
        return Response(result, status=status.HTTP_201_CREATED)
