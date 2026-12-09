from django.urls import path

from .views import (
    MarkNotificationReadView,
    NotificationListView,
    NotificationPreferenceView,
)

urlpatterns = [
    path("notifications", NotificationListView.as_view(), name="notification-list"),
    path(
        "notifications/<uuid:pk>/read",
        MarkNotificationReadView.as_view(),
        name="notification-read",
    ),
    path(
        "notification-preferences",
        NotificationPreferenceView.as_view(),
        name="notification-preferences",
    ),
]
