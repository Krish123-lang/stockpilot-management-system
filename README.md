# StockPilot Management System

Multi-tenant inventory and purchase order management SaaS for small and medium businesses.

## Business problem

SMBs track stock and procurement in spreadsheets: no single stock truth, no audit
trail, weak approval control, and no reliable view of what is low, overdue or
costly. StockPilot provides one tenant-isolated system from requisition to payment
with every stock change traceable to a person, document and timestamp.

## Main features

- Organizations, memberships, invitations and 8 configurable roles.
- Email login with rotating refresh cookie, CSRF, rate limiting and silent session restore.
- Products with variants, independent SKUs, categories, brands and warehouses/locations.
- Immutable stock ledger with locked balances, receipts, issues, adjustments,
  transfers, reservations, damaged and rejected stock, and idempotency protection.
- Suppliers, requisitions with approval decisions, and purchase orders with an
  explicit state machine.
- Goods received notes (partial deliveries, damaged/rejected quantities), supplier
  invoices, three-way match flags and partial payments.
- Deterministic reorder suggestions, low/out/dead/slow-moving/overstock alerts.
- In-app notifications with preferences, audit logs, CSV/XLSX/PDF reports and a live dashboard.

## Technology stack

Backend: Python 3.14.10, Django 6.1.4, DRF, SimpleJWT, django-filter,
drf-spectacular (+ sidecar), PostgreSQL 16, Redis 7, Celery, django-axes,
openpyxl, reportlab.

Frontend: React 19, TypeScript (strict), Vite, React Router, TanStack Query,
React Hook Form, Zod, Recharts, Axios, Tailwind CSS.

Infrastructure: Docker Compose, Nginx, GitHub Actions, structured logs, health checks.

## Architecture

```mermaid
flowchart TB
    Browser[React SPA] -->|HTTPS /api/v1| Nginx[Nginx / Vite proxy]
    Nginx --> Django["Django modular monolith"]
    Django --> PG[(PostgreSQL)]
    Django --> Redis[(Redis)]
    Redis --> Worker[Celery worker]
    Beat[Celery beat] --> Redis
    Worker --> PG
```

See `docs/ARCHITECTURE.md` and `docs/DATABASE_DESIGN.md` for details.

## Installation

```powershell
cd D:\DajngoProjects\StockPilot
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r backend\requirements.txt
cd frontend
npm install
```

Copy `.env.example` to `.env` and change `DJANGO_SECRET_KEY` for anything beyond local use.
The Docker Postgres is published on host port **5433**; an older local PostgreSQL
on 5432 (including a `StockPilot` database) is untouched.

Full stack:

```powershell
docker compose up -d --build
python backend\manage.py migrate --settings=config.settings.dev
python scripts\smoke_test.py
```

Split local mode:

```powershell
# terminal 1
cd backend
python manage.py runserver --settings=config.settings.dev

# terminal 2
cd frontend
npm run dev
```

## URLs

- Frontend: http://localhost:5173
- API root: http://localhost:8000/api/v1/
- Swagger UI: http://localhost:8000/api/v1/schema/swagger-ui/
- ReDoc: http://localhost:8000/api/v1/schema/redoc/
- Django admin: http://localhost:8000/admin/
- Health: http://localhost:8000/health/live and `/health/ready`

## Tests

```powershell
cd backend
python manage.py test --settings=config.settings.test
python manage.py spectacular --validate --settings=config.settings.test --file ../docs/openapi-schema.yml
python scripts\smoke_test.py

cd ..\frontend
npm run typecheck
npm test
npm run build
npm audit --omit=dev --audit-level=high
npm run e2e    # with the stack running
```

See `docs/TESTING.md`.

## Demo credentials

```
email:    demo@example.com
password: Str0ngPass!123
```

The smoke test seeds an organization with a category, product/variant, warehouse,
supplier, requisition, purchase order, invoice, payment and stock movements.
A superuser must create an organization before tenant-scoped API calls work.

Access tokens are held in memory; the HttpOnly refresh cookie silently restores
the session on page reload.

## Screenshots

| Dashboard | Products |
|---|---|
| ![Dashboard](docs/screenshots/dashboard.png) | ![Products](docs/screenshots/products.png) |

| Inventory | Stock Monitoring |
|---|---|
| ![Inventory](docs/screenshots/inventory.png) | ![Stock Monitoring](docs/screenshots/stock-monitoring.png) |

| Goods Receiving | Reports |
|---|---|
| ![Goods Receiving](docs/screenshots/goods-receiving.png) | ![Reports](docs/screenshots/reports.png) |

## Deployment

Docker Compose setup and deployment notes are in `docs/DEPLOYMENT.md`.
A live deployment URL will be added here only after a real deployment is verified.

## Documentation

- `docs/ARCHITECTURE.md`
- `docs/DATABASE_DESIGN.md`
- `docs/API_DOCUMENTATION.md`
- `docs/SECURITY.md`
- `docs/DEVELOPMENT_GUIDE.md`
- `docs/DEPLOYMENT.md`
- `docs/TESTING.md`
- `docs/CONTRIBUTING.md`
- `docs/CHANGELOG.md`
- `docs/decisions/`
