# TINY-133: Link model and table creation

| Field | Value |
|---|---|
| **ID** | TINY-133 |
| **Type** | Feature |
| **Story** | [TINY-130: Storage](EPIC-TINY-100-shorten-and-redirect.md#tiny-130-storage) |
| **Epic** | [TINY-100: Shorten and redirect](EPIC-TINY-100-shorten-and-redirect.md) |
| **Priority** | Must |
| **Estimate** | 3 points |
| **Depends on** | [TINY-132](TINY-132-database-session.md) |
| **Branch** | `TINY-133-link-model` |
| **Status** | To Do |

## Summary

Describe the `links` table as a SQLAlchemy model, and create the table when the application starts.

## Why it matters

The database is the last line of defence. Application code can have bugs, or two requests can run at the same moment. The rules in the table still hold. The unique rule on `code` is what guarantees that a code never points to two links.

## Scope

- The model `Link` with exactly the four phase 1 columns from [architecture section 2](../../architecture/ARCHITECTURE.md#2-start-here-phase-1).
- Table creation at application startup.
- Closing the engine's connections at shutdown.

## Out of scope

- Expiry, ownership and all other later columns.
- Migrations. Creating tables at startup is a temporary phase 1 solution, and phase 3 replaces it.
- Generating codes ([TINY-141](TINY-141-create-link.md)).

## Interface contract

File: `backend/app/models.py`, class `Link`, table `links`

| Attribute | Database type | Rules |
|---|---|---|
| `id` | `bigint` | Primary key. Filled from the sequence `links_id_seq`, which starts at 1, when no value is given. |
| `code` | `varchar(30)` | Not null, unique, case-sensitive |
| `target_url` | `text` | Not null. The database itself refuses more than 2,048 characters. |
| `created_at` | `timestamptz` | Not null. Filled automatically when no value is given. |

File: `backend/app/main.py`

| Moment | Behaviour |
|---|---|
| Startup | Creates missing tables through `get_engine()`. Existing tables and rows stay as they are. |
| Shutdown | Disposes of the engine, so no connection stays open |

If PostgreSQL cannot be reached at startup, the application does not start. That is acceptable in phases 1 and 2.

## Acceptance criteria

- **AC1.** Given an empty test database, when the application starts, then the table `links` exists with exactly the four columns and types above.
- **AC2.** Given a table with one link, when the application stops and starts again, then the link is still there.
- **AC3.** Given a new `Link` with only `code` and `target_url`, when it is saved, then `id` is a positive number from `links_id_seq` and `created_at` is a time with a time zone, close to now.
- **AC4.** Given a stored link, when a second one with the same `code` is saved, then the database raises an integrity error.
- **AC5.** Given a stored link with the code `aB`, when one with the code `Ab` is saved, then both exist.
- **AC6.** Given a link without `code` or without `target_url`, when it is saved, then the database raises an integrity error.
- **AC7.** Given a `target_url` of 2,048 characters, when it is saved, then it succeeds. With 2,049 characters the database refuses it.
- **AC8.** Given the application ran and used the database, when it shuts down, then the engine holds no open connections.

## Tests

- Test file: `backend/tests/test_models.py`
- Run from `backend`, with `TEST_DATABASE_URL` set as in [TINY-132](TINY-132-database-session.md):

```powershell
uv run pytest tests/test_models.py -v
```

- Manual check: set `DATABASE_URL` to the `tinyurl` database, start the application with `uv run uvicorn app.main:app --reload`, then look at the table:

```powershell
docker exec tinyurl-postgres psql -U USER -d tinyurl -c "\d links"
```

## Hints

- SQLAlchemy documentation: "ORM Declarative Mapping" with `Mapped` and `mapped_column`, "Constraints and Indexes", and `DateTime` with time zones.
- Which rule can limit the length of a `text` column? Compare unique, not-null and check constraints.
- FastAPI documentation: "Lifespan Events". It uses an async context manager.
- Table creation is a synchronous SQLAlchemy function. The asyncio chapter shows how to call it from asynchronous code.
- SQLAlchemy knows only models that were imported. If no table appears, ask whether `app.main` ever loads `app.models`.

## Learning goals

- Decide which rules belong in the database.
- Read a table description in `psql`.
- Understand application startup and shutdown.

## Git steps

The full routine is on the [board](../README.md#routine-for-each-ticket).

1. Start from the latest `main`:

   ```powershell
   git switch main
   git pull --ff-only
   git switch -c TINY-133-link-model
   ```

2. Work in small commits.
3. Suggested commits:
   - Add link model tests
   - Add the link model with its rules
   - Create tables at startup
   - Close connections at shutdown
4. Rebase on `origin/main`, run the tests again, push, and open the pull request.
5. Pull request title: `TINY-133: Add link model and create tables at startup`
