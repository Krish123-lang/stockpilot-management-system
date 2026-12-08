from django.urls import path

from .views import (
    BrandListCreateView,
    CategoryListCreateView,
    ProductDetailView,
    ProductListCreateView,
    VariantListView,
    archive_product_view,
)

urlpatterns = [
    path("categories", CategoryListCreateView.as_view(), name="category-list"),
    path("brands", BrandListCreateView.as_view(), name="brand-list"),
    path("products", ProductListCreateView.as_view(), name="product-list"),
    path("products/<uuid:pk>", ProductDetailView.as_view(), name="product-detail"),
    path(
        "products/<uuid:pk>/archive", archive_product_view, name="product-archive"
    ),
    path("product-variants", VariantListView.as_view(), name="variant-list"),
]
