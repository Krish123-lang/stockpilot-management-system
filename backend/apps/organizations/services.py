from datetime import timedelta

from django.db import transaction
from django.utils import timezone
from django.utils.text import slugify

from .models import Invitation, Membership, Organization, Role


def create_organization(user, name):
    base_slug = slugify(name) or "organization"
    slug = base_slug
    counter = 1
    while Organization.objects.filter(slug=slug).exists():
        slug = f"{base_slug}-{counter}"
        counter += 1

    with transaction.atomic():
        organization = Organization.objects.create(
            name=name, slug=slug, owner=user
        )
        owner_role = Role.objects.get(codename="owner", organization__isnull=True)
        Membership.objects.create(
            user=user, organization=organization, role=owner_role
        )
    return organization


def invite_member(organization, email, role, invited_by):
    if role.organization_id and role.organization_id != organization.id:
        raise ValueError("Role does not belong to this organization.")
    return Invitation.objects.create(
        organization=organization,
        email=email,
        role=role,
        invited_by=invited_by,
        expires_at=timezone.now() + timedelta(days=7),
    )


def accept_invitation(token, user):
    with transaction.atomic():
        invitation = Invitation.objects.select_for_update().get(
            token=token,
            accepted_at__isnull=True,
            expires_at__gt=timezone.now(),
        )
        Membership.objects.update_or_create(
            user=user,
            organization=invitation.organization,
            defaults={"role": invitation.role, "is_active": True},
        )
        invitation.accepted_at = timezone.now()
        invitation.save(update_fields=["accepted_at"])
    return invitation.organization
