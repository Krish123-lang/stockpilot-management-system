from .models import Notification


def notifications_for_user(organization, user):
    return Notification.objects.filter(
        organization=organization, recipient=user
    ).order_by("-created_at")
