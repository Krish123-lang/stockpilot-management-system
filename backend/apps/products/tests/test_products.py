from django.test import TestCase
from rest_framework.test import APIClient

from apps.accounts.models import User
from apps.organizations.models import Membership, Organization, Role

from ..models import Brand, Category, Product, ProductVariant
from ..selectors import products_for_organization


class ProductApiTests(TestCase):
    def setUp(self):
        self.owner = User.objects.create_user(
            email="owner@example.com", password="Str0ngPass!123"
        )
        self.other = User.objects.create_user(
            email="other@example.com", password="Str0ngPass!123"
        )
        self.owner_role = Role.objects.get(codename="owner", organization=None)
        self.viewer_role = Role.objects.get(codename="viewer", organization=None)
        self.org_a = Organization.objects.create(
            name="Org A", slug="org-a", owner=self.owner
        )
        self.org_b = Organization.objects.create(
            name="Org B", slug="org-b", owner=self.other
        )
        Membership.objects.create(
            user=self.owner, organization=self.org_a, role=self.owner_role
        )
        Membership.objects.create(
            user=self.other, organization=self.org_b, role=self.owner_role
        )
        self.client_a = self._client_for(self.owner)
        self.client_b = self._client_for(self.other)
        self.headers_a = {"X-Organization-Id": str(self.org_a.id)}

    def _client_for(self, user):
        client = APIClient()
        login = client.post(
            "/api/v1/auth/login",
            {"email": user.email, "password": "Str0ngPass!123"},
            format="json",
        )
        client.credentials(HTTP_AUTHORIZATION=f"Bearer {login.data['access']}")
        return client

    def _category(self, organization, code="CAT"):
        return Category.objects.create(
            organization=organization, name="Electronics", code=code
        )

    def test_create_product_generates_unique_skus(self):
        category = self._category(self.org_a)
        response = self.client_a.post(
            "/api/v1/products",
            {
                "name": "Laptop",
                "category": str(category.id),
                "variants": [
                    {"name": "8GB/256GB", "cost_price": "500.00", "selling_price": "700.00"},
                    {"name": "16GB/512GB", "cost_price": "700.00", "selling_price": "950.00"},
                ],
            },
            format="json",
            headers=self.headers_a,
        )
        self.assertEqual(response.status_code, 201, response.data)
        self.assertEqual(len(response.data["variants"]), 2)
        skus = [v["sku"] for v in response.data["variants"]]
        self.assertEqual(len(skus), len(set(skus)))
        self.assertEqual(ProductVariant.objects.filter(organization=self.org_a).count(), 2)

    def test_cross_tenant_products_are_isolated(self):
        category_a = self._category(self.org_a)
        category_b = self._category(self.org_b)
        Product.objects.create(
            organization=self.org_a, name="A product", category=category_a
        )
        Product.objects.create(
            organization=self.org_b, name="B secret product", category=category_b
        )

        response = self.client_a.get(
            "/api/v1/products", headers=self.headers_a
        )
        self.assertEqual(response.status_code, 200)
        names = [item["name"] for item in response.data["results"]]
        self.assertIn("A product", names)
        self.assertNotIn("B secret product", names)

    def test_viewer_cannot_create_product(self):
        Membership.objects.filter(user=self.owner, organization=self.org_a).update(
            role=self.viewer_role
        )
        category = self._category(self.org_a)
        response = self.client_a.post(
            "/api/v1/products",
            {"name": "No access", "category": str(category.id), "variants": []},
            format="json",
            headers=self.headers_a,
        )
        self.assertEqual(response.status_code, 403)

    def test_archive_product(self):
        category = self._category(self.org_a)
        product = Product.objects.create(
            organization=self.org_a, name="Old product", category=category
        )
        response = self.client_a.post(
            f"/api/v1/products/{product.id}/archive", headers=self.headers_a
        )
        self.assertEqual(response.status_code, 200)
        product.refresh_from_db()
        self.assertEqual(product.status, Product.STATUS_ARCHIVED)

    def test_product_selector_avoids_n_plus_one(self):
        category = self._category(self.org_a)
        for index in range(5):
            product = Product.objects.create(
                organization=self.org_a, name=f"Product {index}", category=category
            )
            ProductVariant.objects.create(
                organization=self.org_a, product=product, name="Default", sku=f"SKU-{index}"
            )
        with self.assertNumQueries(2):
            products = list(products_for_organization(self.org_a))
            for product in products:
                list(product.variants.all())

    def test_brand_creation(self):
        response = self.client_a.post(
            "/api/v1/brands",
            {"name": "Acme", "code": "ACME"},
            format="json",
            headers=self.headers_a,
        )
        self.assertEqual(response.status_code, 201, response.data)
        self.assertEqual(Brand.objects.filter(organization=self.org_a).count(), 1)
