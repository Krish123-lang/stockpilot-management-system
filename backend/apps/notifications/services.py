from django.utils import timezone

from .models import Notification, NotificationPreference


def preferences_for(organization, user):
    preference, _ = NotificationPreference.objects.get_or_create(
        organization=organization, user=user
    )
    return preference


def enabled(organization, user, channel):
    return getattr(preferences_for(organization, user), channel, False)


def notify(organization, recipient, event_type, title, message="",
           resource_type="", resource_id=None, dedupe_key=None):
    """Create a notification once per dedupe key (no duplicate alerts)."""
    key = dedupe_key or f"{event_type}-{resource_type}-{resource_id or ''}"
    notification, created = Notification.objects.get_or_create(
        organization=organization,
        dedupe_key=key,
        defaults={
            "recipient": recipient,
            "event_type": event_type,
            "title": title,
            "message": message,
            "resource_type": resource_type,
            "resource_id": resource_id,
        },
    )
    return notification, created


def notifications_for(organization, user):
    return Notification.objects.filter(
        organization=organization, recipient=user
    ).order_by("-created_at")


def mark_read(organization, user, notification_id):
    notification = Notification.objects.filter(
        organization=organization, recipient=user, pk=notification_id
    ).first()
    if notification is None:
        return None
    notification.is_read = True
    notification.read_at = timezone.now()
    notification.save(update_fields=["is_read", "read_at", "updated_at"])
    return notification
