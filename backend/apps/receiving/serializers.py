from rest_framework import serializers

from .models import GRNItem, GoodsReceivedNote


class GRNItemSerializer(serializers.ModelSerializer):
    sku = serializers.CharField(source="po_item.variant.sku", read_only=True)

    class Meta:
        model = GRNItem
        fields = [
            "id", "po_item", "sku", "received_quantity", "rejected_quantity",
            "damaged_quantity", "batch_number", "expiry_date", "location",
        ]
        read_only_fields = ["id", "sku"]


class GRNSerializer(serializers.ModelSerializer):
    items = GRNItemSerializer(many=True, read_only=True)
    order_number = serializers.CharField(source="purchase_order.number", read_only=True)

    class Meta:
        model = GoodsReceivedNote
        fields = [
            "id", "number", "purchase_order", "order_number", "received_date",
            "warehouse", "location", "received_by", "notes", "items", "created_at",
        ]
        read_only_fields = ["id", "number", "order_number", "items", "created_at"]


class GRNItemCreateSerializer(serializers.Serializer):
    po_item = serializers.UUIDField()
    received_quantity = serializers.DecimalField(max_digits=18, decimal_places=4, default=0)
    rejected_quantity = serializers.DecimalField(max_digits=18, decimal_places=4, default=0)
    damaged_quantity = serializers.DecimalField(max_digits=18, decimal_places=4, default=0)
    batch_number = serializers.CharField(required=False, default="", allow_blank=True)
    expiry_date = serializers.DateField(required=False, allow_null=True)
    location = serializers.UUIDField(required=False, allow_null=True)


class GRNCreateSerializer(serializers.Serializer):
    purchase_order = serializers.UUIDField()
    warehouse = serializers.UUIDField()
    location = serializers.UUIDField()
    received_date = serializers.DateField(required=False, allow_null=True)
    notes = serializers.CharField(required=False, default="", allow_blank=True)
    idempotency_key = serializers.CharField(required=False, allow_blank=True)
    items = GRNItemCreateSerializer(many=True)
