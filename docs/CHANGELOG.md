# Changelog

## Unreleased

### Added
- Multi-tenant Django 6.1.4 backend with JWT + HttpOnly refresh cookie auth.
- Organizations, memberships, invitations, roles and permissions.
- Products, variants, categories, brands, warehouses and locations.
- Inventory ledger, locked balances, adjustments, transfers, damaged/reserved stock.
- Suppliers, requisitions, purchase orders with state machine.
- GRNs with partial receiving, idempotency, rejected and damaged quantities.
- Supplier invoices, three-way matching flags and partial payments.
- Deterministic reorder forecasting and stock alerts.
- In-app notifications, preferences and Celery tasks.
- CSV/XLSX/PDF reports and live dashboard API.
- React 19 + TypeScript SPA with a warm light theme.
- Docker Compose, GitHub Actions CI and audit log API.
- Playwright end-to-end smoke test, report exports and admin pages.

### Deployment and portfolio
- CI end-to-end job with Docker Compose and Playwright.
- One-command backup/restore scripts for PostgreSQL.
- Six portfolio screenshots and a 5-minute walkthrough in `docs/PORTFOLIO.md`.
- Plain-language `QUICKSTART.md` and one-command `scripts/start.ps1`.

### Security
- django-axes login rate limiting.
- Cross-tenant isolation regression suite.
- Dependency and query-count checks.
