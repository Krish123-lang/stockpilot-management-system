# StockPilot Management System

Multi-tenant inventory and purchase order management SaaS (Django + React).

## Current status

Foundation complete: Django project, tenant context middleware, custom user and
organization models, health endpoints, React/Vite shell, Docker Compose, CI.
Business modules are implemented incrementally. See `docs/` for architecture
and database decisions.

## Local development

```powershell
# backend checks and tests (uses your prepared virtual environment)
cd backend
python manage.py check --settings=config.settings.test
python manage.py test tests --settings=config.settings.test

# frontend
cd frontend
npm install
npm run typecheck
npm test
npm run dev
```

Docker (full stack):

```powershell
docker compose up --build
```

- Local dev database: `127.0.0.1:5433` (Docker Postgres). Any older PostgreSQL
  instance on 5432, including a database named `StockPilot`, is untouched.
- API: http://localhost:8000/api/v1/
- Swagger: http://localhost:8000/api/v1/schema/swagger-ui/
- Frontend: http://localhost:5173
- Django admin: http://localhost:8000/admin/ (or http://localhost:5173/admin/ via Docker Nginx, or http://localhost:5174/admin/ via the Vite proxy)
- API root: http://localhost:8000/api/v1/ — a plain JSON directory of endpoints, not a styled page. Use Swagger UI / ReDoc for the interactive UI:
  - http://localhost:8000/api/v1/schema/swagger-ui/
  - http://localhost:8000/api/v1/schema/redoc/
  Swagger/ReDoc assets are served locally by `drf-spectacular-sidecar`, so no CDN is required.
- Health: http://localhost:8000/health/live and /health/ready

## Demo credentials

The smoke test seeds this account:

```
email: demo@example.com
password: Str0ngPass!123
```

It owns an organization with a sample category, product/variant and warehouse.
A Django `createsuperuser` account can log into the admin and the SPA, but it
has **no organization membership** until you create an organization with it —
tenant-scoped API calls will otherwise return 401/403. Use the demo account to
explore the full workflow.

Access tokens are stored in memory only, so a page refresh requires signing in again.

## Documentation

- `docs/ARCHITECTURE.md`
- `docs/DATABASE_DESIGN.md`
- `docs/API_DOCUMENTATION.md`
- `docs/SECURITY.md`
- `docs/decisions/`

Live deployment URL, screenshots and demo credentials will be added only after
a real deployment and seed data exist.
