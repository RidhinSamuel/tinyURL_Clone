# TINY-231: Phase 2 demonstration and tag

| Field | Value |
|---|---|
| **ID** | TINY-231 |
| **Type** | Demo |
| **Story** | [TINY-230: Phase demonstration](EPIC-TINY-200-compose-and-ci.md#tiny-230-phase-demonstration) |
| **Epic** | [TINY-200: Compose and CI](EPIC-TINY-200-compose-and-ci.md) |
| **Priority** | Must |
| **Estimate** | 1 point |
| **Depends on** | [TINY-214](TINY-214-container-logs.md), [TINY-222](TINY-222-database-fixture.md), [TINY-225](TINY-225-protect-main.md) |
| **Branch** | `TINY-231-phase-2-demo` |
| **Status** | To Do |

## Summary

Show that phase 2 works from an empty folder, record the result, and tag it `phase-2`.

## Why it matters

"One command starts everything" is only true if it works without your existing files. A fresh clone is the closest thing to another person's computer. This is also a good moment to look back before the features of phase 3.

## Scope

- A demonstration from a fresh clone.
- The root `README.md` updated: phase 2, one-command start, CI status badge.
- The Git tag `phase-2`.
- Phase 3 decisions read and answered.

## Out of scope

- New application code or infrastructure. Fix problems on their own branch.
- Writing phase 3 tickets. That happens after this ticket.

## Interface contract

| Item | Contract |
|---|---|
| Tag | `phase-2`, annotated, on the merge result in `main` |
| Fresh clone | In a folder outside this repository |
| Start command | `docker compose -f infra/compose/compose.yaml up --build --wait` |
| `README.md` (root) | Its steps are enough. Nothing has to be known beforehand. |

## Acceptance criteria

- **AC1.** Given a fresh clone and a `.env` copied from `.env.example`, when the start command runs, then both containers become healthy.
- **AC2.** Given that system, when you create a link from `/docs` and open it, then you land on the original page.
- **AC3.** Given that system, when `docker stats --no-stream` runs, then both containers are below their limits of 128 MB and 256 MB. The measured values are in the pull request.
- **AC4.** Given GitHub, when you open the "Actions" tab, then the last run on `main` is green for `lint`, `test` and `build`.
- **AC5.** Given the pull request description, when it is read, then it links to the blocked demonstration from [TINY-225](TINY-225-protect-main.md), or to the red check if the fallback was used.
- **AC6.** Given the merged pull request, when `git ls-remote --tags origin` runs, then `phase-1` and `phase-2` are listed.
- **AC7.** Given the [roadmap](../ROADMAP.md), when you read the phase 3 decisions, then your answers are written in the pull request.

## Tests

- Test file: none. All committed tests must pass:

```powershell
uv run pytest $(git ls-files "tests/test_*.py")
```

- Manual check: AC1 to AC7. Stop your normal containers first, because the fresh clone needs the same ports:

```powershell
docker compose -f infra/compose/compose.yaml down
```

## Hints

- Both clones may share one volume, because Compose names a project after the folder of its file by default. Look up `docker compose -p` and use a separate project name for the clone. Otherwise your old data hides a problem, or the passwords do not match.
- Remove only the demonstration's volume at the end. Check the project name twice before you use `down -v`.
- GitHub documentation: "Adding a workflow status badge".
- Look back at your estimates. Which tickets took more effort than their points suggested, and why?

## Learning goals

- Test documentation by following it literally.
- Present a finished piece of work with evidence.
- Use what you learned to plan the next phase.

## Git steps

The full routine is on the [board](../README.md#routine-for-each-ticket).

1. Start from the latest `main`:

   ```powershell
   git switch main
   git pull --ff-only
   git switch -c TINY-231-phase-2-demo
   ```

2. Work in small commits.
3. Suggested commits:
   - Update README for phase 2
4. Rebase on `origin/main`, run the tests again, push, and open the pull request.
5. Pull request title: `TINY-231: Finish phase 2`
6. After merging, update `main`, create the annotated tag `phase-2` there, and push the tag.
