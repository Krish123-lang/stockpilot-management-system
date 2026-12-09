from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from common.permissions import HasOrgPermission

from . import selectors, services
from .selectors import dashboard

REPORTS = {
    "stock_valuation": selectors.stock_valuation,
    "low_stock": selectors.low_stock_report,
    "stock_movements": selectors.stock_movement_report,
    "purchase_orders": selectors.purchase_order_report,
    "supplier_spending": selectors.supplier_spending,
    "outstanding_invoices": selectors.outstanding_invoices,
    "expenditure_over_time": selectors.expenditure_over_time,
}


def _rows(report, request):
    if report not in REPORTS:
        return None
    params = request.query_params
    if report == "stock_movements":
        return selectors.stock_movement_report(
            request.organization,
            date_from=params.get("date_from"),
            date_to=params.get("date_to"),
            movement_type=params.get("movement_type"),
            variant=params.get("variant"),
        )
    if report == "purchase_orders":
        return selectors.purchase_order_report(
            request.organization,
            date_from=params.get("date_from"),
            date_to=params.get("date_to"),
            status=params.get("status"),
            supplier=params.get("supplier"),
        )
    return REPORTS[report](request.organization)


class DashboardView(APIView):
    permission_classes = [HasOrgPermission]
    required_permission = "reports.view"

    @extend_schema(request=None, responses={200: None})
    def get(self, request):
        params = request.query_params
        return Response(
            dashboard(
                request.organization,
                date_from=params.get("date_from"),
                date_to=params.get("date_to"),
                warehouse=params.get("warehouse"),
                category=params.get("category"),
            )
        )


@extend_schema(request=None, responses={200: None})
class ReportListView(APIView):
    permission_classes = [HasOrgPermission]
    required_permission = "reports.view"

    @extend_schema(request=None, responses={200: None})
    def get(self, request):
        return Response(list(REPORTS.keys()))


@extend_schema(
    parameters=[
        OpenApiParameter("report", str, required=True),
        OpenApiParameter("export", str, required=False),
        OpenApiParameter("date_from", str, required=False),
        OpenApiParameter("date_to", str, required=False),
    ],
    request=None,
    responses={200: None},
)
class ReportView(APIView):
    permission_classes = [HasOrgPermission]
    required_permission = "reports.view"

    def get(self, request):
        report = request.query_params.get("report")
        rows = _rows(report, request)
        if rows is None:
            return Response({"detail": "Unknown report."}, status=404)
        export = request.query_params.get("export")
        if export in {"csv", "xlsx", "pdf"}:
            exporter = {"csv": services.to_csv, "xlsx": services.to_xlsx, "pdf": services.to_pdf}[export]
            return exporter(rows, report)
        return Response({"report": report, "count": len(rows), "results": rows})
