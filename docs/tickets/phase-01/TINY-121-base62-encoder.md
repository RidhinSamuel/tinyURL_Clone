# TINY-121: Base62 encoder

| Field | Value |
|---|---|
| **ID** | TINY-121 |
| **Type** | Feature |
| **Story** | [TINY-120: Safe input and unique codes](EPIC-TINY-100-shorten-and-redirect.md#tiny-120-safe-input-and-unique-codes) |
| **Epic** | [TINY-100: Shorten and redirect](EPIC-TINY-100-shorten-and-redirect.md) |
| **Priority** | Must |
| **Estimate** | 2 points |
| **Depends on** | [TINY-112](TINY-112-github-and-first-pr.md) |
| **Branch** | `TINY-121-base62-encoder` |
| **Status** | Completed |

## Summary

Write a small class that turns a non-negative whole number into Base62 text. Later tickets use it to turn a row's number into its short code.

## Why it matters

This is the heart of the shortener, and it is pure logic: no database, no network. That makes it the best place to learn red, green, refactor. Unique numbers give unique codes only if this conversion never gives the same text for two numbers.

## Scope

- The class `Base62Encoder` with one public method, `encode`.
- The symbol order digits, uppercase letters, lowercase letters.
- An error for negative numbers.

## Out of scope

- **Decoding.** [Architecture section 2](../../architecture/ARCHITECTURE.md#2-start-here-phase-1) says never to turn a code back into an ID. Links are found by their stored code.
- Padding to seven characters and scrambling. Both belong to phase 6.
- Taking numbers from the database ([TINY-141](TINY-141-create-link.md)).

## Interface contract

File: `backend/app/services/base62.py`

| Name | Signature | Behaviour |
|---|---|---|
| `Base62Encoder` | Created without arguments | Holds the alphabet and its rules |
| `Base62Encoder.encode` | `encode(number: int) -> str` | Returns the Base62 text. Raises `ValueError` if `number` is negative. |

| Input | Output |
|---|---|
| 0 | `0` |
| 9 | `9` |
| 10 | `A` |
| 35 | `Z` |
| 36 | `a` |
| 61 | `z` |
| 62 | `10` |
| 125 | `21` |
| 1000 | `G8` |

## Acceptance criteria

- **AC1.** Given an encoder, when it encodes 0, then it returns `"0"` and not an empty string.
- **AC2.** Given an encoder, when it encodes 9, 10, 35, 36 and 61, then it returns `9`, `A`, `Z`, `a` and `z`.
- **AC3.** Given an encoder, when it encodes 62, 125 and 1000, then it returns `10`, `21` and `G8`.
- **AC4.** Given an encoder, when it encodes any negative number, then it raises `ValueError`.
- **AC5.** Given an encoder, when it encodes every number from 0 to 10,000, then all results differ and use only the 62 allowed symbols.
- **AC6.** Given an encoder, when it encodes 62^7 - 1 and 62^7, then the results have 7 and 8 characters.
- **AC7.** Given the class, when its public methods are listed, then there is no decode method.

## Tests

- Test file: `backend/tests/test_base62.py`
- Run from `backend`:

```powershell
uv run pytest tests/test_base62.py -v
```

- To work on one test at a time, add `-k` and part of its name, or `-x` to stop at the first failure.

## Hints

- Do a few conversions on paper first. Convert 125 to base 10 by repeated division, then do the same with 62.
- Python's `divmod` gives a quotient and a remainder in one call.
- In which order does repeated division produce the digits?
- 0 is a special case in many solutions. Ask yourself why.
- Is the alphabet the same for every encoder? Look up class attributes and instance attributes.
- If the test run hangs, press Ctrl+C and ask what your loop does with a negative number.
- Avoid floating-point numbers and logarithms. They lose precision for large values.

## Learning goals

- Follow red, green, refactor with a very short cycle.
- Read a parametrised pytest test and an exception test (`pytest.raises`).
- Decide what belongs to a class and what belongs to an instance.

## Git steps

The full routine is on the [board](../README.md#routine-for-each-ticket).

1. Start from the latest `main`:

   ```powershell
   git switch main
   git pull --ff-only
   git switch -c TINY-121-base62-encoder
   ```

2. Work in small commits.
3. Suggested commits:
   - Add Base62 tests
   - Encode numbers in Base62
   - Reject negative numbers
   - Tidy the encoder
4. Rebase on `origin/main`, run the tests again, push, and open the pull request.
5. Pull request title: `TINY-121: Add Base62 encoder`
