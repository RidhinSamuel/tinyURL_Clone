# TINY-113: Practise a rebase conflict (optional)

| Field | Value |
|---|---|
| **ID** | TINY-113 |
| **Type** | Practice |
| **Story** | [TINY-110: Project foundation](EPIC-TINY-100-shorten-and-redirect.md#tiny-110-project-foundation) |
| **Epic** | [TINY-100: Shorten and redirect](EPIC-TINY-100-shorten-and-redirect.md) |
| **Priority** | Could |
| **Estimate** | 1 point |
| **Depends on** | [TINY-112](TINY-112-github-and-first-pr.md) |
| **Branch** | `TINY-113-rebase-practice-a` and `TINY-113-rebase-practice-b` |
| **Status** | To Do |

## Summary

**Optional.** Change the same line on two branches, merge the first, and resolve the conflict while rebasing the second. Nothing later depends on this ticket.

## Why it matters

Conflicts are normal, but the first one is unpleasant when it blocks real work. Here the file is one line of text, so all your attention can go to Git. [Architecture section 22](../../architecture/ARCHITECTURE.md#22-git-workflow-and-cicd) recommends planning this.

## Scope

- One line in `backend/README.md` that reads `Project status: phase 1`.
- Two branches from the same commit on `main`, each changing that line differently.
- Two pull requests. The second needs a rebase and a resolved conflict.
- One rebase that you abort on purpose.

## Out of scope

- Application code.
- Rebasing `main` or any branch that someone else uses.

## Interface contract

| Item | Contract |
|---|---|
| Shared file | `backend/README.md` |
| Branch A | `TINY-113-rebase-practice-a`, changes the line to mention shortening |
| Branch B | `TINY-113-rebase-practice-b`, changes the same line to mention redirecting |
| Final line | Mentions both |

## Acceptance criteria

- **AC1.** Given both branches, when `git merge-base` runs on them before either is merged, then it prints the commit that `main` pointed to when you created them.
- **AC2.** Given that branch A is merged, when you rebase branch B on the updated `main`, then Git stops and reports a conflict in `backend/README.md`.
- **AC3.** Given that conflict, when you run `git rebase --abort`, then `git status` is clean and `git log` shows branch B as it was before.
- **AC4.** Given a second rebase, when you resolve the conflict and continue, then the line mentions both changes and the file has no conflict markers.
- **AC5.** Given that branch B was pushed before the rebase, when you push it again, then you use `--force-with-lease` and never `--force`.
- **AC6.** Given that both pull requests are merged, when `git log --oneline --graph main` runs, then history is a straight line.

## Tests

- Test file: none.
- Check for leftover markers, from the root. No output means none are left:

```powershell
git grep -n -E "^(<<<<<<<|=======|>>>>>>>)" -- backend/README.md
```

- Manual check: AC1 to AC6.

## Hints

- Put the starting line on `main` first, through its own small pull request or together with an earlier ticket. Both branches need it in their common history.
- Push branch B and open its pull request before you merge A. GitHub will then show you the conflict too.
- During a rebase, "ours" and "theirs" mean the opposite of what most people expect. Read about this in the `git rebase` manual.
- `git status` tells you the next command at every step of a rebase.
- Pro Git book, chapter 3: "Basic Branching and Merging" and "Rebasing".
- `git reflog` lists where your branch pointed earlier. It is the safety net if something looks lost.

## Learning goals

- Read conflict markers without guessing.
- Explain why rebasing changes commit IDs.
- Explain how `--force-with-lease` is safer than `--force`.

## Git steps

The full routine is on the [board](../README.md#routine-for-each-ticket).

1. Update `main`, then create both branches from it:

   ```powershell
   git switch main
   git pull --ff-only
   git branch TINY-113-rebase-practice-a
   git branch TINY-113-rebase-practice-b
   ```

2. Commit and push on each branch, and open both pull requests.
3. Suggested commits:
   - Branch A: Mention shortening in project status
   - Branch B: Mention redirecting in project status
4. Merge A first. Then rebase B, resolve the conflict, and push it with `--force-with-lease`.
5. Pull request titles: `TINY-113: Mention shortening in project status` and `TINY-113: Mention redirecting in project status`
