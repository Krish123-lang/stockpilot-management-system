# Contributing

## Workflow

1. Create a branch from `main`.
2. Make a small, focused change.
3. Add or update tests alongside the change.
4. Run the full verification suite in `docs/TESTING.md`.
5. Commit with a Conventional Commit message, e.g.
   `feat(inventory): add transfer service`.
6. Push and open a pull request.

## Rules

- No business logic in views or serializers.
- No client-supplied organization id trusted without membership validation.
- No migration skipped; `makemigrations --check --dry-run` must pass.
- No failed test ignored.
- No hardcoded data used to fake backend features.
- No secrets committed.

## Style

Python: keep modules cohesive, use selectors for reads and services for writes.
TypeScript: strict mode, typed API services, reusable components, no giant pages.
