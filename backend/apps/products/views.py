from drf_spectacular.utils import extend_schema
from rest_framework import generics, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response

from common.permissions import HasOrgPermission

from .filters import ProductFilter
from .selectors import (
    brands_for_organization,
    categories_for_organization,
    products_for_organization,
    variants_for_organization,
)
from .models import Brand, Category, Product, ProductVariant
from .serializers import (
    BrandSerializer,
    CategorySerializer,
    ProductSerializer,
    ProductVariantSerializer,
)
from .services import archive_product


class ScopedPermissionMixin:
    """Pick a permission codename based on the HTTP verb."""

    view_codename = None
    write_codename = None

    def get_permissions(self):
        self.required_permission = (
            self.write_codename
            if self.request.method in {"POST", "PUT", "PATCH", "DELETE"}
            else self.view_codename
        )
        return super().get_permissions()


class CategoryListCreateView(ScopedPermissionMixin, generics.ListCreateAPIView):
    serializer_class = CategorySerializer
    permission_classes = [HasOrgPermission]
    view_codename = "products.view"
    write_codename = "products.create"

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):
            return Category.objects.none()
        return categories_for_organization(self.request.organization)

    def perform_create(self, serializer):
        serializer.save(organization=self.request.organization)


class BrandListCreateView(ScopedPermissionMixin, generics.ListCreateAPIView):
    serializer_class = BrandSerializer
    permission_classes = [HasOrgPermission]
    view_codename = "products.view"
    write_codename = "products.create"

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):
            return Brand.objects.none()
        return brands_for_organization(self.request.organization)

    def perform_create(self, serializer):
        serializer.save(organization=self.request.organization)


class ProductListCreateView(ScopedPermissionMixin, generics.ListCreateAPIView):
    serializer_class = ProductSerializer
    permission_classes = [HasOrgPermission]
    filterset_class = ProductFilter
    search_fields = ["name", "description", "variants__sku"]
    ordering_fields = ["name", "created_at"]
    view_codename = "products.view"
    write_codename = "products.create"

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):
            return Product.objects.none()
        return products_for_organization(self.request.organization)


class ProductDetailView(ScopedPermissionMixin, generics.RetrieveUpdateAPIView):
    serializer_class = ProductSerializer
    permission_classes = [HasOrgPermission]
    view_codename = "products.view"
    write_codename = "products.update"

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):
            return Product.objects.none()
        return products_for_organization(self.request.organization)


@extend_schema(request=None, responses={200: None})
@api_view(["POST"])
@permission_classes([HasOrgPermission])
def archive_product_view(request, pk):
    if not request.membership.has_permission("products.archive"):
        return Response({"detail": "Permission denied."}, status=403)
    product = products_for_organization(request.organization).filter(pk=pk).first()
    if product is None:
        return Response(status=status.HTTP_404_NOT_FOUND)
    archive_product(product)
    return Response({"status": "archived"})


class VariantListView(generics.ListAPIView):
    serializer_class = ProductVariantSerializer
    permission_classes = [HasOrgPermission]
    required_permission = "products.view"

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):
            return ProductVariant.objects.none()
        return variants_for_organization(self.request.organization)

