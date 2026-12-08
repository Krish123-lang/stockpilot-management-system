from django.urls import path

from .views import InvoiceDetailView, InvoiceListCreateView

urlpatterns = [
    path("supplier-invoices", InvoiceListCreateView.as_view(), name="invoice-list"),
    path("supplier-invoices/<uuid:pk>", InvoiceDetailView.as_view(), name="invoice-detail"),
]
