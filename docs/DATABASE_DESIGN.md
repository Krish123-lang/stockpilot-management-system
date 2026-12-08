# StockPilot — Database Design

## 1. Engine and conventions

- PostgreSQL 16.
- UUID primary keys on all business entities.
- Every org-owned table has `organization_id` FK + composite index with common filter columns.
- `created_at`, `updated_at` on all business tables.
- Quantities: `NUMERIC(18,4)`. Money: `NUMERIC(18,2)`. Never `FloatField`.
- Timestamps stored UTC.

## 2. Logical ER diagram

```mermaid
erDiagram
    USER ||--o{ MEMBERSHIP : has
    ORGANIZATION ||--o{ MEMBERSHIP : has
    ORGANIZATION ||--o{ INVITATION : sends
    ROLE ||--o{ MEMBERSHIP : assigned
    ROLE ||--o{ ROLE_PERMISSION : grants
    ORGANIZATION ||--o{ CATEGORY : owns
    ORGANIZATION ||--o{ BRAND : owns
    CATEGORY ||--o| PRODUCT : parent
    BRAND ||--o| PRODUCT : brand
    PRODUCT ||--o{ VARIANT : has
    ORGANIZATION ||--o{ WAREHOUSE : owns
    WAREHOUSE ||--o{ LOCATION : has
    VARIANT ||--o{ INVENTORY_BALANCE : "per warehouse/location"
    INVENTORY_BALANCE ||--o{ STOCK_MOVEMENT : "ledger"
    ORGANIZATION ||--o{ SUPPLIER : owns
    SUPPLIER ||--o{ SUPPLIER_PRODUCT : catalog
    ORGANIZATION ||--o{ REQUISITION : owns
    REQUISITION ||--o{ REQUISITION_ITEM : has
    REQUISITION ||--o{ APPROVAL_DECISION : records
    ORGANIZATION ||--o{ PURCHASE_ORDER : owns
    SUPPLIER ||--o{ PURCHASE_ORDER : receives
    WAREHOUSE ||--o{ PURCHASE_ORDER : destination
    PURCHASE_ORDER ||--o{ PO_ITEM : has
    PURCHASE_ORDER ||--o{ GRN : receives
    GRN ||--o{ GRN_ITEM : has
    GRN_ITEM ||--o{ STOCK_MOVEMENT : creates
    PURCHASE_ORDER ||--o{ INVOICE : billed_by
    INVOICE ||--o{ INVOICE_ITEM : has
    INVOICE ||--o{ PAYMENT : paid_by
    INVOICE ||--o{ MATCH_FLAG : flagged
    ORGANIZATION ||--o{ NOTIFICATION : owns
    ORGANIZATION ||--o{ AUDIT_LOG : owns
    ORGANIZATION ||--o{ IDEMPOTENCY_KEY : owns
```

## 3. Entity groups

| Group | Entities |
|---|---|
| Identity | User, Organization, Membership, Invitation, Role, Permission |
| Catalogue | Category, Brand, Product, ProductVariant |
| Warehousing | Warehouse, StorageLocation |
| Inventory | InventoryBalance, StockMovement, StockAdjustment, StockTransfer, Reservation |
| Suppliers | Supplier, SupplierProduct |
| Procurement | Requisition, RequisitionItem, ApprovalDecision, PurchaseOrder, POItem |
| Receiving | GoodsReceivedNote, GRNItem |
| Finance | SupplierInvoice, InvoiceItem, ThreeWayMatchFlag, Payment |
| System | Notification, NotificationPreference, AuditLog, IdempotencyKey |

## 4. Critical invariants

- `UNIQUE(organization_id, sku)` on ProductVariant.
- `UNIQUE(organization_id, code)` on Category, Brand, Supplier, Warehouse.
- `UNIQUE(variant_id, warehouse_id, location_id)` on InventoryBalance.
- `UNIQUE(organization_id, key)` on IdempotencyKey.
- `CHECK(quantity >= 0)`, `CHECK(received_qty <= ordered_qty)`.
- `on_delete=PROTECT` for records referenced by history; archive instead of delete.
- PO status transitions enforced in `procurement.services`, not by serializer patches.
- `StockMovement` rows are immutable. Corrections are compensating movements.

## 5. Indexes

- `(organization_id, created_at)` on all transactional tables.
- `(organization_id, status)` on PurchaseOrder, Requisition, Invoice.
- `(organization_id, supplier_id)` on PurchaseOrder, Invoice.
- `(variant_id, created_at)` on StockMovement.
- `(variant_id, warehouse_id, location_id)` on InventoryBalance.

## 6. Inventory model decision

`InventoryBalance` is a materialised snapshot for fast reads. `StockMovement` is the immutable source of truth for audit and reconciliation. All writes go through `inventory.services` inside `transaction.atomic()` with `select_for_update()` on the balance row.

Valuation uses **moving weighted average** at receipt. FIFO is deferred and documented as a future alternative.

## 7. Tenant isolation

Every org-owned row carries `organization_id`. Reads use scoped selectors; writes use services that re-scope by the authenticated membership organization. Automated cross-tenant tests cover every resource type. PostgreSQL row-level security is deferred as defence-in-depth, not an MVP feature.
