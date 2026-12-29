# TINY-222: Write a database fixture by hand

| Field | Value |
|---|---|
| **ID** | TINY-222 |
| **Type** | Practice |
| **Story** | [TINY-220: Automatic checks](EPIC-TINY-200-compose-and-ci.md#tiny-220-automatic-checks) |
| **Epic** | [TINY-200: Compose and CI](EPIC-TINY-200-compose-and-ci.md) |
| **Priority** | Should |
| **Estimate** | 2 points |
| **Depends on** | [TINY-151](../phase-01/TINY-151-phase-1-demo.md) |
| **Branch** | `TINY-222-database-fixture` |
| **Status** | To Do |

## Summary

Write a pytest fixture that puts a ready-made link into the test database, and use it in two tests of your own.

## Why it matters

So far you made prepared tests pass. Now you write the test side yourself. Fixtures with a real database are a phase 2 learning goal ([architecture section 3](../../architecture/ARCHITECTURE.md#3-build-phases)), and you will need them for every feature from phase 3 on.

**This ticket is different:** you write the test file. Nobody prepares it for you.

## Scope

- One fixture that stores a link and hands it to the test.
- Two tests that use it.
- Clean separation between tests: nothing is left behind.

## Out of scope

- Changes to `backend/app/`.
- Replacing the shared fixtures in `backend/tests/conftest.py`. Read them and build on them.
- Factories, fake data libraries and mocks.

## Interface contract

File: `backend/tests/test_stored_link_fixture.py`, written by you

| Name | Contract |
|---|---|
| `stored_link` | Async fixture. Gives the test one saved `Link` with a known code and target URL. |
| First test | Requests the link's code and expects 302 with its target URL |
| Second test | Creates another link through the API and expects a code different from `stored_link.code` |

The fixture stores its link directly in the database, not through the API. If creating is broken, the first test should still tell you whether redirecting works.

## Acceptance criteria

- **AC1.** Given the test database, when the file is run, then both tests pass.
- **AC2.** Given the file, when it is run twice in a row, then it passes both times.
- **AC3.** Given the file, when each test is run alone, then each passes.
- **AC4.** Given the finished run, when the tables in `tinyurl_test` are read, then the link from the fixture is gone. The shared cleanup also removes the table, so `psql` reports that `links` does not exist.
- **AC5.** Given that you temporarily change the redirect status in the application, when the file is run, then the first test fails with a message that shows expected and actual status. Undo the change afterwards.
- **AC6.** Given `TEST_DATABASE_URL` points to a database whose name does not end in `_test`, when the file is run, then it stops before it changes any data.

## Tests

- Test file: `backend/tests/test_stored_link_fixture.py`, written by you.
- Run from `backend`, with `TEST_DATABASE_URL` set:

```powershell
uv run pytest tests/test_stored_link_fixture.py -v
uv run pytest tests/test_stored_link_fixture.py --setup-show
```

- Manual check: for AC4, use `docker compose exec` and `psql` on the test database. For AC6, use the name of a database that does not exist, never a real one.

## Hints

- pytest documentation: "How to use fixtures", the parts about requesting other fixtures, scope, and teardown with `yield`.
- pytest-asyncio documentation: how to declare an async fixture and mark an async test. This project uses its strict mode, so both must be marked.
- `--setup-show` prints when each fixture starts and ends. Use it to understand the shared fixtures.
- Pick a code that the sequence will not produce soon. Which characters are allowed in a code but never appear in Base62?
- Does the application see data that your fixture has not committed? Think about separate connections.
- Arrange, act, assert: one empty line between the three parts makes a test easy to read.

## Learning goals

- Write a fixture with setup and cleanup.
- Keep tests independent of each other and of their order.
- Make a test fail on purpose, to prove that it can.

## Git steps

The full routine is on the [board](../README.md#routine-for-each-ticket).

1. Start from the latest `main`:

   ```powershell
   git switch main
   git pull --ff-only
   git switch -c TINY-222-database-fixture
   ```

2. Work in small commits.
3. Suggested commits:
   - Add stored link fixture
   - Test a redirect with the stored link
   - Test that a new link gets a different code
4. Rebase on `origin/main`, run the tests again, push, and open the pull request.
5. Pull request title: `TINY-222: Add stored link fixture`
