from django.urls import path

from .views import (
    AdjustmentCreateView,
    AdjustmentListView,
    BalanceListView,
    DamageView,
    ReorderSuggestionListView,
    RefreshReorderSuggestionsView,
    IssueView,
    MovementListView,
    ReceiptView,
    StockAlertView,
    ReleaseView,
    ReserveView,
    TransferCreateView,
    TransferListView,
)

urlpatterns = [
    path("inventory", BalanceListView.as_view(), name="inventory-balance-list"),
    path("inventory/movements", MovementListView.as_view(), name="movement-list"),
    path("inventory/alerts", StockAlertView.as_view(), name="inventory-alerts"),
    path(
        "inventory/reorder-suggestions",
        ReorderSuggestionListView.as_view(),
        name="reorder-suggestion-list",
    ),
    path(
        "inventory/reorder-suggestions/refresh",
        RefreshReorderSuggestionsView.as_view(),
        name="reorder-suggestion-refresh",
    ),
    path("inventory/adjustments", AdjustmentListView.as_view(), name="adjustment-list"),
    path("inventory/transfers", TransferListView.as_view(), name="transfer-list"),
    path("inventory/receipts", ReceiptView.as_view(), name="inventory-receipt"),
    path("inventory/issues", IssueView.as_view(), name="inventory-issue"),
    path("inventory/reservations", ReserveView.as_view(), name="inventory-reserve"),
    path("inventory/releases", ReleaseView.as_view(), name="inventory-release"),
    path("inventory/damages", DamageView.as_view(), name="inventory-damage"),
    path("inventory/adjust", AdjustmentCreateView.as_view(), name="inventory-adjust"),
    path("inventory/transfer", TransferCreateView.as_view(), name="inventory-transfer"),
]
