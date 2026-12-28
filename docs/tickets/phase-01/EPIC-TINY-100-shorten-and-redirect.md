# TINY-100: Shorten and redirect

| | |
|---|---|
| **Type** | Epic |
| **Phase** | 1 |
| **Status** | To Do |
| **Architecture** | [architecture section 2](../../architecture/ARCHITECTURE.md#2-start-here-phase-1), [architecture section 3](../../architecture/ARCHITECTURE.md#3-build-phases), [architecture section 16.2](../../architecture/ARCHITECTURE.md#162-links) |

## Goal

One FastAPI application and one PostgreSQL database. It shortens a URL and redirects visitors. It does nothing else.

**Finished when** you can create a link in FastAPI's generated docs page, open the short URL, and land on the original page.

**Safety.** There is no login in this phase, and codes can be guessed by counting. Run it only on your own machine.

## Stories

### TINY-110: Project foundation

As the developer, I want a repository with a pinned Python and a working test command, so that every later change is tracked and tested.

- The project's Python is 3.13, and one command runs the tests.
- The repository is on GitHub, and one change has gone through a pull request.

Tickets: [TINY-111](TINY-111-project-setup.md), [TINY-112](TINY-112-github-and-first-pr.md), [TINY-113](TINY-113-rebase-practice.md) (optional)

### TINY-120: Safe input and unique codes

As a link creator, I want short codes that are never mixed up and dangerous addresses refused, so that I can trust every link.

- Different numbers always give different codes.
- Every phase 1 rule for target URLs is enforced in one place.

Tickets: [TINY-121](TINY-121-base62-encoder.md), [TINY-122](TINY-122-url-validation.md)

### TINY-130: Storage

As a link creator, I want my links stored permanently, so that they still work after a restart.

- The database address comes from the environment, not from the code.
- The database itself refuses duplicate codes and incomplete rows.
- Links survive a restart of the application.

Tickets: [TINY-131](TINY-131-settings.md), [TINY-132](TINY-132-database-session.md), [TINY-133](TINY-133-link-model.md)

### TINY-140: Shorten and redirect

As a visitor, I want a short address to take me to the original page, so that long addresses are easy to share.

- A valid URL gives a short URL, and an invalid one is refused with 422.
- The short URL leads to the original address, and an unknown one gives 404.

Tickets: [TINY-141](TINY-141-create-link.md), [TINY-142](TINY-142-redirect.md)

### TINY-150: Phase demonstration

As the developer, I want to show the finished phase and understand its traffic, so that I can explain it in an interview.

- The whole path works in Chrome.
- The Network tab shows the expected requests, and `phase-1` is tagged.

Tickets: [TINY-151](TINY-151-phase-1-demo.md)

## Coverage of the architecture

| Architecture item | Where it is checked |
|---|---|
| `POST /api/v1/links`, 201 with four fields | [TINY-141](TINY-141-create-link.md) AC1 |
| 422 for an invalid URL | [TINY-141](TINY-141-create-link.md) AC5, AC6 |
| Creating uses POST, not GET | [TINY-141](TINY-141-create-link.md) AC9 |
| `GET /{code}`, 302 with `Location` and `no-store` | [TINY-142](TINY-142-redirect.md) AC1, AC2 |
| 404 for an unknown code | [TINY-142](TINY-142-redirect.md) AC3 |
| Shape of a code in the URL space | [TINY-142](TINY-142-redirect.md) AC6 |
| Table `links`: columns, types, unique code, sequence | [TINY-133](TINY-133-link-model.md) AC1, AC3 to AC7 |
| Base62 order and examples | [TINY-121](TINY-121-base62-encoder.md) AC1 to AC3 |
| Code made from the sequence number, both stored | [TINY-141](TINY-141-create-link.md) AC2 |
| Look up by the stored code, never decode | [TINY-121](TINY-121-base62-encoder.md) AC7, [TINY-142](TINY-142-redirect.md) AC5 |
| Case-sensitive codes | [TINY-133](TINY-133-link-model.md) AC5, [TINY-142](TINY-142-redirect.md) AC4 |
| Only `http` and `https` | [TINY-122](TINY-122-url-validation.md) AC2 |
| Length limit | [TINY-122](TINY-122-url-validation.md) AC4, [TINY-133](TINY-133-link-model.md) AC7 |
| No links to our own domain | [TINY-122](TINY-122-url-validation.md) AC7, AC8 |
| No control characters or credentials | [TINY-122](TINY-122-url-validation.md) AC5, AC6 |
| Same URL twice creates two links (decision 12) | [TINY-141](TINY-141-create-link.md) AC4 |
| Internal `id` never returned | [TINY-141](TINY-141-create-link.md) AC1 |
| Modules use each other through public functions | [TINY-142](TINY-142-redirect.md) AC8 |
| Class, generator, context manager, async | [TINY-121](TINY-121-base62-encoder.md), [TINY-132](TINY-132-database-session.md), [TINY-141](TINY-141-create-link.md) |
| DevTools exercises for phase 1 | [TINY-151](TINY-151-phase-1-demo.md) AC3, AC4 |
| Two branches with a conflict (optional) | [TINY-113](TINY-113-rebase-practice.md) |
| Tag at the end of the phase | [TINY-151](TINY-151-phase-1-demo.md) AC6 |
