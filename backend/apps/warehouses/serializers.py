from rest_framework import serializers

from .models import StorageLocation, Warehouse


class StorageLocationSerializer(serializers.ModelSerializer):
    class Meta:
        model = StorageLocation
        fields = ["id", "name", "code", "is_active", "created_at"]
        read_only_fields = ["id", "created_at"]


class WarehouseSerializer(serializers.ModelSerializer):
    locations = StorageLocationSerializer(many=True, read_only=True)

    class Meta:
        model = Warehouse
        fields = [
            "id", "name", "code", "address_line_1", "address_line_2", "city",
            "state", "postal_code", "country", "manager", "is_active",
            "locations", "created_at",
        ]
        read_only_fields = ["id", "locations", "created_at"]

    def create(self, validated_data):
        from .services import create_warehouse

        return create_warehouse(
            self.context["request"].organization, **validated_data
        )
