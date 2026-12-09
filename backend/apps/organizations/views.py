from drf_spectacular.utils import extend_schema
from rest_framework import generics, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from common.permissions import HasOrgPermission, IsOrganizationMember

from .selectors import (
    invitations_for_organization,
    memberships_for_organization,
    organizations_for_user,
    roles_for_organization,
)
from .serializers import (
    InvitationSerializer,
    MembershipSerializer,
    MembershipUpdateSerializer,
    OrganizationSerializer,
    RoleSerializer,
)
from .services import accept_invitation, create_organization, invite_member


class OrganizationListCreateView(APIView):
    permission_classes = [IsAuthenticated]
    serializer_class = OrganizationSerializer

    @extend_schema(operation_id="organizations_list")
    def get(self, request):
        organizations = organizations_for_user(request.user)
        return Response(OrganizationSerializer(organizations, many=True).data)

    def post(self, request):
        serializer = OrganizationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        organization = create_organization(
            request.user, serializer.validated_data["name"], request=request
        )
        return Response(
            OrganizationSerializer(organization).data, status=status.HTTP_201_CREATED
        )


class OrganizationDetailView(APIView):
    permission_classes = [HasOrgPermission]
    serializer_class = OrganizationSerializer

    def get_permissions(self):
        self.required_permission = (
            "settings.manage" if self.request.method in {"PATCH", "PUT"} else None
        )
        return super().get_permissions()

    def _get_object(self, request, pk):
        if str(request.organization.id) != str(pk):
            return None
        return request.organization

    @extend_schema(operation_id="organizations_detail")
    def get(self, request, pk):
        organization = self._get_object(request, pk)
        if organization is None:
            return Response(status=status.HTTP_404_NOT_FOUND)
        return Response(OrganizationSerializer(organization).data)

    @extend_schema(request=OrganizationSerializer, responses={200: OrganizationSerializer})
    def patch(self, request, pk):
        organization = self._get_object(request, pk)
        if organization is None:
            return Response(status=status.HTTP_404_NOT_FOUND)
        serializer = OrganizationSerializer(
            organization, data=request.data, partial=True
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)


class MembershipListView(APIView):
    permission_classes = [IsOrganizationMember]
    serializer_class = MembershipSerializer

    def get(self, request):
        memberships = memberships_for_organization(request.organization)
        return Response(MembershipSerializer(memberships, many=True).data)


class MembershipUpdateView(generics.UpdateAPIView):
    serializer_class = MembershipUpdateSerializer
    permission_classes = [HasOrgPermission]
    required_permission = "members.manage"

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):
            from .models import Membership

            return Membership.objects.none()
        return memberships_for_organization(self.request.organization)


class InvitationListCreateView(APIView):
    permission_classes = [HasOrgPermission]
    required_permission = "members.manage"
    serializer_class = InvitationSerializer

    def get(self, request):
        invitations = invitations_for_organization(request.organization)
        return Response(InvitationSerializer(invitations, many=True).data)

    def post(self, request):
        serializer = InvitationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        invitation = invite_member(
            organization=request.organization,
            email=serializer.validated_data["email"],
            role=serializer.validated_data["role"],
            invited_by=request.user,
            request=request,
        )
        return Response(
            InvitationSerializer(invitation).data, status=status.HTTP_201_CREATED
        )


@extend_schema(request=None, responses={200: None})
class InvitationAcceptView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, token):
        organization = accept_invitation(token, request.user, request=request)
        return Response({"organization_id": str(organization.id)})


class RoleListView(APIView):
    permission_classes = [IsOrganizationMember]
    serializer_class = RoleSerializer

    def get(self, request):
        roles = roles_for_organization(request.organization)
        return Response(RoleSerializer(roles, many=True).data)
