from django.test import Client, TestCase

from apps.accounts.models import User


class TenantContextTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email="member@example.com", password="strong-pass-123"
        )
        self.client = Client()
        self.client.force_login(self.user)

    def test_unknown_organization_header_is_rejected(self):
        response = self.client.get(
            "/api/v1/schema/",
            headers={"X-Organization-Id": "00000000-0000-0000-0000-000000000000"},
        )
        self.assertEqual(response.status_code, 403)
        self.assertEqual(
            response.json()["error"]["code"], "invalid_organization"
        )

    def test_correlation_id_is_echoed(self):
        response = self.client.get("/health/live", headers={"X-Correlation-Id": "abc-123"})
        self.assertEqual(response["X-Correlation-Id"], "abc-123")
