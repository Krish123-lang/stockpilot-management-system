from rest_framework import serializers

from apps.accounts.models import User

from .models import Invitation, Membership, Organization, Role


class OrganizationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Organization
        fields = ["id", "name", "slug", "is_active", "configuration", "created_at"]
        read_only_fields = ["id", "slug", "created_at"]


class RoleSerializer(serializers.ModelSerializer):
    permissions = serializers.SlugRelatedField(
        many=True, read_only=True, slug_field="codename"
    )

    class Meta:
        model = Role
        fields = ["id", "name", "codename", "is_system", "permissions"]


class MembershipSerializer(serializers.ModelSerializer):
    user_email = serializers.EmailField(source="user.email", read_only=True)
    role_name = serializers.CharField(source="role.name", read_only=True)

    class Meta:
        model = Membership
        fields = ["id", "user_email", "role_name", "is_active", "created_at"]
        read_only_fields = ["id", "user_email", "role_name", "created_at"]


class MembershipUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Membership
        fields = ["role", "is_active"]


class InvitationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Invitation
        fields = ["id", "email", "role", "expires_at", "accepted_at"]
        read_only_fields = ["id", "expires_at", "accepted_at"]

    def validate_email(self, value):
        return User.objects.normalize_email(value).lower()
