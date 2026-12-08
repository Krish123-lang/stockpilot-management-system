from django.urls import path

from .views import (
    PurchaseOrderActionView,
    PurchaseOrderDetailView,
    PurchaseOrderListCreateView,
    RequisitionActionView,
    RequisitionDetailView,
    RequisitionListCreateView,
)

urlpatterns = [
    path("requisitions", RequisitionListCreateView.as_view(), name="requisition-list"),
    path("requisitions/<uuid:pk>", RequisitionDetailView.as_view(), name="requisition-detail"),
    path(
        "requisitions/<uuid:pk>/<str:action>",
        RequisitionActionView.as_view(),
        name="requisition-action",
    ),
    path("purchase-orders", PurchaseOrderListCreateView.as_view(), name="purchase-order-list"),
    path("purchase-orders/<uuid:pk>", PurchaseOrderDetailView.as_view(), name="purchase-order-detail"),
    path(
        "purchase-orders/<uuid:pk>/<str:action>",
        PurchaseOrderActionView.as_view(),
        name="purchase-order-action",
    ),
]
