from rest_framework import serializers

from .models import Brand, Category, Product, ProductVariant


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = [
            "id", "name", "code", "description", "parent", "is_active", "created_at"
        ]
        read_only_fields = ["id", "created_at"]


class BrandSerializer(serializers.ModelSerializer):
    class Meta:
        model = Brand
        fields = ["id", "name", "code", "description", "is_active", "created_at"]
        read_only_fields = ["id", "created_at"]


class ProductVariantSerializer(serializers.ModelSerializer):
    sku = serializers.CharField(read_only=True)

    class Meta:
        model = ProductVariant
        fields = [
            "id", "name", "sku", "barcode", "unit_of_measure", "cost_price",
            "selling_price", "tax_rate", "min_stock_level", "max_stock_level",
            "reorder_level", "lead_time_days", "is_active",
        ]
        read_only_fields = ["id", "sku"]


class ProductSerializer(serializers.ModelSerializer):
    variants = ProductVariantSerializer(many=True)

    class Meta:
        model = Product
        fields = [
            "id", "name", "description", "category", "brand", "status",
            "unit_of_measure", "tax_code", "variants", "created_at",
        ]
        read_only_fields = ["id", "created_at"]

    def create(self, validated_data):
        from .services import create_product

        variants = validated_data.pop("variants")
        return create_product(
            self.context["request"].organization, variants=variants, **validated_data
        )

    def update(self, instance, validated_data):
        validated_data.pop("variants", None)
        return super().update(instance, validated_data)
