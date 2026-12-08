# StockPilot — System Architecture

## 1. Scope

StockPilot is a multi-tenant inventory and procurement SaaS. The MVP implements one coherent value chain:

`organization → product/variant → warehouse → inventory ledger → supplier → requisition → purchase order → GRN → invoice → payment → report`

Sales, customers, workflow designers, ML forecasting, and multi-currency are explicitly out of scope. They are documented, not faked.

## 2. Architecture style

A **modular monolith**: one Django deployment partitioned into cohesive apps, plus a separate React SPA.

Why: stock movements, GRNs, balances, and audit records must commit atomically. One process and one database give real transactions, simple debugging, and one deployment unit. Microservices would require sagas and distributed locks — unjustified here.

## 3. Runtime topology

```mermaid
flowchart TB
    Browser[React + TypeScript SPA] -->|HTTPS /api/v1| Nginx[Nginx / Vite proxy]
    Nginx --> Django[Django 6.1.4 ASGI monolith]
    Django --> PG[(PostgreSQL 16)]
    Django --> Redis[(Redis 7)]
    Redis --> Worker[Celery worker]
    Beat[Celery beat] --> Redis
    Worker --> PG
```

## 4. Backend module map

| App | Owns | May read from | Writes through |
|---|---|---|---|
| accounts | User, Profile, auth flows | organizations | accounts.services |
| organizations | Organization, Membership, Invitation, Role, Permission | accounts | organizations.services |
| products | Category, Brand, Product, ProductVariant | organizations | products.services |
| warehouses | Warehouse, StorageLocation | organizations | warehouses.services |
| inventory | InventoryBalance, StockMovement, Adjustment, Transfer, Reservation | products, warehouses | inventory.services |
| suppliers | Supplier, SupplierProduct | organizations | suppliers.services |
| procurement | Requisition, RequisitionItem, ApprovalDecision, PurchaseOrder, POItem | products, warehouses, suppliers | procurement.services |
| receiving | GoodsReceivedNote, GRNItem | procurement, inventory, warehouses | receiving.services |
| invoices | SupplierInvoice, InvoiceItem, ThreeWayMatchFlag | procurement, receiving | invoices.services |
| payments | Payment | invoices | payments.services |
| notifications | Notification, NotificationPreference | all event sources | notifications.services |
| analytics | Dashboard selectors, report builders, exporters | all read models | read-only |
| audit | AuditLog (append-only) | request context | audit.services.append |
| common | tenant context, permissions, pagination, exceptions, middleware | nothing from apps | n/a |
| config | settings split, urls, celery, asgi/wsgi | n/a | n/a |

There is no `sales` or `customers` app in the new project.

## 5. Layer responsibilities

Per app:

- `models.py` — database structure, constraints, database-level behaviour.
- `selectors.py` — reusable, tenant-scoped read querysets.
- `services.py` — business operations, transactions, locks, state transitions.
- `permissions.py` — DRF permission classes, membership/role checks.
- `serializers.py` — input validation and response representation only.
- `views.py` — HTTP plumbing: authenticate, authorize, call service/selector, respond.
- `urls.py` — routing.
- `tasks.py` — Celery entry points; call services, never views.
- `tests/` — model, serializer, service, API, permission, isolation tests.

A view that contains an `if` about stock, status, or money is a design smell. Move that decision into a service.

## 6. Request lifecycle

1. Browser sends request with `X-Organization-Id` header and access token.
2. Authentication middleware validates the token.
3. Tenant middleware resolves membership for `(user, requested org)`, attaches `request.organization`, `request.membership`, `request.permissions`, `request.correlation_id`. Invalid or inactive membership → 403.
4. DRF permission class checks the required codename against the membership.
5. Serializer validates the payload. Client-supplied `organization` fields are ignored or rejected.
6. View calls a selector (GET) or a service (POST/PUT/PATCH/DELETE).
7. Service opens `transaction.atomic()`, re-scopes all querysets by `organization_id`, uses `select_for_update()` where stock or money is touched, and writes an audit record for sensitive actions.
8. Response uses a consistent envelope and correlation ID.
9. Side effects (notifications, reminders) are queued after commit.

## 7. Background work

Celery beat schedules: low-stock scan, reorder suggestion refresh, expected-delivery reminders, overdue invoice reminders. Workers receive `organization_id` explicitly and re-validate membership at execution time. Notification creation is deduplicated by `(organization, event_type, subject_id)`.

## 8. Deployment topology

Development: Docker Compose with `db`, `redis`, `web`, `worker`, `beat`.
Production: Nginx serves static assets and proxies `/api/` to Django; managed PostgreSQL and Redis; worker and beat as separate processes; `/health/live` and `/health/ready`; structured JSON logs.

## 9. Consequences

Positive: atomic transactions across modules, one deployment, easier debugging, clear ownership.

Trade-offs: shared runtime; boundaries are maintained by discipline and verified in review and tests, not by the framework.
