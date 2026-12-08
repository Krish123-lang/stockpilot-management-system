from rest_framework import serializers

from .models import POItem, PurchaseOrder, Requisition, RequisitionItem


class RequisitionItemSerializer(serializers.ModelSerializer):
    sku = serializers.CharField(source="variant.sku", read_only=True)

    class Meta:
        model = RequisitionItem
        fields = ["id", "variant", "sku", "quantity", "note"]
        read_only_fields = ["id", "sku"]


class RequisitionSerializer(serializers.ModelSerializer):
    items = RequisitionItemSerializer(many=True, read_only=True)
    requested_by_email = serializers.EmailField(source="requested_by.email", read_only=True)

    class Meta:
        model = Requisition
        fields = [
            "id", "number", "warehouse", "requested_by_email", "required_date",
            "justification", "status", "items", "created_at",
        ]
        read_only_fields = ["id", "number", "requested_by_email", "status", "created_at"]


class RequisitionCreateSerializer(serializers.Serializer):
    warehouse = serializers.UUIDField()
    required_date = serializers.DateField(required=False, allow_null=True)
    justification = serializers.CharField(required=False, default="", allow_blank=True)
    items = RequisitionItemSerializer(many=True)


class POItemSerializer(serializers.ModelSerializer):
    sku = serializers.CharField(source="variant.sku", read_only=True)

    class Meta:
        model = POItem
        fields = [
            "id", "variant", "sku", "ordered_quantity", "received_quantity",
            "rejected_quantity", "unit_cost", "tax", "discount", "line_total",
        ]
        read_only_fields = fields


class PurchaseOrderSerializer(serializers.ModelSerializer):
    items = POItemSerializer(many=True, read_only=True)
    supplier_name = serializers.CharField(source="supplier.name", read_only=True)

    class Meta:
        model = PurchaseOrder
        fields = [
            "id", "number", "supplier", "supplier_name", "warehouse", "requisition",
            "order_date", "expected_date", "currency", "payment_terms", "shipping_cost",
            "tax", "discount", "subtotal", "grand_total", "notes", "status",
            "created_by", "approved_by", "items", "created_at",
        ]
        read_only_fields = [
            "id", "number", "supplier_name", "subtotal", "grand_total", "status",
            "approved_by", "items", "created_at",
        ]


class POItemCreateSerializer(serializers.Serializer):
    variant = serializers.UUIDField()
    ordered_quantity = serializers.DecimalField(max_digits=18, decimal_places=4)
    unit_cost = serializers.DecimalField(max_digits=18, decimal_places=2, default=0)
    tax = serializers.DecimalField(max_digits=18, decimal_places=2, default=0)
    discount = serializers.DecimalField(max_digits=18, decimal_places=2, default=0)


class PurchaseOrderCreateSerializer(serializers.Serializer):
    supplier = serializers.UUIDField()
    warehouse = serializers.UUIDField()
    requisition = serializers.UUIDField(required=False, allow_null=True)
    order_date = serializers.DateField()
    expected_date = serializers.DateField(required=False, allow_null=True)
    currency = serializers.CharField(max_length=10, default="USD")
    payment_terms = serializers.CharField(required=False, default="", allow_blank=True)
    shipping_cost = serializers.DecimalField(max_digits=18, decimal_places=2, default=0)
    tax = serializers.DecimalField(max_digits=18, decimal_places=2, default=0)
    discount = serializers.DecimalField(max_digits=18, decimal_places=2, default=0)
    notes = serializers.CharField(required=False, default="", allow_blank=True)
    items = POItemCreateSerializer(many=True)
