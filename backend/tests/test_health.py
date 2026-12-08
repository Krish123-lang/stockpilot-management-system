from django.test import Client, TestCase


class HealthEndpointTests(TestCase):
    def setUp(self):
        self.client = Client()

    def test_live_returns_ok(self):
        response = self.client.get("/health/live")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"status": "ok"})

    def test_ready_returns_ready(self):
        response = self.client.get("/health/ready")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"status": "ready"})
