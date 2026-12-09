# Deployment

## Containers

`docker-compose.yml` defines:

| Service | Purpose |
|---|---|
| `db` | PostgreSQL 16 (host port **5433**) |
| `redis` | Celery broker and cache |
| `web` | Django + gunicorn, runs `collectstatic` on start |
| `worker` | Celery worker |
| `beat` | Celery beat (low-stock scan, overdue reminders) |
| `frontend` | Nginx serving the built SPA and proxying `/api`, `/health`, `/admin`, `/static` |

## Production settings

`config.settings.prod` enables HTTPS redirects, secure cookies, HSTS,
`X_FRAME_OPTIONS=DENY` and `SECURE_CONTENT_TYPE_NOSNIFF`. Local Compose overrides
the SSL/cookie flags so HTTP works on localhost.

## Environment variables

See `.env.example`. Required in production: `DJANGO_SECRET_KEY`, `ALLOWED_HOSTS`,
`POSTGRES_*`, `REDIS_URL`, `CELERY_*`, `CORS_ALLOWED_ORIGINS`.

Never commit `.env` or real credentials.

## Deploy sequence

1. Build images: `docker compose build`
   Python wheels for Linux/Python 3.14 are vendored in `backend/wheels`, so the
   image installs offline with `pip --no-index --find-links`; regenerate that
   directory with `pip download --platform manylinux2014_x86_64 --python-version 3.14 --implementation cp --abi cp314 --only-binary=:all: -r backend/requirements.txt -d backend/wheels` when dependencies change.
2. Apply migrations: `docker compose run --rm web python manage.py migrate`
3. Start: `docker compose up -d`
4. Verify:
   - `/health/live` and `/health/ready` → `200`
   - `/api/v1/schema/swagger-ui/` → interactive docs
   - `/api/v1/` → JSON endpoint directory
   - `/admin/` → Django admin with CSS

## Backups

```powershell
docker compose exec db pg_dump -U stockpilot stockpilot > backup.sql
docker compose exec -T db psql -U stockpilot stockpilot < backup.sql
```

Schedule `pg_dump` outside the container (host cron/Task Scheduler) and store
backups off-host. Test a restore periodically.

## CI/CD

GitHub Actions runs: `pip check`, Django checks, migration check, backend tests,
frontend typecheck, frontend tests, `npm audit --omit=dev`, and production build.
Deployment to a host is the final step and must use the same Compose file.

Live deployment URL: **not yet deployed** — added here only after a real deployment
is verified.
