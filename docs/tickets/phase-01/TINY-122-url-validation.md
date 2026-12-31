# TINY-122: Target URL validation

| Field | Value |
|---|---|
| **ID** | TINY-122 |
| **Type** | Feature |
| **Story** | [TINY-120: Safe input and unique codes](EPIC-TINY-100-shorten-and-redirect.md#tiny-120-safe-input-and-unique-codes) |
| **Epic** | [TINY-100: Shorten and redirect](EPIC-TINY-100-shorten-and-redirect.md) |
| **Priority** | Must |
| **Estimate** | 3 points |
| **Depends on** | [TINY-112](TINY-112-github-and-first-pr.md) |
| **Branch** | `TINY-122-url-validation` |
| **Status** | Completed |

## Summary

Write one function that accepts a target URL or refuses it with a clear error. The rules are the phase 1 rules in [architecture section 16.2](../../architecture/ARCHITECTURE.md#162-links).

## Why it matters

A shortener sends visitors wherever a stored link points. Without checks, a link could run code in a browser (`javascript:`), hide a password, or point back to the shortener and loop forever. Keeping the rules in one function without a database makes them easy to test and hard to forget.

## Scope

- The function `validate_target_url` and the exception `InvalidTargetUrl`.
- Checks for scheme, host, length, control characters, credentials and our own domain.

## Out of scope

- Fetching the URL or checking that the page exists. The server never contacts the target.
- Lists of unsafe sites, aliases and reserved words.
- Changing the URL. No trimming, lowercasing or added slashes.
- Turning the error into an HTTP response ([TINY-141](TINY-141-create-link.md)).

## Interface contract

File: `backend/app/services/url_validation.py`

| Name | Signature | Behaviour |
|---|---|---|
| `InvalidTargetUrl` | Subclass of `ValueError` | Its message says which rule failed |
| `validate_target_url` | `validate_target_url(url: str, base_url: str) -> str` | Returns `url` exactly as given, or raises `InvalidTargetUrl` |

- `base_url` is the shortener's public address, for example `http://localhost:8000`.
- **Own domain** compares host names only and ignores ports. With the default address, `http://localhost:3000/x` is therefore refused.
- **Control characters** are U+0000 to U+001F and U+007F to U+009F. An ordinary space is not one of them, and this ticket sets no rule for it.
- **Length** counts characters of the whole URL.

## Acceptance criteria

- **AC1.** Given a normal `http` or `https` URL with a path, query and fragment, when it is validated, then the same string is returned. `HTTPS://Example.com/A` is also returned unchanged.
- **AC2.** Given a URL with another scheme (`javascript:`, `ftp:`, `data:`, `file:`) or no scheme, when it is validated, then `InvalidTargetUrl` is raised.
- **AC3.** Given an empty string or a URL without a host, such as `https://` or `https:///path`, when it is validated, then `InvalidTargetUrl` is raised.
- **AC4.** Given a URL of exactly 2,048 characters, when it is validated, then it is accepted. With 2,049 characters, `InvalidTargetUrl` is raised.
- **AC5.** Given a URL that contains a control character anywhere, including a tab or a newline at the start or end, when it is validated, then `InvalidTargetUrl` is raised.
- **AC6.** Given a URL with a username, or a username and password, when it is validated, then `InvalidTargetUrl` is raised. `https://example.com/@user` is accepted, because there `@` is part of the path.
- **AC7.** Given the base address `https://tiny.example`, when a URL's host is `tiny.example`, `TINY.Example`, `www.tiny.example` or `tiny.example.` (final dot), with any port, then `InvalidTargetUrl` is raised.
- **AC8.** Given the same base address, when the host is `nottiny.example` or `tiny.example.com`, then the URL is accepted.
- **AC9.** Given a malformed address such as `http://[::1`, or one with an impossible port such as `https://example.com:99999`, when it is validated, then `InvalidTargetUrl` is raised and not a plain `ValueError`.

## Tests

- Test file: `backend/tests/test_url_validation.py`
- Run from `backend`:

```powershell
uv run pytest tests/test_url_validation.py -v
```

## Hints

- Python documentation: `urllib.parse`, especially the parts of a split result and the "URL parsing security" note.
- The parser silently removes some characters. Which check must therefore look at the original string?
- Compare the parser's `netloc` and `hostname` attributes. One of them does part of the case work for you.
- "Ends with our domain" is not the same as "is a subdomain of our domain". AC8 shows the difference.
- The parser can raise errors of its own. Look up exception chaining with `raise ... from`.

## Learning goals

- Treat input as hostile, and test the edges of each rule.
- Design an exception that fits into Python's hierarchy.
- Keep rules separate from the web framework.

## Git steps

The full routine is on the [board](../README.md#routine-for-each-ticket).

1. Start from the latest `main`:

   ```powershell
   git switch main
   git pull --ff-only
   git switch -c TINY-122-url-validation
   ```

2. Work in small commits.
3. Suggested commits:
   - Add URL validation tests
   - Check scheme, host and length
   - Reject control characters and credentials
   - Reject links to our own domain
4. Rebase on `origin/main`, run the tests again, push, and open the pull request.
5. Pull request title: `TINY-122: Validate target URLs`
