from django.urls import path

from .views import GRNDetailView, GRNListCreateView

urlpatterns = [
    path("goods-received-notes", GRNListCreateView.as_view(), name="grn-list"),
    path("goods-received-notes/<uuid:pk>", GRNDetailView.as_view(), name="grn-detail"),
]
