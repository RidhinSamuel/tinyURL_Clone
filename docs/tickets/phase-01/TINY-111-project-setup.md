# TINY-111: Repository, Python 3.13 and the first test

| Field | Value |
|---|---|
| **ID** | TINY-111 |
| **Type** | Setup |
| **Story** | [TINY-110: Project foundation](EPIC-TINY-100-shorten-and-redirect.md#tiny-110-project-foundation) |
| **Epic** | [TINY-100: Shorten and redirect](EPIC-TINY-100-shorten-and-redirect.md) |
| **Priority** | Must |
| **Estimate** | 2 points |
| **Depends on** | None |
| **Branch** | `TINY-111-project-setup` |
| **Status** | Completed |

## Summary

Create the Git repository, install Python 3.13 through uv, and set up a backend project in which one pytest test passes. The application is an empty FastAPI instance with no endpoints of its own.

## Why it matters

Every later ticket relies on three things working: version control, a known Python version, and a test command. The laptop's default Python is 3.8.2, which no longer receives security fixes. uv gives this project its own Python and leaves the system one alone.

## Scope

- A Git repository in the project root, with `main` as the default branch.
- A first commit on `main` that contains only `docs/`.
- A root `.gitignore`.
- uv installed, and Python 3.13 pinned for `backend/`.
- `backend/pyproject.toml` and `backend/uv.lock`.
- Runtime dependencies `fastapi` and `uvicorn`. Development dependencies `pytest`, `pytest-asyncio` and `httpx`.
- The package `backend/app/` with a FastAPI instance.
- A short `backend/README.md` with the command that runs the tests.

## Out of scope

- GitHub and pull requests ([TINY-112](TINY-112-github-and-first-pr.md)).
- Settings, database libraries and Ruff. Each arrives in the ticket that needs it.
- Any endpoint.

## Interface contract

| Item | Contract |
|---|---|
| `backend/app/__init__.py` | Makes `app` an importable package |
| `backend/app/main.py` | Exposes `app`, an instance of `fastapi.FastAPI` |
| `backend/pyproject.toml` | `requires-python` allows 3.13 and nothing older |
| `backend/.python-version` | Pins 3.13 |
| `.gitignore` (root) | Ignores virtual environments, Python and pytest caches, and `.env` files at any depth. Does not ignore `.env.example` or `uv.lock`. |

Importing `app.main` must have no side effects: no environment variables read, no connections opened. This rule stays in force for the whole project, because every test file imports the application.

## Acceptance criteria

- **AC1.** Given the `backend` folder, when `uv run python --version` runs, then it prints a 3.13 version.
- **AC2.** Given the project's environment, when a test imports `app` from `app.main`, then it receives a `FastAPI` instance.
- **AC3.** Given a new terminal in which no `PYTHONPATH` is set, when the ticket's test command runs from `backend`, then the tests are found and pass.
- **AC4.** Given the repository root, when `git check-ignore backend/.venv infra/compose/.env` runs, then both paths are printed.
- **AC5.** Given the repository root, when `git check-ignore infra/compose/.env.example backend/uv.lock` runs, then nothing is printed.
- **AC6.** Given the finished ticket, when `git log --oneline main` runs, then the first commit contains only `docs/`, and later commits contain the project skeleton.

## Tests

- Test file: `backend/tests/test_project_setup.py` (AC1 to AC3)
- Run from `backend`:

```powershell
uv run pytest tests/test_project_setup.py
```

- Manual check: AC4 to AC6 with the commands above.

Test files for later tickets may already be on your disk. Leave them uncommitted until you start their ticket. See the board's [testing notes](../README.md#testing-notes).

## Hints

- uv documentation: "Installing uv", "Install Python", "Working on projects" and "Managing dependencies". On Windows, uv can be installed with WinGet.
- uv separates runtime dependencies from development ones. Look up dependency groups.
- If pytest reports `No module named 'app'`, read about the `pythonpath` setting in pytest's configuration reference.
- If pytest-asyncio prints a deprecation warning about the fixture loop scope, set `asyncio_default_fixture_loop_scope` to `"function"` in pytest's configuration. Leave its mode at the default, `strict`.
- Git needs your name and email before the first commit. Look up `git config user.name`.
- Avoid `git add .` in this ticket. Name the paths, then check `git status` before each commit.
- A negated pattern in `.gitignore` starts with `!`.

## Learning goals

- Know why a project pins its Python version and commits its lock file.
- Tell the working tree, the staging area and a commit apart.
- Run one pytest file and read its output.

## Git steps

The full routine is on the [board](../README.md#routine-for-each-ticket).

1. Create the repository with `main` as its first branch, and commit `docs/` there.
2. Create the ticket's branch: `git switch -c TINY-111-project-setup`
3. Suggested commits:
   - Add architecture and ticket documents (on `main`)
   - Add gitignore
   - Add backend project with Python 3.13
   - Add empty FastAPI application and its test
4. There is no remote yet, so finish locally: switch to `main`, run `git merge --ff-only` with the branch name, and delete the branch.
5. Pull request title: none. Pull requests start with the next ticket.
