# TINY-141: Create a link

| Field | Value |
|---|---|
| **ID** | TINY-141 |
| **Type** | Feature |
| **Story** | [TINY-140: Shorten and redirect](EPIC-TINY-100-shorten-and-redirect.md#tiny-140-shorten-and-redirect) |
| **Epic** | [TINY-100: Shorten and redirect](EPIC-TINY-100-shorten-and-redirect.md) |
| **Priority** | Must |
| **Estimate** | 5 points |
| **Depends on** | [TINY-121](TINY-121-base62-encoder.md), [TINY-122](TINY-122-url-validation.md), [TINY-133](TINY-133-link-model.md) |
| **Branch** | `TINY-141-create-link` |
| **Status** | To Do |

## Summary

Add `POST /api/v1/links`. It checks the target URL, makes a code from the next sequence number, stores the link and returns it.

## Why it matters

This is the first feature a person can use, and the first place where the encoder, the validation, the settings and the database work together. It also introduces transactions: the client may be told "created" only after the link is really saved.

## Scope

- The endpoint, its request body and its response body.
- Code generation: take the next number, encode it, and store both in one row.
- 422 for invalid input.

## Out of scope

- Redirecting ([TINY-142](TINY-142-redirect.md)).
- Aliases, expiry, accounts and retries after conflicts.
- A custom error format. FastAPI's default errors are fine until phase 3.
- Returning an existing link for a repeated URL. Two requests create two links ([architecture section 4](../../architecture/ARCHITECTURE.md#4-decisions), decision 12).

## Interface contract

`POST /api/v1/links`, in `backend/app/links.py`, included in `app` from `app.main`

```json
{"target_url": "https://example.com/some/long/path?x=1"}
```

201 Created:

```json
{
  "code": "1",
  "short_url": "http://localhost:8000/1",
  "target_url": "https://example.com/some/long/path?x=1",
  "created_at": "2026-12-28T10:15:30.123456Z"
}
```

| Rule | Contract |
|---|---|
| `code` | `Base62Encoder().encode(id)` of the stored row |
| `short_url` | `base_url`, one slash, then the code. It is never built from the request's `Host` header. |
| `target_url` | Exactly the text that was sent |
| 422 | The body has FastAPI's `detail` key. Its inner format is not fixed. |
| Dependencies | The session comes from `get_session`, the settings from `get_settings`, both through FastAPI's `Depends` |

`app.links` also offers a public function to create a link, and later one to find a link. Other modules use those functions and never query the table ([architecture section 5](../../architecture/ARCHITECTURE.md#5-monolith-and-microservices)). Tests do not import them, so you choose their names.

## Acceptance criteria

- **AC1.** Given a valid URL, when it is posted, then the status is 201 and the body has exactly `code`, `short_url`, `target_url` and `created_at`.
- **AC2.** Given a created link, when its row is read from the database, then the row's `code` equals the Base62 text of its `id`, and `code`, `target_url` and `created_at` match the response.
- **AC3.** Given `BASE_URL` with or without a final slash, when a link is created, then `short_url` has exactly one slash between the address and the code.
- **AC4.** Given the same URL is posted twice, when the responses are compared, then the codes differ and two rows exist.
- **AC5.** Given a URL that breaks any rule in [TINY-122](TINY-122-url-validation.md), when it is posted, then the status is 422 and no row is stored.
- **AC6.** Given a body without `target_url`, with a `target_url` that is not text, or that is not valid JSON, when it is posted, then the status is 422.
- **AC7.** Given 10 valid requests at the same time, when all have finished, then all return 201 with 10 different codes.
- **AC8.** Given a 201 response, when a separate database connection looks up the code straight away, then the row is there.
- **AC9.** Given a GET request to `/api/v1/links`, when it is sent, then the status is 405 and no row is stored.

## Tests

- Test file: `backend/tests/test_create_link.py`
- Run from `backend`, with `TEST_DATABASE_URL` set:

```powershell
uv run pytest tests/test_create_link.py -v
```

- Manual check: start the application and create a link from `http://localhost:8000/docs`, or:

```powershell
Invoke-RestMethod -Method Post -Uri http://localhost:8000/api/v1/links -ContentType "application/json" -Body '{"target_url": "https://example.com"}'
```

## Hints

- The code depends on the number, so you need the number before you insert. PostgreSQL has functions for sequences. Look up `nextval`.
- FastAPI documentation: "Request Body", "Response Model", "Response Status Code", "Handling Errors" and "Bigger Applications".
- Pydantic's URL types may change the text, for example by adding a slash. Which type keeps it as sent?
- SQLAlchemy documentation: "Transactions and Connection Management". A transaction can be a context manager that commits on success and rolls back on an error.
- Gaps in the numbering after a failed insert are normal and harmless.

## Learning goals

- Follow one request through several modules.
- Use a transaction as a context manager.
- Know why creating uses POST and why the answer is 201.

## Git steps

The full routine is on the [board](../README.md#routine-for-each-ticket).

1. Start from the latest `main`:

   ```powershell
   git switch main
   git pull --ff-only
   git switch -c TINY-141-create-link
   ```

2. Work in small commits.
3. Suggested commits:
   - Add create link tests
   - Store a link with a generated code
   - Add the create endpoint
   - Return 422 for invalid targets
   - Tidy the links module
4. Rebase on `origin/main`, run the tests again, push, and open the pull request.
5. Pull request title: `TINY-141: Create short links`
