# StockPilot — Security Design

## 1. Tenant isolation (critical)

1. Every org-owned model has `organization_id`.
2. Active organization is resolved from authenticated membership + validated `X-Organization-Id` header.
3. Querysets are scoped in selectors and re-scoped in services.
4. Permissions check role codenames from the active membership.
5. Reports, exports, and Celery tasks take `organization_id` explicitly and re-validate.
6. Cross-tenant tests are mandatory for every resource type.

## 2. Authentication

Access token lives in memory; refresh token in a rotating HttpOnly cookie. CSRF token required for mutations. Passwords hashed with Django's configured hasher. Auth endpoints are rate-limited with django-axes.

## 3. Input and data safety

- All input validated by serializers and Zod on the client.
- No raw SQL from user input; ORM only.
- File uploads (later phase): MIME allowlist, size limit, random storage names.
- CORS restricted to configured frontend origins.

## 4. Secrets and configuration

All secrets come from environment variables via `django-environ`. `.env` files are gitignored; `.env.example` contains placeholders only. Production enables HTTPS redirects, secure cookies, HSTS, and `--deploy` checks.

## 5. Auth brute-force protection

`django-axes` records failed login attempts per user/IP, locks after 5 failures
for 1 hour, and clears records after a successful login. The request object is
passed into `authenticate()` so the Axes backend can track attempts correctly.

## 6. Dependency checks

CI runs `python -m pip check` and `npm audit --omit=dev --audit-level=high`.
Production dependencies currently report zero known vulnerabilities; dev-only
frontend tooling advisories are tracked separately.

## 7. Audit

Sensitive actions (adjustments, approvals, receiving, supplier changes, permission changes, financial records) write append-only `AuditLog` rows with actor, org, action, resource, before/after values, IP, and correlation ID. Ordinary users cannot modify or delete audit records.
