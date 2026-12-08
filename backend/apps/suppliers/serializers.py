from rest_framework import serializers

from .models import Supplier, SupplierProduct


class SupplierProductSerializer(serializers.ModelSerializer):
    variant_sku = serializers.CharField(source="variant.sku", read_only=True)

    class Meta:
        model = SupplierProduct
        fields = [
            "id", "variant", "variant_sku", "supplier_code", "unit_price",
            "is_preferred", "lead_time_days",
        ]
        read_only_fields = ["id", "variant_sku"]


class SupplierSerializer(serializers.ModelSerializer):
    products = SupplierProductSerializer(many=True, read_only=True)

    class Meta:
        model = Supplier
        fields = [
            "id", "name", "code", "email", "phone", "address_line_1",
            "address_line_2", "city", "state", "postal_code", "country",
            "tax_id", "payment_terms_days", "lead_time_days", "status", "notes",
            "products", "created_at",
        ]
        read_only_fields = ["id", "products", "created_at"]
