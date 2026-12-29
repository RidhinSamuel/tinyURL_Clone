# TINY-224: CI: build the image

| Field | Value |
|---|---|
| **ID** | TINY-224 |
| **Type** | Infrastructure |
| **Story** | [TINY-220: Automatic checks](EPIC-TINY-200-compose-and-ci.md#tiny-220-automatic-checks) |
| **Epic** | [TINY-200: Compose and CI](EPIC-TINY-200-compose-and-ci.md) |
| **Priority** | Must |
| **Estimate** | 2 points |
| **Depends on** | [TINY-223](TINY-223-ci-lint-and-test.md) |
| **Branch** | `TINY-224-ci-build-image` |
| **Status** | To Do |

## Summary

Add a third CI job that builds the Docker image, so that a broken Dockerfile is found in the pull request that breaks it.

## Why it matters

Tests run the code directly, without the image. A missing file or a wrong path in the Dockerfile would therefore stay hidden until someone builds it. In phase 9 this image is what gets deployed.

## Scope

- A `build` job in the existing workflow.
- A small check that the built image can load the application.

## Out of scope

- Publishing the image to a registry (phase 9).
- Starting the whole Compose system in CI.
- Security scans and images for several processor types.

## Interface contract

File: `.github/workflows/ci.yml`, extended

| Item | Contract |
|---|---|
| Job name | `build` |
| Runs when | The same events as `lint` and `test` |
| Build context | `backend/` |
| Result | An image inside that run only. Nothing is pushed. |
| Check after the build | The image runs `python -c "import app.main"` successfully, without any environment variables |

Importing works without settings because of the rule from [TINY-111](../phase-01/TINY-111-project-setup.md): importing `app.main` has no side effects.

## Acceptance criteria

- **AC1.** Given a pull request, when CI runs, then `build` appears next to `lint` and `test` and passes.
- **AC2.** Given a merge to `main`, when CI runs, then `build` runs there too.
- **AC3.** Given the `build` log, when it is read, then it shows the image being built from `backend/Dockerfile` and the import check passing.
- **AC4.** Given a temporary commit that copies a file that does not exist, when CI runs, then `build` fails and `lint` and `test` still pass. Undo it afterwards.
- **AC5.** Given a temporary commit that leaves the `app` folder out of the image, when CI runs, then `build` fails at the import check. Undo it afterwards.
- **AC6.** Given the workflow file, when it is read, then there is no registry login, no push, and no permission beyond reading contents.

## Tests

- Test file: none. The existing `backend/tests/test_dockerfile.py` must still pass.
- Run the same check locally, from the root:

```powershell
docker build -t tinyurl-app:ci backend
docker run --rm tinyurl-app:ci python -c "import app.main"
$LASTEXITCODE
```

- Manual check: AC1 to AC5 on the pull request.

## Hints

- GitHub's Ubuntu machines already have Docker installed. A plain `docker build` is enough here.
- Docker documentation: "GitHub Actions" explains ready-made actions and caching. Decide whether the extra parts are worth it for a small image.
- Should `build` wait for `test`, or run at the same time? Look up `needs`, and compare the feedback you get in AC4.
- If `python` is not found in the container, check where the Dockerfile puts the virtual environment and whether `PATH` includes it.
- Drop the two temporary commits before you merge. An interactive rebase can do that.

## Learning goals

- Explain what a "build" check finds that tests do not.
- Choose between parallel and sequential jobs.
- Remove practice commits from a branch before merging.

## Git steps

The full routine is on the [board](../README.md#routine-for-each-ticket).

1. Start from the latest `main`:

   ```powershell
   git switch main
   git pull --ff-only
   git switch -c TINY-224-ci-build-image
   ```

2. Work in small commits.
3. Suggested commits:
   - Build the image in CI
   - Check that the image can load the application
4. Rebase on `origin/main`, run the tests again, push, and open the pull request.
5. Pull request title: `TINY-224: Build the image in CI`
