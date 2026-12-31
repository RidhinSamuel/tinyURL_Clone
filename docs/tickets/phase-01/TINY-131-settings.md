# TINY-131: Settings from environment variables

| Field | Value |
|---|---|
| **ID** | TINY-131 |
| **Type** | Feature |
| **Story** | [TINY-130: Storage](EPIC-TINY-100-shorten-and-redirect.md#tiny-130-storage) |
| **Epic** | [TINY-100: Shorten and redirect](EPIC-TINY-100-shorten-and-redirect.md) |
| **Priority** | Must |
| **Estimate** | 2 points |
| **Depends on** | [TINY-112](TINY-112-github-and-first-pr.md) |
| **Branch** | `TINY-131-settings` |
| **Status** | Completed |

## Summary

Read the application's configuration from environment variables through one typed settings class.

## Why it matters

The database address differs between your laptop, the tests, containers and CI. The code must not. A missing setting should stop the application with a clear message, not cause a confusing failure on the first request.

## Scope

- The dependency `pydantic-settings`.
- The class `Settings` with two fields.
- The function `get_settings`, which creates the settings once and reuses them.

## Out of scope

- Connecting to the database ([TINY-132](TINY-132-database-session.md)).
- `.env` files. Compose handles them in [TINY-213](../phase-02/TINY-213-compose.md). The application itself reads only real environment variables.
- Settings for later phases.

## Interface contract

File: `backend/app/config/config.py`

| Name | Signature | Behaviour |
|---|---|---|
| `Settings` | pydantic-settings class, created without arguments | Reads the variables below |
| `get_settings` | `get_settings() -> Settings` | Returns the same object on every call. Cached with `functools.lru_cache`, so tests can call `get_settings.cache_clear()`. |

| Field | Type | Variable | Default |
|---|---|---|---|
| `database_url` | `str` | `DATABASE_URL` | None. It is required. |
| `base_url` | `str` | `BASE_URL` | `http://localhost:8000` |

Example value: `postgresql+asyncpg://USER:PASSWORD@localhost:5432/tinyurl`

Endpoints will ask for settings through a FastAPI dependency on `get_settings`, never at import time.

## Acceptance criteria

- **AC1.** Given `DATABASE_URL` is set, when `Settings()` is created, then `database_url` holds that value.
- **AC2.** Given `DATABASE_URL` is not set, when `Settings()` is created, then a pydantic `ValidationError` is raised that names `database_url`.
- **AC3.** Given `BASE_URL` is not set, when `Settings()` is created, then `base_url` is `http://localhost:8000`.
- **AC4.** Given `BASE_URL` is `https://tiny.example`, when `Settings()` is created, then `base_url` is that value.
- **AC5.** Given `get_settings` was called once, when it is called again, then it returns the same object. After `get_settings.cache_clear()` and a changed variable, it returns the new value.
- **AC6.** Given `DATABASE_URL` is not set, when `app.config.config` and `app.main` are imported, then no error occurs.
- **AC7.** Given `DATABASE_URL` is not set and the current folder has a `.env` file that defines it, when `Settings()` is created, then `ValidationError` is still raised.

## Tests

- Test file: `backend/tests/test_config.py`. It needs no database.
- Run from `backend`:

```powershell
uv run pytest tests/test_config.py -v
```

- To set a variable for the current PowerShell window only, use `$env:BASE_URL = "https://tiny.example"`. Remove it with `Remove-Item Env:BASE_URL`.

## Hints

- FastAPI documentation: "Settings and Environment Variables", including the part about using settings in a dependency.
- pydantic-settings maps field names to variable names and ignores letter case by default.
- Python documentation: `functools.lru_cache`. What happens when the function takes no arguments?
- Look at how the tests set variables. pytest's `monkeypatch` fixture undoes every change after each test.

## Learning goals

- Keep configuration out of the code.
- Understand caching, and why cached state needs a reset in tests.
- Read a pydantic validation error.

## Git steps

The full routine is on the [board](../README.md#routine-for-each-ticket).

1. Start from the latest `main`:

   ```powershell
   git switch main
   git pull --ff-only
   git switch -c TINY-131-settings
   ```

2. Work in small commits.
3. Suggested commits:
   - Add settings tests and dependency
   - Read settings from the environment
   - Cache the settings
4. Rebase on `origin/main`, run the tests again, push, and open the pull request.
5. Pull request title: `TINY-131: Read settings from the environment`
