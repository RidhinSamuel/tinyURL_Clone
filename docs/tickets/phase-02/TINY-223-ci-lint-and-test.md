# TINY-223: CI: lint and tests

| Field | Value |
|---|---|
| **ID** | TINY-223 |
| **Type** | Infrastructure |
| **Story** | [TINY-220: Automatic checks](EPIC-TINY-200-compose-and-ci.md#tiny-220-automatic-checks) |
| **Epic** | [TINY-200: Compose and CI](EPIC-TINY-200-compose-and-ci.md) |
| **Priority** | Must |
| **Estimate** | 5 points |
| **Depends on** | [TINY-213](TINY-213-compose.md), [TINY-221](TINY-221-ruff.md) |
| **Branch** | `TINY-223-ci-lint-and-test` |
| **Status** | To Do |

## Summary

Create a GitHub Actions workflow that runs Ruff and all tests for every pull request and every push to `main`.

## Why it matters

People forget to run tests. A pipeline does not. It also starts from an empty machine each time, so it finds files you forgot to commit and settings that exist only on your laptop.

## Scope

- One workflow file with a `lint` job and a `test` job.
- A real PostgreSQL for the `test` job.
- Dependencies installed from the lock file.

## Out of scope

- Building the image ([TINY-224](TINY-224-ci-build-image.md)).
- Blocking merges ([TINY-225](TINY-225-protect-main.md)).
- Deployment, which arrives in phase 9.

## Interface contract

File: `.github/workflows/ci.yml`, workflow name `CI`

| Item | Contract |
|---|---|
| Triggers | Pull requests, and pushes to `main` |
| Permissions | Read-only access to the repository contents |
| Job `lint` | Runs both Ruff commands from [TINY-221](TINY-221-ruff.md) |
| Job `test` | Runs all tests in `backend/tests` against a PostgreSQL 17 service |
| Database | `TEST_DATABASE_URL` points to a database whose name ends in `_test` |
| Dependencies | Python 3.13 through uv. The run fails if `uv.lock` does not match `pyproject.toml`. |

Keep the job names exactly as written. [TINY-225](TINY-225-protect-main.md) refers to them.

The database password in this workflow is a throwaway value for a container that lives for one run. It must differ from your own password.

## Acceptance criteria

- **AC1.** Given an open pull request, when a commit is pushed to it, then the jobs `lint` and `test` run and appear on the pull request.
- **AC2.** Given a merge to `main`, when it finishes, then the same workflow runs on `main`.
- **AC3.** Given the `test` log, when it is read, then the number of tests that passed equals the number on your laptop, and no database test was skipped.
- **AC4.** Given the `test` job, when it starts the tests, then PostgreSQL has already reported that it is healthy.
- **AC5.** Given a commit with an unused import, when CI runs, then `lint` fails and its log names the file and line. Fix it afterwards.
- **AC6.** Given a dependency in `pyproject.toml` that is missing from the lock file, when CI runs, then it fails during installation. Undo it afterwards.
- **AC7.** Given the workflow file, when it is read, then the token has only read access to contents, and no personal secret appears in it.

## Tests

- Test file: none. The workflow is tested by running it on GitHub.
- Before pushing, run the same commands as CI, from `backend`:

```powershell
uv sync --locked
uv run ruff check .
uv run ruff format --check .
uv run pytest $(git ls-files "tests/test_*.py")
```

- Manual check: the "Checks" part of the pull request and the "Actions" tab.

## Hints

- GitHub documentation: "Understanding GitHub Actions", "Events that trigger workflows", "Creating PostgreSQL service containers" and "Controlling permissions for GITHUB_TOKEN".
- uv documentation: the guide "Using uv in GitHub Actions".
- Commands start in the repository root. Look up the working directory setting for steps and jobs.
- The jobs run on separate machines. What one installs, the other does not have.
- A service container can start before PostgreSQL is ready. How does a service declare a health check?
- YAML depends on indentation. If GitHub shows no run at all, the file probably has a syntax error.
- Use a pull request to develop the workflow, and tidy the commits with an interactive rebase before you merge.

## Learning goals

- Read a workflow as events, jobs, steps and services.
- Debug a machine that you can see only through its log.
- Know why CI installs from the lock file.

## Git steps

The full routine is on the [board](../README.md#routine-for-each-ticket).

1. Start from the latest `main`:

   ```powershell
   git switch main
   git pull --ff-only
   git switch -c TINY-223-ci-lint-and-test
   ```

2. Work in small commits.
3. Suggested commits:
   - Run lint in CI
   - Run tests against PostgreSQL in CI
4. Rebase on `origin/main`, run the tests again, push, and open the pull request.
5. Pull request title: `TINY-223: Run lint and tests in CI`
