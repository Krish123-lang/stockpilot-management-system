from .models import Membership, Organization, Role


def organizations_for_user(user):
    return Organization.objects.filter(
        memberships__user=user,
        memberships__is_active=True,
        is_active=True,
    ).distinct()


def memberships_for_organization(organization):
    return Membership.objects.filter(
        organization=organization, is_active=True
    ).select_related("user", "role")


def roles_for_organization(organization):
    return Role.objects.filter(organization=organization).prefetch_related("permissions")


def invitations_for_organization(organization):
    from .models import Invitation

    return Invitation.objects.filter(organization=organization).select_related("role")
