# TINY-225: Protect main and prove it

| Field | Value |
|---|---|
| **ID** | TINY-225 |
| **Type** | Infrastructure |
| **Story** | [TINY-220: Automatic checks](EPIC-TINY-200-compose-and-ci.md#tiny-220-automatic-checks) |
| **Epic** | [TINY-200: Compose and CI](EPIC-TINY-200-compose-and-ci.md) |
| **Priority** | Must |
| **Estimate** | 2 points |
| **Depends on** | [TINY-224](TINY-224-ci-build-image.md) |
| **Branch** | `TINY-225-protect-main` |
| **Status** | To Do |

## Summary

Set `main` to refuse direct pushes and failing pull requests, then prove it with a pull request that fails on purpose.

## Why it matters

CI only reports. Without protection you can still merge a red pull request by accident. The blocked pull request is the second half of the phase 2 demonstration in [architecture section 3](../../architecture/ARCHITECTURE.md#3-build-phases).

## Scope

- A protection rule for `main` on GitHub.
- One deliberately failing pull request, closed without merging.
- A short "How changes reach main" section in the root `README.md`.

## Out of scope

- Required approvals. You work alone, and GitHub does not let you approve your own pull request, so you could never merge.
- Automatic merging and deployment.

## Interface contract

| Setting for `main` | Value |
|---|---|
| Changes only through a pull request | Yes, with 0 required approvals |
| Required checks | `lint`, `test` and `build` |
| Branch must be up to date before merging | Yes |
| Force pushes and deletion | Blocked |
| Exceptions for administrators | None |

**This depends on your GitHub plan.** Protection may not be available for a private repository on a free plan. Check the current documentation. If it is not available, you can make the repository public or pay for a plan. Otherwise, use the fallback in AC6. This is your decision, because a public repository can be read by everyone.

Demonstration branch: `TINY-225-demo-failing-test`. It is never merged.

## Acceptance criteria

- **AC1.** Given the rule, when you push a commit straight to `main`, then GitHub rejects it.
- **AC2.** Given the demonstration branch with one failing test, when its pull request is opened, then `test` is red and merging is blocked, also for you.
- **AC3.** Given that pull request, when you open the failed check, then the log shows the test's name with expected and actual values. A link or screenshot is in this ticket's pull request.
- **AC4.** Given that the demonstration is recorded, when you finish, then the pull request is closed without merging and its branch is deleted.
- **AC5.** Given the ticket's own pull request with all checks green, when you merge it, then GitHub allows it.
- **AC6.** Given that your plan does not offer protection, when you finish, then the root `README.md` says so and states the rule you follow by hand: never push to `main`, never merge on red. AC2 then requires only the red check, and AC1 does not apply.

## Tests

- Test file: none. Do not keep the failing test.
- Check for AC1, from any branch with a new commit. Run it only after the rule is active, because without the rule this push succeeds:

```powershell
git push origin HEAD:main
```

- Manual check: AC2 to AC5 on GitHub.

## Hints

- GitHub documentation: "About protected branches" and "About rulesets". They are two ways to reach the same goal. Choose one.
- GitHub can only offer a check as required after it has run at least once.
- The simplest failing test compares two values that differ. Give it a name that explains the demonstration.
- "Up to date before merging" means that a second pull request must be rebased after the first is merged. That is the routine from [architecture section 22](../../architecture/ARCHITECTURE.md#22-git-workflow-and-cicd).

## Learning goals

- Explain the difference between a check that reports and one that blocks.
- Read a CI failure from the red cross down to the assertion.
- Know which settings live on GitHub and not in your repository.

## Git steps

The full routine is on the [board](../README.md#routine-for-each-ticket).

1. Start from the latest `main`:

   ```powershell
   git switch main
   git pull --ff-only
   git switch -c TINY-225-protect-main
   ```

2. Work in small commits.
3. Suggested commits:
   - Describe how changes reach main
4. Rebase on `origin/main`, run the tests again, push, and open the pull request.
5. Pull request title: `TINY-225: Protect main`
6. The demonstration uses its own branch, `TINY-225-demo-failing-test`. Close that pull request without merging.
