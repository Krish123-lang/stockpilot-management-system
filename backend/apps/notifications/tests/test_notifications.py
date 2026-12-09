from django.test import TestCase
from rest_framework.test import APIClient

from apps.accounts.models import User
from apps.organizations.models import Membership, Organization, Role

from ..models import Notification
from ..services import mark_read, notify, notifications_for, preferences_for


class NotificationTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email="notify@example.com", password="Str0ngPass!123"
        )
        role = Role.objects.get(codename="owner", organization=None)
        self.org = Organization.objects.create(name="Org", slug="org", owner=self.user)
        Membership.objects.create(user=self.user, organization=self.org, role=role)
        client = APIClient()
        login = client.post(
            "/api/v1/auth/login",
            {"email": self.user.email, "password": "Str0ngPass!123"},
            format="json",
        )
        client.credentials(HTTP_AUTHORIZATION=f"Bearer {login.data['access']}")
        self.client = client
        self.headers = {"X-Organization-Id": str(self.org.id)}

    def test_notification_is_deduplicated(self):
        first, created_a = notify(
            self.org, self.user, "low_stock", "Low stock", dedupe_key="same-key"
        )
        second, created_b = notify(
            self.org, self.user, "low_stock", "Low stock", dedupe_key="same-key"
        )
        self.assertTrue(created_a)
        self.assertFalse(created_b)
        self.assertEqual(first.id, second.id)
        self.assertEqual(Notification.objects.count(), 1)

    def test_mark_read(self):
        notification, _ = notify(
            self.org, self.user, "approval", "Approved", dedupe_key="read-key"
        )
        updated = mark_read(self.org, self.user, notification.id)
        self.assertTrue(updated.is_read)
        self.assertIsNotNone(updated.read_at)

    def test_preferences_default_enabled(self):
        preference = preferences_for(self.org, self.user)
        self.assertTrue(preference.low_stock)
        self.assertTrue(preference.approvals)

    def test_notification_api(self):
        notify(self.org, self.user, "low_stock", "Low stock", dedupe_key="api-key")
        response = self.client.get("/api/v1/notifications", headers=self.headers)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data["results"]), 1)

        notification = notifications_for(self.org, self.user).first()
        response = self.client.post(
            f"/api/v1/notifications/{notification.id}/read", headers=self.headers
        )
        self.assertEqual(response.status_code, 200)
