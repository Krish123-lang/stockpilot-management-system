from django.urls import path

from .views import SupplierDetailView, SupplierListCreateView, archive_supplier_view

urlpatterns = [
    path("suppliers", SupplierListCreateView.as_view(), name="supplier-list"),
    path("suppliers/<uuid:pk>", SupplierDetailView.as_view(), name="supplier-detail"),
    path("suppliers/<uuid:pk>/archive", archive_supplier_view, name="supplier-archive"),
]
