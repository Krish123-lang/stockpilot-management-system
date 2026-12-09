from rest_framework import serializers

from .models import (
    InventoryBalance,
    ReorderSuggestion,
    StockAdjustment,
    StockMovement,
    StockTransfer,
)


class InventoryBalanceSerializer(serializers.ModelSerializer):
    available = serializers.DecimalField(max_digits=18, decimal_places=4, read_only=True)
    variant_sku = serializers.CharField(source="variant.sku", read_only=True)

    class Meta:
        model = InventoryBalance
        fields = [
            "id", "variant", "variant_sku", "warehouse", "location",
            "on_hand", "reserved", "damaged", "available", "average_cost",
        ]


class StockMovementSerializer(serializers.ModelSerializer):
    class Meta:
        model = StockMovement
        fields = [
            "id", "variant", "warehouse", "location", "movement_type", "quantity",
            "unit_cost", "reference_type", "reference_id", "performed_by", "note",
            "created_at",
        ]
        read_only_fields = fields


class StockAdjustmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = StockAdjustment
        fields = [
            "id", "variant", "warehouse", "location", "quantity_delta", "reason",
            "status", "requested_by", "approved_by", "created_at",
        ]
        read_only_fields = fields


class StockTransferSerializer(serializers.ModelSerializer):
    class Meta:
        model = StockTransfer
        fields = [
            "id", "variant", "from_warehouse", "from_location", "to_warehouse",
            "to_location", "quantity", "status", "created_at",
        ]
        read_only_fields = fields


class ReorderSuggestionSerializer(serializers.ModelSerializer):
    sku = serializers.CharField(source="variant.sku", read_only=True)
    warehouse_name = serializers.CharField(source="warehouse.name", read_only=True)

    class Meta:
        model = ReorderSuggestion
        fields = [
            "id", "sku", "warehouse_name", "available", "average_daily_demand",
            "daily_demand_window_days", "lead_time_days", "safety_stock",
            "reorder_point", "incoming_quantity", "suggested_order_quantity",
            "updated_at",
        ]
        read_only_fields = fields


class StockMovementActionSerializer(serializers.Serializer):
    variant = serializers.UUIDField()
    warehouse = serializers.UUIDField()
    location = serializers.UUIDField()
    quantity = serializers.DecimalField(max_digits=18, decimal_places=4)
    unit_cost = serializers.DecimalField(
        max_digits=18, decimal_places=2, required=False, default=0
    )
    reference_type = serializers.CharField(required=False, default="")
    note = serializers.CharField(required=False, default="", allow_blank=True)
    idempotency_key = serializers.CharField(required=False, allow_blank=True)


class AdjustmentActionSerializer(serializers.Serializer):
    variant = serializers.UUIDField()
    warehouse = serializers.UUIDField()
    location = serializers.UUIDField()
    quantity_delta = serializers.DecimalField(max_digits=18, decimal_places=4)
    reason = serializers.CharField()


class TransferActionSerializer(serializers.Serializer):
    variant = serializers.UUIDField()
    from_warehouse = serializers.UUIDField()
    from_location = serializers.UUIDField()
    to_warehouse = serializers.UUIDField()
    to_location = serializers.UUIDField()
    quantity = serializers.DecimalField(max_digits=18, decimal_places=4)
