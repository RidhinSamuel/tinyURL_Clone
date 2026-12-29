# TINY-151: Phase 1 demonstration and tag

| Field | Value |
|---|---|
| **ID** | TINY-151 |
| **Type** | Demo |
| **Story** | [TINY-150: Phase demonstration](EPIC-TINY-100-shorten-and-redirect.md#tiny-150-phase-demonstration) |
| **Epic** | [TINY-100: Shorten and redirect](EPIC-TINY-100-shorten-and-redirect.md) |
| **Priority** | Must |
| **Estimate** | 2 points |
| **Depends on** | [TINY-142](TINY-142-redirect.md) |
| **Branch** | `TINY-151-phase-1-demo` |
| **Status** | To Do |

## Summary

Prove that phase 1 works from start to finish, study the traffic in Chrome DevTools, and tag the result `phase-1`.

## Why it matters

Passing tests show that parts work. A demonstration shows that the product works. Reading requests in the Network tab is also the start of the frontend debugging skills you asked for. No new application code is expected here.

## Scope

- The end-to-end test.
- Both phase 1 DevTools exercises from [architecture section 25](../../architecture/ARCHITECTURE.md#25-devtools-practice).
- The root `README.md` updated with how to run and test the project.
- The Git tag `phase-1`.

## Out of scope

- New features. If something is broken, fix it on its own branch first.
- Deploying. Phase 1 must stay on your own machine, because anyone who can reach it can create and read links ([architecture section 3](../../architecture/ARCHITECTURE.md#3-build-phases)).

## Interface contract

| Item | Contract |
|---|---|
| Tag | `phase-1`, annotated, on the merge result in `main` |
| `README.md` (root) | A new reader can start PostgreSQL, set both variables, run the application and run the tests |
| Pull request description | Contains the DevTools notes below |

Notes to record for the POST and for the redirect: method, address, status, the request body (POST only), the response body (POST only), and the headers `Location` and `Cache-Control` (redirect only).

## Acceptance criteria

- **AC1.** Given the running application, when a link is created and its `short_url` is requested, then the answer is 302 to the original URL. The end-to-end test does this.
- **AC2.** Given `http://localhost:8000/docs` in Chrome, when you create a link and open its `short_url`, then you land on the original page.
- **AC3.** Given the Network tab with "Preserve log" on, when you repeat AC2, then your notes contain every item listed above.
- **AC4.** Given the same short URL is opened twice, when you read the Uvicorn output, then it shows two GET requests for that code.
- **AC5.** Given a new terminal and only the root `README.md`, when you follow its steps, then the application starts and all phase 1 tests pass.
- **AC6.** Given the merged pull request, when `git ls-remote --tags origin` runs, then `phase-1` is listed.

## Tests

- Test file: `backend/tests/test_end_to_end.py`. It should pass at the first run. If it does not, an earlier ticket has a gap.
- Run from `backend`, with `TEST_DATABASE_URL` set. The second command runs every test you have committed:

```powershell
uv run pytest tests/test_end_to_end.py -v
uv run pytest $(git ls-files "tests/test_*.py")
```

- Manual check: AC2 to AC6.

## Hints

- Chrome DevTools documentation: "Inspect network activity" and the "Network features reference".
- Without "Preserve log", the redirect disappears from the list when the page changes.
- The 302 and the final page are two separate requests. Click the first one to see `Location`.
- Try the same link with "Disable cache" on and off. Does the number of requests to your server change?
- Pro Git book, chapter 2: "Tagging". Compare annotated and lightweight tags. A normal `git push` does not send tags.
- Never put your real database password into `README.md`. Show the shape of the address instead.

## Learning goals

- Read a request and its response in DevTools.
- Explain how the browser behaves after a 302 with `no-store`.
- Mark a release with an annotated tag.

## Git steps

The full routine is on the [board](../README.md#routine-for-each-ticket).

1. Start from the latest `main`:

   ```powershell
   git switch main
   git pull --ff-only
   git switch -c TINY-151-phase-1-demo
   ```

2. Work in small commits.
3. Suggested commits:
   - Add end-to-end test
   - Describe how to run and test the project
4. Rebase on `origin/main`, run the tests again, push, and open the pull request.
5. Pull request title: `TINY-151: Finish phase 1`
6. After merging, update `main`, create the annotated tag `phase-1` there, and push the tag.
