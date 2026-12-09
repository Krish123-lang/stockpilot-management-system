from django.urls import path

from .views import DashboardView, ReportListView, ReportView

urlpatterns = [
    path("reports", ReportListView.as_view(), name="report-list"),
    path("reports/dashboard", DashboardView.as_view(), name="dashboard"),
    path("reports/view", ReportView.as_view(), name="report-view"),
]
