# Testing

## Backend

Django's test runner (pytest-django is not installed):

```powershell
cd backend
python manage.py test --settings=config.settings.test -v 1
```

Test settings use in-memory SQLite, locmem cache and eager Celery. Coverage areas:

- models and constraints
- serializers and validation
- services (inventory transactions, state machines, idempotency)
- permissions and role enforcement
- authentication and rate limiting
- cross-tenant isolation for every resource type
- report/export correctness
- query-count guard against N+1

## Frontend

```powershell
cd frontend
npm run typecheck
npm test
npm run build
```

Vitest covers service contracts; typecheck enforces strict TypeScript.

End-to-end (Playwright) with the stack running:

```powershell
cd frontend
npm run e2e
```

`e2e/smoke.spec.ts` logs in with the demo account, verifies silent session restore
after reload, and navigates to authenticated pages.

## Live smoke test

With the stack running:

```powershell
python scripts/smoke_test.py
```

It exercises register → login → organization → category → product → warehouse →
supplier → receipt/issue → requisition → purchase order → invoice → payment →
reorder refresh → alerts → notifications → reports → dashboard.

## Manual verification checklist

- Login, refresh the page, session is restored silently.
- `/admin/` renders with CSS.
- Swagger and ReDoc render without CDN access.
- Two organizations cannot see each other's data.
- Receiving the same idempotency key twice does not change stock twice.
- Exports contain only current organization records.
