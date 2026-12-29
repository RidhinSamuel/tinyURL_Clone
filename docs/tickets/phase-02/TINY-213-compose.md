# TINY-213: Start everything with Compose

| Field | Value |
|---|---|
| **ID** | TINY-213 |
| **Type** | Infrastructure |
| **Story** | [TINY-210: Run it anywhere](EPIC-TINY-200-compose-and-ci.md#tiny-210-run-it-anywhere) |
| **Epic** | [TINY-200: Compose and CI](EPIC-TINY-200-compose-and-ci.md) |
| **Priority** | Must |
| **Estimate** | 5 points |
| **Depends on** | [TINY-212](TINY-212-dockerfile.md) |
| **Branch** | `TINY-213-compose` |
| **Status** | To Do |

## Summary

Describe the application and PostgreSQL in one Compose file, so that a single command starts both in the right order.

## Why it matters

Until now, starting the project took several commands and some memory. This ticket solves "works on my machine" and gives the first half of the phase 2 demonstration.

## Scope

- `infra/compose/compose.yaml` with two services.
- `infra/compose/.env.example` in Git, and your own `infra/compose/.env` outside Git.
- A named volume, health checks, memory limits and loopback-only ports.
- The root `README.md` updated to use Compose.

## Out of scope

- Profiles and all later containers.
- A test database created automatically. You create it once by hand.
- Production settings.

## Interface contract

| Item | `app` | `postgres` |
|---|---|---|
| Image | Built from `backend/` | `postgres:17` |
| Published port | `127.0.0.1:8000` to 8000 | `127.0.0.1:5432` to 5432, so that tests on Windows can reach it |
| Memory limit | 128 MB | 256 MB |
| Health check | Requests `/internal/healthz` | Asks PostgreSQL whether it accepts connections |
| Starts | After `postgres` is healthy | First |
| Storage | None | Named volume `postgres_data` |

| File | Contract |
|---|---|
| `infra/compose/.env.example` | Lists every variable the Compose file needs, with harmless sample values. Compose must accept it as it is. |
| `infra/compose/.env` | Your copy with your own password. Ignored by Git. |

The limits come from [architecture section 20](../../architecture/ARCHITECTURE.md#20-running-on-the-laptop). Compose passes `DATABASE_URL` and `BASE_URL` to the application. No password appears in `compose.yaml` itself.

## Acceptance criteria

- **AC1.** Given `.env.example`, when Compose prints its resolved configuration, then it succeeds and contains exactly the services `app` and `postgres`.
- **AC2.** Given that configuration, when the ports are read, then every published port has the host address `127.0.0.1`.
- **AC3.** Given that configuration, when the limits are read, then `app` has 128 MB and `postgres` has 256 MB.
- **AC4.** Given that configuration, when health checks and start order are read, then both services have a health check, and `app` waits until `postgres` is healthy.
- **AC5.** Given that configuration, when the storage is read, then PostgreSQL's data is on the named volume `postgres_data`.
- **AC6.** Given a fresh copy of `.env`, when the one start command runs, then both containers become healthy, and you can create and open a link.
- **AC7.** Given a stored link, when the containers are removed with `down` and started again, then the link still works.
- **AC8.** Given the repository, when `git ls-files infra/compose` runs, then `.env.example` is listed and `.env` is not, and `compose.yaml` contains no password.
- **AC9.** Given the Compose PostgreSQL with a `tinyurl_test` database, when all committed tests run on Windows, then they pass.

## Tests

- Test file: `backend/tests/test_compose.py` (AC1 to AC5, and the password part of AC8). It needs the `docker` command, but no running containers.
- Run from `backend`:

```powershell
uv run pytest tests/test_compose.py -v
```

- Manual check, from the root:

```powershell
docker stop tinyurl-postgres
docker compose -f infra/compose/compose.yaml up --build --wait
docker compose -f infra/compose/compose.yaml ps
docker stats --no-stream
```

**Careful:** `docker compose down` keeps the volume. `docker compose down -v` permanently deletes it, with every link in it.

## Hints

- Docker documentation: "Compose file reference" (services, volumes, `depends_on`, `healthcheck`), "Control startup and shutdown order" and "Set environment variables".
- Port 5432 can have only one owner. The container from [TINY-132](../phase-01/TINY-132-database-session.md) must be stopped first. Its links do not move to the new volume.
- Services find each other by service name, not by `localhost`.
- A slim image has no `curl`. What does it certainly have that can send an HTTP request?
- PostgreSQL's image includes a small tool that checks readiness. Its name starts with `pg_`.
- Changing the password in `.env` later does not change it in an existing volume. The image uses it only when it creates the data.
- Some characters in a password have a special meaning in a database address. Letters and digits avoid the problem.

## Learning goals

- Describe a system of several containers in one file.
- Explain "started" and "healthy".
- Keep secrets out of Git while documenting what is needed.

## Git steps

The full routine is on the [board](../README.md#routine-for-each-ticket).

1. Start from the latest `main`:

   ```powershell
   git switch main
   git pull --ff-only
   git switch -c TINY-213-compose
   ```

2. Work in small commits.
3. Suggested commits:
   - Add Compose tests and sample environment file
   - Add PostgreSQL service with volume and health check
   - Add application service
   - Set memory limits
   - Describe the one-command start
4. Rebase on `origin/main`, run the tests again, push, and open the pull request.
5. Pull request title: `TINY-213: Start the system with Compose`
