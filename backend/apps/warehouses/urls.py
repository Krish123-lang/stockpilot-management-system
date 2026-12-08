from django.urls import path

from .views import (
    LocationListCreateView,
    WarehouseDetailView,
    WarehouseListCreateView,
)

urlpatterns = [
    path("warehouses", WarehouseListCreateView.as_view(), name="warehouse-list"),
    path("warehouses/<uuid:pk>", WarehouseDetailView.as_view(), name="warehouse-detail"),
    path(
        "warehouses/<uuid:warehouse_pk>/locations",
        LocationListCreateView.as_view(),
        name="location-list",
    ),
]
