# StockPilot — API Conventions

## 1. Base

- Base path: `/api/v1/`
- JSON only. UTF-8.
- OpenAPI schema: `/api/v1/schema/`, Swagger UI: `/api/v1/schema/swagger-ui/`, ReDoc: `/api/v1/schema/redoc/`.
- Health: `/health/live`, `/health/ready`.

## 2. Resources

```
/api/v1/auth/
/api/v1/organizations/
/api/v1/memberships/
/api/v1/invitations/
/api/v1/products/
/api/v1/categories/
/api/v1/brands/
/api/v1/warehouses/
/api/v1/inventory/
/api/v1/inventory/movements/
/api/v1/inventory/adjustments/
/api/v1/inventory/transfers/
/api/v1/suppliers/
/api/v1/requisitions/
/api/v1/purchase-orders/
/api/v1/goods-received-notes/
/api/v1/supplier-invoices/
/api/v1/payments/
/api/v1/notifications/
/api/v1/reports/
/api/v1/reports/dashboard
/api/v1/reports/view?report=<name>&export=csv|xlsx|pdf
/api/v1/audit-logs/
/api/v1/notifications/
/api/v1/notification-preferences
/api/v1/memberships/{id}   PATCH (role assignment)
```

## 3. Tenant context

Clients must send `X-Organization-Id: <uuid>` on every authenticated request. The server validates it against an active `Membership`. A body/query `organization` field is never trusted. Missing header falls back to the user's single active membership, if exactly one exists.

## 4. Pagination, filtering, search, ordering

- Pagination: `?page=1&page_size=25` (max 100).
- Filtering: `?status=&warehouse_id=&supplier_id=&date_from=&date_to=`.
- Search: `?search=` via django-filter.
- Ordering: `?ordering=-created_at`.

## 5. Error envelope

```json
{
  "error": {
    "code": "permission_denied",
    "message": "You do not have permission to perform this action.",
    "details": {},
    "correlation_id": "..."
  }
}
```

Success responses use resource JSON for details and `{ "count", "next", "previous", "results" }` for lists.

## 6. State transitions

Status-changing operations are explicit actions:

```
POST /api/v1/purchase-orders/{id}/submit
POST /api/v1/purchase-orders/{id}/approve
POST /api/v1/purchase-orders/{id}/cancel
```

Serializers never accept a raw `status` field on update.

## 7. Idempotency

`POST /api/v1/goods-received-notes/` and `POST /api/v1/payments/` require `Idempotency-Key`. Duplicate key for the same organization returns the original response instead of creating a second record.

## 8. Authentication strategy

- Access token: short-lived, held in React memory only (never localStorage).
- Refresh token: rotating, `Secure`, `HttpOnly`, `SameSite=Lax` cookie.
- Mutating requests from the SPA send `X-CSRFToken`.
- Login is email-based.
