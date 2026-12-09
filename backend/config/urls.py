from django.contrib import admin
from django.urls import include, path

from common.views import api_root
from drf_spectacular.views import (
    SpectacularAPIView,
    SpectacularRedocView,
    SpectacularSwaggerView,
)

urlpatterns = [
    path("admin/", admin.site.urls),
    path("health/", include("common.urls")),
    path("api/v1/", api_root, name="api-root"),
    path("api/v1/", include("apps.accounts.urls")),
    path("api/v1/", include("apps.organizations.urls")),
    path("api/v1/", include("apps.products.urls")),
    path("api/v1/", include("apps.warehouses.urls")),
    path("api/v1/", include("apps.inventory.urls")),
    path("api/v1/", include("apps.suppliers.urls")),
    path("api/v1/", include("apps.procurement.urls")),
    path("api/v1/", include("apps.receiving.urls")),
    path("api/v1/", include("apps.invoices.urls")),
    path("api/v1/", include("apps.payments.urls")),
    path("api/v1/", include("apps.notifications.urls")),
    path("api/v1/", include("apps.analytics.urls")),
    path("api/v1/", include("apps.audit.urls")),
    path("api/v1/schema/", SpectacularAPIView.as_view(), name="schema"),
    path(
        "api/v1/schema/swagger-ui/",
        SpectacularSwaggerView.as_view(url_name="schema"),
        name="swagger-ui",
    ),
    path(
        "api/v1/schema/redoc/",
        SpectacularRedocView.as_view(url_name="schema"),
        name="redoc",
    ),
]
