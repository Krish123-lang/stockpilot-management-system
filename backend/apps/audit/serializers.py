from rest_framework import serializers

from .models import AuditLog


class AuditLogSerializer(serializers.ModelSerializer):
    actor_email = serializers.EmailField(source="actor.email", read_only=True, allow_null=True)

    class Meta:
        model = AuditLog
        fields = [
            "id", "action", "resource_type", "resource_id", "previous_values",
            "new_values", "actor_email", "ip_address", "correlation_id", "created_at",
        ]
        read_only_fields = fields
