from rest_framework import serializers

from .models import InvoiceItem, SupplierInvoice, ThreeWayMatchFlag


class InvoiceItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = InvoiceItem
        fields = [
            "id", "po_item", "description", "quantity", "unit_price", "tax",
            "discount", "line_total",
        ]
        read_only_fields = ["id", "line_total"]


class MatchFlagSerializer(serializers.ModelSerializer):
    class Meta:
        model = ThreeWayMatchFlag
        fields = ["id", "invoice_item", "flag_type", "message", "severity", "reviewed"]
        read_only_fields = fields


class InvoiceSerializer(serializers.ModelSerializer):
    items = InvoiceItemSerializer(many=True, read_only=True)
    flags = MatchFlagSerializer(many=True, read_only=True)
    paid_amount = serializers.DecimalField(max_digits=18, decimal_places=2, read_only=True)
    outstanding = serializers.DecimalField(max_digits=18, decimal_places=2, read_only=True)
    supplier_name = serializers.CharField(source="supplier.name", read_only=True)

    class Meta:
        model = SupplierInvoice
        fields = [
            "id", "number", "supplier", "supplier_name", "purchase_order",
            "invoice_date", "due_date", "currency", "shipping_cost", "tax",
            "discount", "subtotal", "grand_total", "paid_amount", "outstanding",
            "status", "notes", "items", "flags", "created_at",
        ]
        read_only_fields = [
            "id", "number", "supplier_name", "subtotal", "grand_total",
            "paid_amount", "outstanding", "status", "items", "flags", "created_at",
        ]


class InvoiceItemCreateSerializer(serializers.Serializer):
    po_item = serializers.UUIDField(required=False, allow_null=True)
    description = serializers.CharField(required=False, default="Invoice item", allow_blank=True)
    quantity = serializers.DecimalField(max_digits=18, decimal_places=4, default=0)
    unit_price = serializers.DecimalField(max_digits=18, decimal_places=2, default=0)
    tax = serializers.DecimalField(max_digits=18, decimal_places=2, default=0)
    discount = serializers.DecimalField(max_digits=18, decimal_places=2, default=0)


class InvoiceCreateSerializer(serializers.Serializer):
    supplier = serializers.UUIDField()
    purchase_order = serializers.UUIDField(required=False, allow_null=True)
    invoice_date = serializers.DateField()
    due_date = serializers.DateField(required=False, allow_null=True)
    currency = serializers.CharField(max_length=10, default="USD")
    shipping_cost = serializers.DecimalField(max_digits=18, decimal_places=2, default=0)
    tax = serializers.DecimalField(max_digits=18, decimal_places=2, default=0)
    discount = serializers.DecimalField(max_digits=18, decimal_places=2, default=0)
    notes = serializers.CharField(required=False, default="", allow_blank=True)
    items = InvoiceItemCreateSerializer(many=True)
