from rest_framework import serializers

from .models import Payment


class PaymentSerializer(serializers.ModelSerializer):
    invoice_number = serializers.CharField(source="invoice.number", read_only=True)

    class Meta:
        model = Payment
        fields = [
            "id", "number", "invoice", "invoice_number", "payment_date", "amount",
            "method", "reference", "notes", "created_at",
        ]
        read_only_fields = ["id", "number", "invoice_number", "created_at"]


class PaymentCreateSerializer(serializers.Serializer):
    invoice = serializers.UUIDField()
    amount = serializers.DecimalField(max_digits=18, decimal_places=2)
    payment_date = serializers.DateField()
    method = serializers.CharField(required=False, default="", allow_blank=True)
    reference = serializers.CharField(required=False, default="", allow_blank=True)
    notes = serializers.CharField(required=False, default="", allow_blank=True)
    idempotency_key = serializers.CharField(required=False, allow_blank=True)
