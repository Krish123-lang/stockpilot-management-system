from django.db import connection
from django.http import JsonResponse
from drf_spectacular.utils import extend_schema
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response


@extend_schema(request=None, responses={200: None})
@api_view(["GET"])
@permission_classes([AllowAny])
def api_root(request):
    """Discoverable API entry point. This is not a resource collection."""
    return Response(
        {
            "auth": "/api/v1/auth/login",
            "organizations": "/api/v1/organizations",
            "products": "/api/v1/products",
            "categories": "/api/v1/categories",
            "warehouses": "/api/v1/warehouses",
            "suppliers": "/api/v1/suppliers",
            "requisitions": "/api/v1/requisitions",
            "purchase_orders": "/api/v1/purchase-orders",
            "goods_received_notes": "/api/v1/goods-received-notes",
            "invoices": "/api/v1/supplier-invoices",
            "payments": "/api/v1/payments",
            "notifications": "/api/v1/notifications",
            "audit_logs": "/api/v1/audit-logs",
            "reports": "/api/v1/reports",
            "dashboard": "/api/v1/reports/dashboard",
            "inventory": "/api/v1/inventory",
            "inventory_movements": "/api/v1/inventory/movements",
            "stock_alerts": "/api/v1/inventory/alerts",
            "reorder_suggestions": "/api/v1/inventory/reorder-suggestions",
            "schema": "/api/v1/schema/",
            "swagger_ui": "/api/v1/schema/swagger-ui/",
        }
    )


def live(request):
    """Liveness: the process is up."""
    return JsonResponse({"status": "ok"})


def ready(request):
    """Readiness: the database is reachable."""
    try:
        connection.ensure_connection()
    except Exception as exc:  # noqa: BLE001 - readiness must report any failure
        return JsonResponse({"status": "error", "detail": str(exc)}, status=503)
    return JsonResponse({"status": "ready"})
