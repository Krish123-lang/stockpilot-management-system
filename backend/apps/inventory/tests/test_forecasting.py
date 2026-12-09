from decimal import Decimal

from django.test import TestCase
from rest_framework.test import APIClient

from apps.accounts.models import User
from apps.organizations.models import Membership, Organization, Role
from apps.products.models import Category, Product, ProductVariant
from apps.warehouses.models import StorageLocation, Warehouse

from ..forecasting import refresh_suggestions, stock_alerts
from ..models import ReorderSuggestion
from ..services import issue_stock, receive_stock


class ForecastingTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email="forecast@example.com", password="Str0ngPass!123"
        )
        role = Role.objects.get(codename="owner", organization=None)
        self.org = Organization.objects.create(name="Org", slug="org", owner=self.user)
        Membership.objects.create(user=self.user, organization=self.org, role=role)

        category = Category.objects.create(
            organization=self.org, name="Electronics", code="ELEC"
        )
        self.variant = ProductVariant.objects.create(
            organization=self.org,
            product=Product.objects.create(
                organization=self.org, name="Laptop", category=category
            ),
            name="16GB",
            sku="FC16",
            lead_time_days=7,
            safety_stock=Decimal("10"),
            reorder_level=Decimal("5"),
            minimum_order_quantity=Decimal("20"),
        )
        self.warehouse = Warehouse.objects.create(
            organization=self.org, name="Main", code="MAIN"
        )
        self.location = StorageLocation.objects.create(
            organization=self.org, warehouse=self.warehouse, name="Default", code="DEFAULT"
        )
        client = APIClient()
        login = client.post(
            "/api/v1/auth/login",
            {"email": self.user.email, "password": "Str0ngPass!123"},
            format="json",
        )
        client.credentials(HTTP_AUTHORIZATION=f"Bearer {login.data['access']}")
        self.client = client
        self.headers = {"X-Organization-Id": str(self.org.id)}

    def _receive(self, quantity):
        receive_stock(
            self.org,
            variant=self.variant,
            warehouse=self.warehouse,
            location=self.location,
            quantity=Decimal(quantity),
            performed_by=self.user,
        )

    def _issue(self, quantity):
        issue_stock(
            self.org,
            variant=self.variant,
            warehouse=self.warehouse,
            location=self.location,
            quantity=Decimal(quantity),
            performed_by=self.user,
        )

    def test_reorder_suggestion_uses_deterministic_formula(self):
        self._receive("35")
        self._issue("30")
        suggestions = refresh_suggestions(self.org)
        self.assertEqual(len(suggestions), 1)
        suggestion = suggestions[0]
        self.assertEqual(suggestion.average_daily_demand, Decimal("1.0000"))
        self.assertEqual(suggestion.reorder_point, Decimal("17.0000"))
        self.assertEqual(suggestion.available, Decimal("5.0000"))
        self.assertEqual(suggestion.suggested_order_quantity, Decimal("20.0000"))
        self.assertEqual(ReorderSuggestion.objects.count(), 1)

    def test_alerts_include_low_and_out_of_stock(self):
        self._receive("6")
        self._issue("1")
        alerts = stock_alerts(self.org)
        types = {alert["type"] for alert in alerts}
        self.assertIn("low_stock", types)

        self._issue("5")
        alerts = stock_alerts(self.org)
        types = {alert["type"] for alert in alerts}
        self.assertIn("out_of_stock", types)

    def test_alerts_api(self):
        self._receive("2")
        response = self.client.get("/api/v1/inventory/alerts", headers=self.headers)
        self.assertEqual(response.status_code, 200)
        self.assertTrue(any(alert["type"] == "low_stock" for alert in response.data))

    def test_refresh_api(self):
        self._receive("10")
        response = self.client.post(
            "/api/v1/inventory/reorder-suggestions/refresh", headers=self.headers
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["count"], 1)
