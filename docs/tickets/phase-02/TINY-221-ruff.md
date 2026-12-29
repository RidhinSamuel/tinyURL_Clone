# TINY-221: Lint and format with Ruff

| Field | Value |
|---|---|
| **ID** | TINY-221 |
| **Type** | Tooling |
| **Story** | [TINY-220: Automatic checks](EPIC-TINY-200-compose-and-ci.md#tiny-220-automatic-checks) |
| **Epic** | [TINY-200: Compose and CI](EPIC-TINY-200-compose-and-ci.md) |
| **Priority** | Must |
| **Estimate** | 2 points |
| **Depends on** | [TINY-151](../phase-01/TINY-151-phase-1-demo.md) |
| **Branch** | `TINY-221-ruff` |
| **Status** | To Do |

## Summary

Add Ruff, which checks the code for likely mistakes and gives it one consistent format.

## Why it matters

Automatic formatting ends discussions about style and keeps pull requests about behaviour. A linter finds problems such as unused imports in moments. CI will run the same commands in [TINY-223](TINY-223-ci-lint-and-test.md), so they must pass locally first.

## Scope

- Ruff as a development dependency.
- Its configuration in `backend/pyproject.toml`.
- Existing code and tests cleaned up until both commands pass.
- The two commands added to `backend/README.md`.

## Out of scope

- Type checking and Git hooks.
- Strict rule sets. Start small, and add rules when you know why.
- Behaviour changes. This ticket must not change what the application does.

## Interface contract

| Command, from `backend` | Contract |
|---|---|
| `uv run ruff check .` | Exit code 0 when there are no findings |
| `uv run ruff format --check .` | Exit code 0 when every file is formatted |

| Setting in `pyproject.toml` | Contract |
|---|---|
| Target Python | 3.13 |
| Rules | At least Ruff's defaults plus import sorting |

Both commands cover `app` and `tests`.

## Acceptance criteria

- **AC1.** Given the finished branch, when `uv run ruff check .` runs in `backend`, then it reports no findings and exits with 0.
- **AC2.** Given the finished branch, when `uv run ruff format --check .` runs in `backend`, then it changes nothing and exits with 0.
- **AC3.** Given a temporary unused import, when the check command runs, then it names the file, the line and the rule, and exits with a code other than 0.
- **AC4.** Given two imports in the wrong order, when the check command runs, then it reports an import sorting finding.
- **AC5.** Given the finished branch, when all committed tests run, then they pass as before.
- **AC6.** Given the commit history, when you read it, then automatic formatting is in a commit of its own.

## Tests

- Test file: none. The commands are the test.
- Run from `backend`:

```powershell
uv run ruff check .
uv run ruff format --check .
$LASTEXITCODE
uv run pytest $(git ls-files "tests/test_*.py")
```

- For AC3 and AC4, make the mistake, run the check, then undo it. Do not commit it.
- Tests for tickets that you have not started may also produce findings. Leave those files until their ticket, or fix them there.

## Hints

- Ruff documentation: "Tutorial", "The Ruff Linter" (rule selection) and "Configuring Ruff".
- What is the difference between `ruff check --fix` and `ruff format`? Neither replaces the other.
- Read the changes with `git diff` before you commit automatic fixes.
- If you want to silence a rule, first read its page in the rule list. It explains the reason for the rule.
- `$LASTEXITCODE` in PowerShell shows the exit code of the last program. CI uses that number to decide between pass and fail.

## Learning goals

- Tell linting from formatting.
- Understand exit codes, which every CI system relies on.
- Keep mechanical changes apart from real ones, so that reviews stay readable.

## Git steps

The full routine is on the [board](../README.md#routine-for-each-ticket).

1. Start from the latest `main`:

   ```powershell
   git switch main
   git pull --ff-only
   git switch -c TINY-221-ruff
   ```

2. Work in small commits.
3. Suggested commits:
   - Add Ruff and its configuration
   - Format the code (automatic changes only)
   - Fix lint findings
   - Describe the lint commands
4. Rebase on `origin/main`, run the tests again, push, and open the pull request.
5. Pull request title: `TINY-221: Lint and format with Ruff`
