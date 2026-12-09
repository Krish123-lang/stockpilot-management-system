# StockPilot — Database Design

## 1. Engine and conventions

- PostgreSQL 16, UUID primary keys, `NUMERIC` for money/quantities.
- Every org-owned table has `organization_id` with an index.
- `created_at` / `updated_at` on all business tables; UTC timestamps.
- `PROTECT` on records referenced by history; archive instead of delete.

## 2. Entity groups

| Group | Entities |
|---|---|
| Identity & tenancy | User, Organization, Membership, Invitation, Role, Permission |
| Catalogue | Category, Brand, Product, ProductVariant |
| Warehousing | Warehouse, StorageLocation |
| Inventory | InventoryBalance, StockMovement, StockAdjustment, StockTransfer, ReorderSuggestion |
| Suppliers | Supplier, SupplierProduct |
| Procurement | Requisition, RequisitionItem, ApprovalDecision, PurchaseOrder, POItem |
| Receiving | GoodsReceivedNote, GRNItem |
| Finance | SupplierInvoice, InvoiceItem, ThreeWayMatchFlag, Payment |
| System | Notification, NotificationPreference, AuditLog, IdempotencyKey |
| Security | Axes AccessAttempt, AccessFailureLog, AccessLog |

## 3. Key relationships

```mermaid
erDiagram
    USER ||--o{ MEMBERSHIP : has
    ORGANIZATION ||--o{ MEMBERSHIP : has
    ROLE ||--o{ MEMBERSHIP : assigned
    ORGANIZATION ||--o{ CATEGORY : owns
    CATEGORY ||--o{ PRODUCT : contains
    PRODUCT ||--o{ VARIANT : has
    ORGANIZATION ||--o{ WAREHOUSE : owns
    WAREHOUSE ||--o{ LOCATION : has
    VARIANT ||--o{ INVENTORY_BALANCE : "per location"
    INVENTORY_BALANCE ||--o{ STOCK_MOVEMENT : "ledger"
    VARIANT ||--o{ REORDER_SUGGESTION : forecast
    ORGANIZATION ||--o{ SUPPLIER : owns
    SUPPLIER ||--o{ PURCHASE_ORDER : receives
    PURCHASE_ORDER ||--o{ PO_ITEM : has
    PURCHASE_ORDER ||--o{ GRN : receives
    GRN ||--o{ GRN_ITEM : has
    GRN_ITEM ||--o{ STOCK_MOVEMENT : creates
    PURCHASE_ORDER ||--o{ INVOICE : billed_by
    INVOICE ||--o{ INVOICE_ITEM : has
    INVOICE ||--o{ PAYMENT : paid_by
    INVOICE ||--o{ MATCH_FLAG : flagged
    ORGANIZATION ||--o{ NOTIFICATION : owns
    ORGANIZATION ||--o{ AUDIT_LOG : records
    ORGANIZATION ||--o{ IDEMPOTENCY_KEY : protects
```

## 4. Critical invariants

- `UNIQUE(organization, sku)` on ProductVariant.
- `UNIQUE(variant, warehouse, location)` on InventoryBalance.
- `UNIQUE(organization, key)` on IdempotencyKey and Notification dedupe keys.
- `CHECK` constraints: non-negative quantities; `reserved <= on_hand`.
- PO status transitions only through `procurement.services`.
- StockMovement rows are immutable; corrections are compensating movements.
- Invoice/payment totals derived with `Decimal`; no floats.

## 5. Indexes

- `(organization, created_at)`, `(organization, status)` on transactional tables.
- `(organization, variant, created_at)` on StockMovement.
- `(organization, supplier)` on PurchaseOrder and Invoice.
- Minimal explicit indexes; extra indexes added only when a measured query needs them.

## 6. Design decisions

- Balances are materialised snapshots; the movement ledger is the audit source.
- Valuation uses moving weighted average cost; FIFO is deferred.
- Reorder logic lives in `inventory/forecasting.py`, separate from views.
- Three-way matching stores review flags rather than auto-posting adjustments.
- Row-level PostgreSQL security is deferred; isolation is enforced in scoped
  selectors/services and proven by cross-tenant tests.
