# TINY-112: GitHub repository and first pull request

| Field | Value |
|---|---|
| **ID** | TINY-112 |
| **Type** | Setup |
| **Story** | [TINY-110: Project foundation](EPIC-TINY-100-shorten-and-redirect.md#tiny-110-project-foundation) |
| **Epic** | [TINY-100: Shorten and redirect](EPIC-TINY-100-shorten-and-redirect.md) |
| **Priority** | Must |
| **Estimate** | 1 point |
| **Depends on** | [TINY-111](TINY-111-project-setup.md) |
| **Branch** | `TINY-112-github-and-first-pr` |
| **Status** | Completed |

## Summary

Put the repository on GitHub and take one small change, a root `README.md`, through the full pull request routine.

## Why it matters

Pull requests are how changes reach `main` in almost every company. Practising the routine on a harmless text file means the first code ticket is only about code.

## Scope

- An empty GitHub repository, created by you.
- The local `main` pushed to it.
- A root `README.md`: what the project is, its current phase, and links to the architecture and the ticket board.
- One pull request, reviewed by you and merged.

## Out of scope

- Automated checks ([TINY-223](../phase-02/TINY-223-ci-lint-and-test.md)).
- Protecting `main` ([TINY-225](../phase-02/TINY-225-protect-main.md)).

## Interface contract

| Item | Contract |
|---|---|
| Remote name | `origin` |
| Default branch on GitHub | `main` |
| `README.md` (root) | Links to `docs/architecture/ARCHITECTURE.md` and `docs/tickets/README.md` with relative paths |

**Decide first: public or private.** A public repository can be shown on your resume, and everyone can read it. Protecting `main` in a private repository depends on your GitHub plan, which matters in [TINY-225](../phase-02/TINY-225-protect-main.md). You can change the visibility later, but anything that was public may have been copied.

## Acceptance criteria

- **AC1.** Given the local repository, when `git remote -v` runs, then `origin` points to your GitHub repository.
- **AC2.** Given GitHub, when you open the repository page, then `main` is the default branch and shows the commits from [TINY-111](TINY-111-project-setup.md).
- **AC3.** Given the ticket branch, when you open its pull request, then the description says what changed, why, and how it was tested.
- **AC4.** Given the merged pull request, when you open the root `README.md` on GitHub, then both links work.
- **AC5.** Given the merge, when `git fetch --prune` and `git branch --all` run, then the ticket branch exists neither locally nor on GitHub.
- **AC6.** Given the merge, when `git status` runs on local `main`, then it is up to date with `origin/main` and has nothing to commit, apart from untracked tests for later tickets.

## Tests

- Test file: none. This ticket changes no application code.
- Regression check, from `backend`:

```powershell
uv run pytest tests/test_project_setup.py
```

- Manual check: AC1 to AC6.

## Hints

- Create the GitHub repository empty: no README, licence or `.gitignore`. Otherwise its history will not match yours.
- GitHub documentation: "Adding locally hosted code to GitHub" and "Creating a pull request".
- Git for Windows includes Git Credential Manager, which opens a browser to sign in. Never paste a token into a file in this repository.
- Before the first push, read `git ls-files` and look for anything that should not be public.
- GitHub offers three merge methods. This project uses "Rebase and merge", because [architecture section 22](../../architecture/ARCHITECTURE.md#22-git-workflow-and-cicd) asks for a straight history.
- Rebase and merge creates new commit IDs, so `git branch -d` may say that the branch is not merged. Confirm the merge on GitHub first, then look up `-D`.

## Learning goals

- Explain the difference between `main` and `origin/main`.
- Explain what `fetch`, `pull` and `push` each do.
- Write a pull request description that a stranger can follow.

## Git steps

The full routine is on the [board](../README.md#routine-for-each-ticket).

1. Create the empty repository on GitHub, add it as `origin`, and push `main`.
2. Create the ticket's branch: `git switch -c TINY-112-github-and-first-pr`
3. Suggested commits:
   - Add project README
4. Rebase on `origin/main`, run the tests again, push, and open the pull request.
5. Pull request title: `TINY-112: Add project README`
