from django.urls import path

from .views import (
    InvitationAcceptView,
    InvitationListCreateView,
    MembershipListView,
    MembershipUpdateView,
    OrganizationDetailView,
    OrganizationListCreateView,
    RoleListView,
)

urlpatterns = [
    path("organizations", OrganizationListCreateView.as_view(), name="organization-list"),
    path(
        "organizations/<uuid:pk>",
        OrganizationDetailView.as_view(),
        name="organization-detail",
    ),
    path("memberships", MembershipListView.as_view(), name="membership-list"),
    path(
        "memberships/<uuid:pk>",
        MembershipUpdateView.as_view(),
        name="membership-update",
    ),
    path("invitations", InvitationListCreateView.as_view(), name="invitation-list"),
    path(
        "invitations/<str:token>/accept",
        InvitationAcceptView.as_view(),
        name="invitation-accept",
    ),
    path("roles", RoleListView.as_view(), name="role-list"),
]
