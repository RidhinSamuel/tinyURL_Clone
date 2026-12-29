# TINY-142: Redirect a short link

| Field | Value |
|---|---|
| **ID** | TINY-142 |
| **Type** | Feature |
| **Story** | [TINY-140: Shorten and redirect](EPIC-TINY-100-shorten-and-redirect.md#tiny-140-shorten-and-redirect) |
| **Epic** | [TINY-100: Shorten and redirect](EPIC-TINY-100-shorten-and-redirect.md) |
| **Priority** | Must |
| **Estimate** | 3 points |
| **Depends on** | [TINY-141](TINY-141-create-link.md) |
| **Branch** | `TINY-142-redirect` |
| **Status** | To Do |

## Summary

Add `GET /{code}`. It looks up the stored code and sends the visitor to the original address, or answers 404.

## Why it matters

This completes the product: a short link that works. It is also the most used path in the whole design. [Architecture section 11.1](../../architecture/ARCHITECTURE.md#111-status-codes) explains why the answer is 302 with `no-store` and not 301.

## Scope

- The redirect endpoint.
- 404 for a code that does not exist or cannot be a code.
- Lookup by the stored `code` column.

## Out of scope

- 410 for expired or disabled links (phase 3).
- Caching, click counting and rate limits.
- HEAD requests. The architecture describes them without naming a phase, so they are listed in phase 3 of the [roadmap](../ROADMAP.md).
- Decoding the code. Do not calculate an ID from it.

## Interface contract

`GET /{code}`, in `backend/app/redirects.py`, included in `app` from `app.main`

| Situation | Status | Headers |
|---|---|---|
| Code exists | 302 | `Location`: the stored target URL. `Cache-Control: no-store`. |
| Code does not exist | 404 | No `Location` |
| Text cannot be a code | 404, not 422 | No `Location` |

- A code is one path segment of 1 to 30 letters, digits, `-` or `_` ([architecture section 7](../../architecture/ARCHITECTURE.md#7-the-finished-system)).
- `app.redirects` finds the link through the public function of `app.links`. It does not import `Link` and contains no query.
- The session comes from `get_session` through `Depends`.
- FastAPI's own pages (`/docs`, `/redoc`, `/openapi.json`) keep working.

## Acceptance criteria

- **AC1.** Given a stored link, when `GET /{code}` is sent without following redirects, then the status is 302 and `Location` is the stored `target_url`.
- **AC2.** Given the same request, when the response headers are read, then `Cache-Control` is `no-store`.
- **AC3.** Given no link with the code `zzz`, when `GET /zzz` is sent, then the status is 404 and there is no `Location` header.
- **AC4.** Given links with the codes `aB` and `Ab` and different targets, when each is requested, then each leads to its own target. `GET /AB` returns 404.
- **AC5.** Given a stored link whose `code` is not the Base62 text of its `id`, when that code is requested, then it still redirects correctly.
- **AC6.** Given text that cannot be a code, such as `favicon.ico`, 31 letters or `%00`, when it is requested, then the status is 404.
- **AC7.** Given the running application, when `/docs` and `/openapi.json` are requested, then the status is 200.
- **AC8.** Given `backend/app/redirects.py`, when its imports are read, then `app.models` is not among them.

## Tests

- Test file: `backend/tests/test_redirect.py`
- Run from `backend`, with `TEST_DATABASE_URL` set:

```powershell
uv run pytest tests/test_redirect.py -v
```

- Manual check, with the code of a link you created. `curl.exe` shows the redirect without following it:

```powershell
curl.exe -i http://localhost:8000/1
```

## Hints

- FastAPI documentation: "Path Parameters" and "Custom Response - HTML, Stream, File, others", the part about `RedirectResponse`. Check its default status code.
- A pattern on a FastAPI path parameter answers 422 when it does not match. The contract wants 404, so where should the shape be checked?
- `%00` becomes a zero byte, which PostgreSQL refuses to accept in text. Without the shape check you would see a 500.
- Routes are tried in the order in which they were added.
- SQLAlchemy documentation: "Using SELECT Statements", and how to ask for one result or nothing.
- Avoid characters outside plain ASCII when you compare `Location` by hand. The response class percent-encodes some of them.

## Learning goals

- Explain 302, 301 and `no-store` in an interview.
- Use a small public function as a boundary between modules.
- Know which errors belong to the client and which are bugs.

## Git steps

The full routine is on the [board](../README.md#routine-for-each-ticket).

1. Start from the latest `main`:

   ```powershell
   git switch main
   git pull --ff-only
   git switch -c TINY-142-redirect
   ```

2. Work in small commits.
3. Suggested commits:
   - Add redirect tests
   - Find a link by its code
   - Redirect known codes
   - Return 404 for unknown and impossible codes
4. Rebase on `origin/main`, run the tests again, push, and open the pull request.
5. Pull request title: `TINY-142: Redirect short links`
