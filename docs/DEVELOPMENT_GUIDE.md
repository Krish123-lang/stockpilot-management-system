# Development Guide

## Prerequisites

- Python 3.14.10 (virtual environment with `requirements.txt` installed)
- Node 24 / npm 12
- Docker Desktop with Compose

## Initial setup

```powershell
cd D:\DajngoProjects\StockPilot
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r backend\requirements.txt
cd frontend && npm install
```

Copy `.env.example` to `.env` and change the secret for anything beyond local use.

## Running

Docker (full stack):

```powershell
docker compose up -d --build
```

Local split mode:

```powershell
# terminal 1
cd backend
python manage.py migrate --settings=config.settings.dev
python manage.py runserver --settings=config.settings.dev

# terminal 2
cd frontend
npm run dev
```

Vite proxies `/api`, `/health`, `/admin` and `/static` to port 8000.

## Layout rules

- `models.py` — database structure only.
- `selectors.py` — tenant-scoped reads.
- `services.py` — business operations, transactions, locks.
- `permissions.py` — authorization.
- `serializers.py` — validation/representation.
- `views.py` — thin HTTP plumbing.
- `tasks.py` — Celery entry points calling services.

Cross-app reads use selectors; cross-app writes use services. Never write another
app's models from a view. `common` never imports from `apps`.

## Tenant discipline

- Every org-owned model has `organization_id`.
- Active org comes from `X-Organization-Id`, validated against an active membership
  in `TenantJWTAuthentication`.
- Services re-scope querysets by organization.
- Celery tasks accept `organization_id` explicitly.
- Reports/exports use the same scoped selectors.

## Useful commands

```powershell
python manage.py test --settings=config.settings.test
python manage.py spectacular --validate --settings=config.settings.test --file ../docs/openapi-schema.yml
python manage.py makemigrations --check --dry-run --settings=config.settings.test
python scripts/smoke_test.py
```
