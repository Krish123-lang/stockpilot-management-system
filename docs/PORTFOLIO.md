# Portfolio Walkthrough

## 60-second pitch

StockPilot is a multi-tenant inventory and procurement SaaS. It replaces
spreadsheet-based stock tracking with a tenant-isaled system where every stock
change is an immutable, auditable movement. A user can go from a replenishment
request to an approved purchase order, a partial delivery, a supplier invoice and
a payment without leaving the organization's data boundary. The backend is a
modular Django monolith with PostgreSQL, Redis and Celery; the frontend is a
strictly typed React SPA.

## Live demo script (5 minutes)

Use `.\scripts\start.ps1`, then open http://localhost:5173.

1. Log in as **demo@example.com / Str0ngPass!123** (Owner). Show the dashboard:
   real metrics, charts, filters and previous-period comparison.
2. Open **Products** — show categories, variants with independent SKUs, and add a
   product. Show **Categories** to add a new group.
3. Open **Inventory** — receive 10 units, then adjust by `-2`, then transfer 5
   to the other warehouse. Open **Movements** and point at the `receipt`,
   `adjustment_out`, `transfer_out` and `transfer_in` rows.
4. Open **Stock Monitoring** — show alerts and the reorder point calculation:
   `average daily demand × lead time + safety stock`. Click **Recalculate**.
5. Open **Approvals** — approve the requisition created by **manager@example.com**.
   Explain why self-approval is blocked, and show the clear error message if you
   try to approve your own request.
6. Open **Goods Receiving** — select the partially received PO, enter the
   remaining quantity, confirm, then show the PO status change and the new GRN.
7. Open **Invoices** and **Payments** — show the three-way match flag and a
   partial payment.
8. Open **Reports** — download a CSV/XLSX/PDF and show it contains only this
   organization's data.
9. Open **Audit Logs** — show actor, action, resource, IP and correlation ID.
10. Log out, log in as **manager@example.com**, and show that permissions differ.

## Engineering talking points

### Why a modular monolith?
All critical workflows cross several domains (PO → GRN → stock → invoice). One
process and one PostgreSQL database let these commit atomically with real
transactions. Microservices would require sagas and distributed locks without a
real scaling need.

### Tenant isolation
Every org-owned row has `organization_id`. `TenantJWTAuthentication` validates
`X-Organization-Id` against an active membership after DRF authentication.
Selectors re-scope reads; services re-scope writes; Celery tasks take the org id
explicitly. `tests/test_cross_tenant.py` proves 11 endpoints never leak another
tenant's data.

### Inventory correctness
Balances are materialised snapshots; `StockMovement` is the immutable source of
truth. Services use `transaction.atomic()` and `select_for_update()` on balance
rows. Corrections are compensating movements, never edits to history. Idempotency
keys protect GRNs and payments from double submission.

### Permission model
Roles are organization-scoped and permission codenames are enforced in backend
permission classes. The UI only reflects what the backend allows. Object-level
rules (no self-approval) are enforced in services.

### Forecasting
`inventory/forecasting.py` is deliberately separate from views so a better
algorithm can be swapped in. It is deterministic and explainable, not fake ML.

### Reports
CSV via `csv`, XLSX via `openpyxl`, PDF via `reportlab`. All data comes from
scoped selectors. Exports are generated from actual records.

## Trade-offs and deferred work

Be explicit about these in an interview:

- Moving-average valuation; FIFO is deferred.
- No sales module, so "top selling" is labelled "top issued" from stock movements.
- Fixed two-step approvals instead of a visual workflow builder.
- Application-level tenant isolation; PostgreSQL RLS is deferred as defence in depth.
- Product images/barcodes, expiry alerts, supplier scorecards and true ML
  forecasting are intentionally out of scope.

## Evidence

| Claim | Where to look |
|---|---|
| 68 backend tests pass | `docs/TESTING.md`, GitHub Actions `backend` job |
| 6 Playwright E2E tests pass | `frontend/e2e/smoke.spec.ts`, CI `e2e` job |
| Cross-tenant isolation | `backend/tests/test_cross_tenant.py` |
| Inventory concurrency/locking | `apps/inventory/services.py`, `test_inventory.py` |
| OpenAPI | `/api/v1/schema/swagger-ui/` and `docs/openapi-schema.yml` |
| Architecture decisions | `docs/ARCHITECTURE.md`, `docs/decisions/` |
| Screenshots | `docs/screenshots/` |

## Likely interview questions

1. **How do you prevent one tenant seeing another's data?**  
   Membership-validated org header, scoped selectors/services, and automated
   cross-tenant tests on every resource.

2. **How do you handle simultaneous stock receipts?**  
   Row locking with `select_for_update()` on the balance row inside an atomic
   transaction; the ledger is immutable.

3. **Why not store tokens in localStorage?**  
   XSS risk. Access token is in memory; refresh token is an HttpOnly cookie with
   CSRF protection and rotation. The session is restored silently on reload.

4. **How would you add a better forecasting model?**  
   Replace `inventory/forecasting.py`; the API and services do not depend on the
   algorithm.

5. **Why not microservices?**  
   Transactional coupling between PO, GRN, stock and invoice; a monolith keeps
   correctness simple and deployment cheap.
