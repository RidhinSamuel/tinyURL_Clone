# TINY-132: PostgreSQL container and database session

| Field | Value |
|---|---|
| **ID** | TINY-132 |
| **Type** | Feature |
| **Story** | [TINY-130: Storage](EPIC-TINY-100-shorten-and-redirect.md#tiny-130-storage) |
| **Epic** | [TINY-100: Shorten and redirect](EPIC-TINY-100-shorten-and-redirect.md) |
| **Priority** | Must |
| **Estimate** | 3 points |
| **Depends on** | [TINY-131](TINY-131-settings.md) |
| **Branch** | `TINY-132-database-session` |
| **Status** | To Do |

## Summary

Start PostgreSQL in one container by hand, and give the application an asynchronous database session that FastAPI can hand to each request.

## Why it matters

Every request that touches data needs its own session, and must give the connection back even when something fails. A generator dependency solves this in one place. [Architecture section 23](../../architecture/ARCHITECTURE.md#23-where-python-features-fit) lists it as a natural use of a generator.

## Scope

- Dependencies `sqlalchemy` (version 2, with asyncio support) and `asyncpg`.
- One PostgreSQL 17 container, started by you with `docker run`.
- Two databases in it: `tinyurl` for running the application and `tinyurl_test` for tests.
- `Base`, `get_engine` and `get_session`.

## Out of scope

- Tables and models ([TINY-133](TINY-133-link-model.md)).
- Compose ([TINY-213](../phase-02/TINY-213-compose.md)).
- Migrations, which arrive in phase 3.

## Interface contract

File: `backend/app/db.py`

| Name | Signature | Behaviour |
|---|---|---|
| `Base` | SQLAlchemy declarative base class | Parent of all models |
| `get_engine` | `get_engine() -> AsyncEngine` | Creates the engine from `get_settings().database_url` on first use. Cached with `functools.lru_cache`, like `get_settings`. |
| `get_session` | `async get_session() -> AsyncIterator[AsyncSession]` | Async generator without parameters. Yields one session, then closes it. **It never commits.** |

`get_session` leaves committing to the code that writes. FastAPI may run the end of such a dependency after the response was sent, so a commit there could fail after the client was told "created".

Cache nothing else that is built from the engine or the settings. After `get_engine.cache_clear()`, a cached session maker would still use the old engine.

| Container item | Value |
|---|---|
| Image and name | `postgres:17`, named `tinyurl-postgres` |
| Published port | 5432, on 127.0.0.1 only |
| Test variable | `TEST_DATABASE_URL`, whose database name must end in `_test` |

Tests delete data. The `_test` ending is a guard, so that they can never run against `tinyurl`.

## Acceptance criteria

- **AC1.** Given `DATABASE_URL` is not set, when `app.db` is imported, then no error occurs and no connection is opened.
- **AC2.** Given a running PostgreSQL, when a session from `get_session` runs `SELECT 1`, then the result is 1.
- **AC3.** Given the generator is used twice, when the sessions are compared, then they are two different `AsyncSession` objects.
- **AC4.** Given a session wrote something without committing, when the generator finishes, then a new session cannot see that change.
- **AC5.** Given a session is in use, when the generator finishes normally or an exception is thrown into it, then its connection returns to the pool. The exception is not hidden.
- **AC6.** Given `get_engine` was called once, when it is called again, then it returns the same object.
- **AC7.** Given the container is running, when `docker port tinyurl-postgres` runs, then every published address starts with `127.0.0.1`.

## Tests

- Test file: `backend/tests/test_db.py`
- Run from `backend`, with your own user and password:

```powershell
$env:TEST_DATABASE_URL = "postgresql+asyncpg://USER:PASSWORD@localhost:5432/tinyurl_test"
uv run pytest tests/test_db.py -v
```

- Manual check: AC7. To see both databases, run `docker exec tinyurl-postgres psql -U USER -c "\l"`.

## Hints

- The PostgreSQL image's page on Docker Hub lists its environment variables. Only one database is created for you. Look up `createdb` for the second.
- `docker run --help`: how is a host address given together with a port?
- SQLAlchemy documentation: "Asynchronous I/O (asyncio)", especially `async_sessionmaker` and `expire_on_commit`.
- FastAPI documentation: "Dependencies with yield".
- In a generator, which code runs after `yield`, and does it still run after an exception? Look up async context managers.
- Read `backend/tests/conftest.py`. You will write a fixture of your own in [TINY-222](../phase-02/TINY-222-database-fixture.md).

## Learning goals

- Explain engine, connection pool, connection and session.
- Use a generator for setup and cleanup.
- Know why tests need a database of their own.

## Git steps

The full routine is on the [board](../README.md#routine-for-each-ticket).

1. Start from the latest `main`:

   ```powershell
   git switch main
   git pull --ff-only
   git switch -c TINY-132-database-session
   ```

2. Work in small commits.
3. Suggested commits:
   - Add database dependencies and session tests
   - Create the engine on first use
   - Provide one session per request
4. Rebase on `origin/main`, run the tests again, push, and open the pull request.
5. Pull request title: `TINY-132: Add database session dependency`
