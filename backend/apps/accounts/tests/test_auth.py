from django.test import TestCase
from rest_framework.test import APIClient


class AuthenticationFlowTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.credentials = {
            "email": "user@example.com",
            "password": "Str0ngPass!123",
        }

    def test_register_login_refresh_and_profile(self):
        response = self.client.post(
            "/api/v1/auth/register", self.credentials, format="json"
        )
        self.assertEqual(response.status_code, 201, response.data)

        response = self.client.post(
            "/api/v1/auth/login", self.credentials, format="json"
        )
        self.assertEqual(response.status_code, 200, response.data)
        self.assertIn("access", response.data)
        self.assertIn("stockpilot_refresh", self.client.cookies)

        access = response.data["access"]
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {access}")
        self.assertEqual(self.client.get("/api/v1/auth/profile").status_code, 200)

        self.client.credentials()
        response = self.client.post("/api/v1/auth/refresh")
        self.assertEqual(response.status_code, 401)

        csrf_token = self.client.cookies["csrftoken"].value
        response = self.client.post(
            "/api/v1/auth/refresh", headers={"X-CSRFToken": csrf_token}
        )
        self.assertEqual(response.status_code, 200, response.data)
        self.assertIn("access", response.data)

    def test_failed_logins_are_rate_limited(self):
        self.client.post("/api/v1/auth/register", self.credentials, format="json")
        for _ in range(5):
            response = self.client.post(
                "/api/v1/auth/login",
                {"email": self.credentials["email"], "password": "wrong-password"},
                format="json",
            )
            self.assertEqual(response.status_code, 400)
        locked = self.client.post(
            "/api/v1/auth/login", self.credentials, format="json"
        )
        self.assertIn(locked.status_code, (400, 403))
        self.assertNotIn("access", locked.data)

    def test_profile_requires_authentication(self):
        response = self.client.get("/api/v1/auth/profile")
        self.assertEqual(response.status_code, 401)

    def test_password_change_requires_old_password(self):
        self.client.post("/api/v1/auth/register", self.credentials, format="json")
        login = self.client.post(
            "/api/v1/auth/login", self.credentials, format="json"
        )
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {login.data['access']}")
        response = self.client.post(
            "/api/v1/auth/password/change",
            {"old_password": "wrong", "new_password": "An0therPass!456"},
            format="json",
        )
        self.assertEqual(response.status_code, 400)
