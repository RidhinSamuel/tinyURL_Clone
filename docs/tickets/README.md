# Ticket board

This folder is the project's board. Each ticket is a Markdown file, so the plan and its history live next to the code.

- What the system is and why: [architecture](../architecture/ARCHITECTURE.md). It is approved, and it wins if a ticket disagrees with it.
- What comes later: [roadmap](ROADMAP.md).

**Start with [TINY-111](phase-01/TINY-111-project-setup.md).**

## Board: phases 1 and 2

| ID | Title | Story | Estimate | Depends on | Status |
| --- | --- | --- | --- | --- | --- |
| [TINY-111](phase-01/TINY-111-project-setup.md) | Repository, Python 3.13 and the first test | TINY-110 Project foundation | 2 | None | Completed |
| [TINY-112](phase-01/TINY-112-github-and-first-pr.md) | GitHub repository and first pull request | TINY-110 Project foundation | 1 | TINY-111 | Completed |
| [TINY-113](phase-01/TINY-113-rebase-practice.md) | Practise a rebase conflict (optional) | TINY-110 Project foundation | 1 | TINY-112 | To Do |
| [TINY-121](phase-01/TINY-121-base62-encoder.md) | Base62 encoder | TINY-120 Safe input and unique codes | 2 | TINY-112 | Completed |
| [TINY-122](phase-01/TINY-122-url-validation.md) | Target URL validation | TINY-120 Safe input and unique codes | 3 | TINY-112 | Completed |
| [TINY-131](phase-01/TINY-131-settings.md) | Settings from environment variables | TINY-130 Storage | 2 | TINY-112 | Completed |
| [TINY-132](phase-01/TINY-132-database-session.md) | PostgreSQL container and database session | TINY-130 Storage | 3 | TINY-131 | To Do |
| [TINY-133](phase-01/TINY-133-link-model.md) | Link model and table creation | TINY-130 Storage | 3 | TINY-132 | To Do |
| [TINY-141](phase-01/TINY-141-create-link.md) | Create a link | TINY-140 Shorten and redirect | 5 | TINY-121, TINY-122, TINY-133 | To Do |
| [TINY-142](phase-01/TINY-142-redirect.md) | Redirect a short link | TINY-140 Shorten and redirect | 3 | TINY-141 | To Do |
| [TINY-151](phase-01/TINY-151-phase-1-demo.md) | Phase 1 demonstration and tag | TINY-150 Phase demonstration | 2 | TINY-142 | To Do |
| [TINY-211](phase-02/TINY-211-health-check.md) | Health check endpoint | TINY-210 Run it anywhere | 1 | TINY-151 | To Do |
| [TINY-212](phase-02/TINY-212-dockerfile.md) | Docker image for the backend | TINY-210 Run it anywhere | 3 | TINY-211 | To Do |
| [TINY-213](phase-02/TINY-213-compose.md) | Start everything with Compose | TINY-210 Run it anywhere | 5 | TINY-212 | To Do |
| [TINY-214](phase-02/TINY-214-container-logs.md) | Read container logs during a failure | TINY-210 Run it anywhere | 1 | TINY-213 | To Do |
| [TINY-221](phase-02/TINY-221-ruff.md) | Lint and format with Ruff | TINY-220 Automatic checks | 2 | TINY-151 | To Do |
| [TINY-222](phase-02/TINY-222-database-fixture.md) | Write a database fixture by hand | TINY-220 Automatic checks | 2 | TINY-151 | To Do |
| [TINY-223](phase-02/TINY-223-ci-lint-and-test.md) | CI: lint and tests | TINY-220 Automatic checks | 5 | TINY-213, TINY-221 | To Do |
| [TINY-224](phase-02/TINY-224-ci-build-image.md) | CI: build the image | TINY-220 Automatic checks | 2 | TINY-223 | To Do |
| [TINY-225](phase-02/TINY-225-protect-main.md) | Protect main and prove it | TINY-220 Automatic checks | 2 | TINY-224 | To Do |
| [TINY-231](phase-02/TINY-231-phase-2-demo.md) | Phase 2 demonstration and tag | TINY-230 Phase demonstration | 1 | TINY-214, TINY-222, TINY-225 | To Do |

[TINY-113](phase-01/TINY-113-rebase-practice.md) is optional and blocks nothing. Phase 1 totals 27 points and phase 2 totals 24.

After [TINY-112](phase-01/TINY-112-github-and-first-pr.md), the tickets [TINY-121](phase-01/TINY-121-base62-encoder.md), [TINY-122](phase-01/TINY-122-url-validation.md) and [TINY-131](phase-01/TINY-131-settings.md) do not depend on each other. Take them in any order.

## How work is organised

| Level | Meaning | Example |
|---|---|---|
| Epic | One phase of the architecture | [TINY-100](phase-01/EPIC-TINY-100-shorten-and-redirect.md) |
| Story | Something a person can do or rely on afterwards | TINY-120, described inside its epic |
| Ticket | One piece of work on one branch | [TINY-121](phase-01/TINY-121-base62-encoder.md) |

**IDs.** The first digits are the phase, the next digit is the story, and the last digit is the ticket. TINY-213 is phase 2, story 1, ticket 3. Phase 10 uses four digits: TINY-1011 is phase 10, story 1, ticket 1. An ID never changes and is never reused.

**File names** are the ID and a short title, for example `TINY-121-base62-encoder.md`. The branch has the same name without `.md`.

## Statuses

| Status | Meaning |
|---|---|
| To Do | Not started |
| In Progress | Its branch exists. Have only one ticket in progress at a time. |
| Blocked | Cannot continue. Write the reason under the ticket's header table. |
| In Review | The pull request is open and you are reviewing it |
| Done | Meets the Definition of Done |

The status is in two places: the ticket's header table and the board above. Change both in the ticket's own branch. Set Done in the last commit before you merge.

## Estimates

Story points compare tickets with each other. They are not hours.

| Points | Meaning |
|---|---|
| 1 | Small and familiar |
| 2 | Small, with one new idea |
| 3 | Several parts, or one harder idea |
| 5 | Several parts and new ideas. The largest size allowed. |

If a ticket feels larger than 5, split it before you start. If you are still working on it after two sittings, stop and ask what makes it bigger than expected.

## Definition of Ready

Start a ticket only when:

- every ticket in "Depends on" is Done,
- you can explain the Summary in your own words,
- its test file exists, if the ticket names one,
- its interface contract leaves no question open, and
- no open decision in the architecture blocks it.

## Definition of Done

A ticket is Done when:

- every acceptance criterion is met, including the manual ones,
- the ticket's tests and all earlier tests pass,
- you wrote the application code yourself and can explain every line,
- the pull request is reviewed by you and merged, and its branch is deleted,
- documentation that changed is updated,
- no password, token or `.env` file is in Git, and
- from phase 2 on, Ruff and CI pass as soon as they exist.

## Routine for each ticket

The full rules are in [architecture section 22](../architecture/ARCHITECTURE.md#22-git-workflow-and-cicd). In short:

1. **Prepare.** Update `main` and create the ticket's branch. Set the status to In Progress.
2. **Red.** Run the ticket's tests and see them fail. Read the message and check that it fails for the reason you expect.
3. **Green.** Write the least code that makes one test pass. Commit.
4. **Refactor.** Improve names and structure while the tests stay green. Commit.
5. Repeat steps 2 to 4 for the next test or criterion.
6. **Rebase** on the latest `main`, then run the tests again.
7. **Pull request.** Say what changed, why, and how you tested it. Read your own changes there line by line.
8. **Merge** with "Rebase and merge", delete the branch, and update `main`.

[TINY-111](phase-01/TINY-111-project-setup.md) has no pull request, because GitHub arrives in [TINY-112](phase-01/TINY-112-github-and-first-pr.md). From [TINY-223](phase-02/TINY-223-ci-lint-and-test.md) on, CI runs the checks too.

**When you are stuck:** read the error from the bottom up, write down what you expected and what happened, and try the smallest example. Then use the Hints. If you ask for help, ask for a hint and not for the solution.

## Testing notes

- **Location.** All tests are in `backend/tests/`. Run them from `backend`.
- **Tests for later tickets** may already be on your disk. They fail until you build what they test. Commit a test file only on its own ticket's branch, and name the paths when you use `git add`.
- **All tests you have committed** can be run with this command:

```powershell
uv run pytest $(git ls-files "tests/test_*.py")
```

- **Database tests** need PostgreSQL and the variable `TEST_DATABASE_URL`. Its database name must end in `_test`, because tests delete data. Without the variable, database tests fail with a clear message. They are not skipped, because a skipped test looks like success.
- **Changing a test.** If you think a prepared test is wrong, compare it with the acceptance criterion. If they disagree, fix the test in its own commit and say why. Never change a test only to make it pass.
