from datetime import timedelta

from django.db import transaction

from apps.audit.services import record as record_audit
from django.utils import timezone
from django.utils.text import slugify

from .models import Invitation, Membership, Organization, Role


def create_organization(user, name, request=None):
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
        record_audit(
            organization, "organization.create", "Organization",
            organization.id, actor=user, new_values={"name": name}, request=request,
        )
    return organization


def invite_member(organization, email, role, invited_by, request=None):
    if role.organization_id and role.organization_id != organization.id:
        raise ValueError("Role does not belong to this organization.")
    invitation = Invitation.objects.create(
        organization=organization,
        email=email,
        role=role,
        invited_by=invited_by,
        expires_at=timezone.now() + timedelta(days=7),
    )
    record_audit(
        organization, "membership.invite", "Invitation", invitation.id,
        actor=invited_by, new_values={"email": email, "role": role.codename},
        request=request,
    )
    return invitation


def accept_invitation(token, user, request=None):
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
        record_audit(
            invitation.organization, "membership.accept", "Membership",
            None, actor=user, new_values={"role": invitation.role.codename},
            request=request,
        )
    return invitation.organization
