from decimal import Decimal

from django.test import TestCase
from rest_framework.test import APIClient

from apps.accounts.models import User
from apps.organizations.models import Membership, Organization, Role
from apps.products.models import Category, Product, ProductVariant
from apps.suppliers.models import Supplier
from apps.warehouses.models import StorageLocation, Warehouse

from ..models import ApprovalDecision, PurchaseOrder, Requisition


class ProcurementTests(TestCase):
    def setUp(self):
        self.owner = User.objects.create_user(
            email="owner@example.com", password="Str0ngPass!123"
        )
        self.manager = User.objects.create_user(
            email="manager@example.com", password="Str0ngPass!123"
        )
        self.other = User.objects.create_user(
            email="other5@example.com", password="Str0ngPass!123"
        )
        owner_role = Role.objects.get(codename="owner", organization=None)
        manager_role = Role.objects.get(codename="procurement_manager", organization=None)
        self.org = Organization.objects.create(name="Org", slug="org", owner=self.owner)
        self.other_org = Organization.objects.create(
            name="Other", slug="other", owner=self.other
        )
        Membership.objects.create(user=self.owner, organization=self.org, role=owner_role)
        Membership.objects.create(user=self.manager, organization=self.org, role=manager_role)
        Membership.objects.create(user=self.other, organization=self.other_org, role=owner_role)

        category = Category.objects.create(
            organization=self.org, name="Electronics", code="ELEC"
        )
        self.variant = ProductVariant.objects.create(
            organization=self.org,
            product=Product.objects.create(
                organization=self.org, name="Laptop", category=category
            ),
            name="16GB",
            sku="PO16",
        )
        self.warehouse = Warehouse.objects.create(
            organization=self.org, name="Main", code="MAIN"
        )
        self.location = StorageLocation.objects.create(
            organization=self.org, warehouse=self.warehouse, name="Default", code="DEFAULT"
        )
        self.supplier = Supplier.objects.create(
            organization=self.org, name="Acme", code="ACME"
        )
        self.client_a = self._client_for(self.owner)
        self.client_b = self._client_for(self.manager)
        self.headers = {"X-Organization-Id": str(self.org.id)}

    def _client_for(self, user):
        client = APIClient()
        login = client.post(
            "/api/v1/auth/login",
            {"email": user.email, "password": "Str0ngPass!123"},
            format="json",
        )
        client.credentials(HTTP_AUTHORIZATION=f"Bearer {login.data['access']}")
        return client

    def _requisition(self, client=None):
        response = (client or self.client_a).post(
            "/api/v1/requisitions",
            {
                "warehouse": str(self.warehouse.id),
                "justification": "Restock",
                "items": [{"variant": str(self.variant.id), "quantity": "10"}],
            },
            format="json",
            headers=self.headers,
        )
        self.assertEqual(response.status_code, 201, response.data)
        return response.data["id"]

    def test_requisition_submit_and_approve(self):
        requisition_id = self._requisition()
        response = self.client_a.post(
            f"/api/v1/requisitions/{requisition_id}/submit", headers=self.headers
        )
        self.assertEqual(response.status_code, 200)
        response = self.client_b.post(
            f"/api/v1/requisitions/{requisition_id}/approve", headers=self.headers
        )
        self.assertEqual(response.status_code, 200, response.data)
        requisition = Requisition.objects.get(pk=requisition_id)
        self.assertEqual(requisition.status, Requisition.STATUS_APPROVED)
        self.assertEqual(ApprovalDecision.objects.filter(requisition=requisition).count(), 1)

    def test_cannot_approve_own_requisition(self):
        requisition_id = self._requisition()
        self.client_a.post(
            f"/api/v1/requisitions/{requisition_id}/submit", headers=self.headers
        )
        response = self.client_a.post(
            f"/api/v1/requisitions/{requisition_id}/approve", headers=self.headers
        )
        self.assertEqual(response.status_code, 400)

    def test_purchase_order_totals_and_state_machine(self):
        response = self.client_a.post(
            "/api/v1/purchase-orders",
            {
                "supplier": str(self.supplier.id),
                "warehouse": str(self.warehouse.id),
                "order_date": "2026-12-08",
                "shipping_cost": "20.00",
                "items": [
                    {
                        "variant": str(self.variant.id),
                        "ordered_quantity": "10",
                        "unit_cost": "50.00",
                        "tax": "10.00",
                    }
                ],
            },
            format="json",
            headers=self.headers,
        )
        self.assertEqual(response.status_code, 201, response.data)
        self.assertEqual(Decimal(response.data["subtotal"]), Decimal("510.00"))
        self.assertEqual(Decimal(response.data["grand_total"]), Decimal("530.00"))
        order_id = response.data["id"]

        for action, expected in [
            ("submit", "pending_approval"),
            ("approve", "approved"),
            ("send", "sent"),
            ("acknowledge", "acknowledged"),
        ]:
            client = self.client_b if action == "approve" else self.client_a
            result = client.post(
                f"/api/v1/purchase-orders/{order_id}/{action}", headers=self.headers
            )
            self.assertEqual(result.status_code, 200, (action, result.data))
            self.assertEqual(result.data["status"], expected)

        invalid = self.client_a.post(
            f"/api/v1/purchase-orders/{order_id}/approve", headers=self.headers
        )
        self.assertEqual(invalid.status_code, 400)

    def test_cross_tenant_purchase_orders_are_hidden(self):
        PurchaseOrder.objects.create(
            organization=self.other_org,
            number="PO-OTHER",
            supplier=Supplier.objects.create(
                organization=self.other_org, name="B", code="B"
            ),
            warehouse=Warehouse.objects.create(
                organization=self.other_org, name="B", code="BW"
            ),
            order_date="2026-12-08",
        )
        response = self.client_a.get("/api/v1/purchase-orders", headers=self.headers)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["count"], 0)
