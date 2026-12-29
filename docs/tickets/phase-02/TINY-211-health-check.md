# TINY-211: Health check endpoint

| Field | Value |
|---|---|
| **ID** | TINY-211 |
| **Type** | Feature |
| **Story** | [TINY-210: Run it anywhere](EPIC-TINY-200-compose-and-ci.md#tiny-210-run-it-anywhere) |
| **Epic** | [TINY-200: Compose and CI](EPIC-TINY-200-compose-and-ci.md) |
| **Priority** | Must |
| **Estimate** | 1 point |
| **Depends on** | [TINY-151](../phase-01/TINY-151-phase-1-demo.md) |
| **Branch** | `TINY-211-health-check` |
| **Status** | To Do |

## Summary

Add `GET /internal/healthz`, which answers "the process is running" and checks nothing else.

## Why it matters

Docker needs a way to ask whether the application is alive. This is a **liveness** check. If it also checked the database, a short database outage would restart a healthy application and make things worse ([architecture section 18](../../architecture/ARCHITECTURE.md#18-observability)).

## Scope

- One endpoint with a fixed answer.

## Out of scope

- Readiness (`/internal/readyz`), which arrives in phase 6.
- Metrics, which arrive in phase 9.
- Blocking `/internal/*` from outside. Nginx does that from phase 6. Until then, everything listens on your own machine only.

## Interface contract

`GET /internal/healthz`, included in `app` from `app.main`. Suggested file: `backend/app/health.py`

| Item | Contract |
|---|---|
| Status | 200 |
| Body | `{"status": "ok"}` |
| Dependencies | None. No session, no settings, no other service. |

The path is under `/internal/` because `healthz` is seven letters. `/healthz` would look like a valid short code ([architecture section 7](../../architecture/ARCHITECTURE.md#7-the-finished-system)).

The application still needs PostgreSQL to start, because it creates tables at startup. The endpoint must work when the database disappears afterwards.

## Acceptance criteria

- **AC1.** Given the application, when `GET /internal/healthz` is sent, then the status is 200 and the JSON body is exactly `{"status": "ok"}`.
- **AC2.** Given `DATABASE_URL` is not set and startup code did not run, when the endpoint is called, then the answer is the same.
- **AC3.** Given a `get_session` dependency that is replaced by one that always fails, when the endpoint is called, then the answer is the same.
- **AC4.** Given the application is running, when PostgreSQL is stopped and the endpoint is called, then the status is 200.
- **AC5.** Given no stored link with the code `healthz`, when `GET /healthz` is sent, then the status is 404. It is treated as a short code.

## Tests

- Test file: `backend/tests/test_health.py`
- Run from `backend`, with `TEST_DATABASE_URL` set (AC1 and AC5 need the database):

```powershell
uv run pytest tests/test_health.py -v
```

- Manual check for AC4, with the application running in another window:

```powershell
docker stop tinyurl-postgres
curl.exe -i http://localhost:8000/internal/healthz
docker start tinyurl-postgres
```

## Hints

- FastAPI documentation: "Bigger Applications - Multiple Files", for a router with a prefix.
- FastAPI documentation: "Testing Dependencies with Overrides". The test for AC3 uses this, and phase 4 depends on it heavily.
- Does `/{code}` match a path with two segments? Try it before you worry about route order.
- Docker documentation: the `HEALTHCHECK` instruction. Which exit codes mean healthy and unhealthy?

## Learning goals

- Explain liveness and readiness, and what should happen when each fails.
- See how a dependency override replaces a real part in a test.

## Git steps

The full routine is on the [board](../README.md#routine-for-each-ticket).

1. Start from the latest `main`:

   ```powershell
   git switch main
   git pull --ff-only
   git switch -c TINY-211-health-check
   ```

2. Work in small commits.
3. Suggested commits:
   - Add health check tests
   - Add liveness endpoint
4. Rebase on `origin/main`, run the tests again, push, and open the pull request.
5. Pull request title: `TINY-211: Add liveness endpoint`
