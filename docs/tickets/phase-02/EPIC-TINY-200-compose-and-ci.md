# TINY-200: Compose and CI

| | |
|---|---|
| **Type** | Epic |
| **Phase** | 2 |
| **Status** | To Do |
| **Architecture** | [architecture section 3](../../architecture/ARCHITECTURE.md#3-build-phases), [architecture section 18](../../architecture/ARCHITECTURE.md#18-observability), [architecture section 20](../../architecture/ARCHITECTURE.md#20-running-on-the-laptop), [architecture section 22](../../architecture/ARCHITECTURE.md#22-git-workflow-and-cicd) |

## Goal

The project starts with one command on any computer with Docker, and broken code cannot reach `main`.

**Finished when** you start everything with one command, then open a pull request with a failing test and see it blocked.

**Safety.** There is still no login. All published ports stay on 127.0.0.1.

## Stories

### TINY-210: Run it anywhere

As the developer, I want one command that starts the whole system, so that it works the same on every computer.

- The application and PostgreSQL start in the right order and report that they are healthy.
- Links survive when the containers are removed and created again.
- Logs show the cause of a failure.

Tickets: [TINY-211](TINY-211-health-check.md), [TINY-212](TINY-212-dockerfile.md), [TINY-213](TINY-213-compose.md), [TINY-214](TINY-214-container-logs.md)

### TINY-220: Automatic checks

As the developer, I want every change checked automatically, so that mistakes are found before they reach `main`.

- Each pull request runs lint, tests against a real PostgreSQL, and an image build.
- A pull request with a failing check cannot be merged, if your GitHub plan offers this.
- You can write a database fixture yourself.

Tickets: [TINY-221](TINY-221-ruff.md), [TINY-222](TINY-222-database-fixture.md), [TINY-223](TINY-223-ci-lint-and-test.md), [TINY-224](TINY-224-ci-build-image.md), [TINY-225](TINY-225-protect-main.md)

### TINY-230: Phase demonstration

As the developer, I want to show the phase from an empty folder, so that I know it does not depend on my computer.

- A fresh clone starts with the documented steps.
- `phase-2` is tagged.

Tickets: [TINY-231](TINY-231-phase-2-demo.md)

## Coverage of the architecture

| Architecture item | Where it is checked |
|---|---|
| Liveness check that uses no dependency | [TINY-211](TINY-211-health-check.md) AC1 to AC4 |
| Health path that cannot be a short code | [TINY-211](TINY-211-health-check.md) AC5 |
| Dockerised application | [TINY-212](TINY-212-dockerfile.md) AC1 to AC7 |
| No test code in the production image | [TINY-212](TINY-212-dockerfile.md) AC4 |
| Start everything with one command | [TINY-213](TINY-213-compose.md) AC6, [TINY-231](TINY-231-phase-2-demo.md) AC1 |
| Memory limits: 128 MB and 256 MB | [TINY-213](TINY-213-compose.md) AC3, [TINY-231](TINY-231-phase-2-demo.md) AC3 |
| Only reachable from your own machine | [TINY-213](TINY-213-compose.md) AC2 |
| Secrets in a file that Git ignores | [TINY-213](TINY-213-compose.md) AC8 |
| Files in `infra/compose/` and `.github/workflows/` | [TINY-213](TINY-213-compose.md) AC8, [TINY-223](TINY-223-ci-lint-and-test.md) AC1 |
| Lint on each pull request and merge | [TINY-223](TINY-223-ci-lint-and-test.md) AC1, AC2, AC5 |
| Tests against a real PostgreSQL | [TINY-223](TINY-223-ci-lint-and-test.md) AC3, AC4 |
| Build the image in CI | [TINY-224](TINY-224-ci-build-image.md) AC1, AC2 |
| `main` refuses direct pushes and failing pull requests | [TINY-225](TINY-225-protect-main.md) AC1, AC2 |
| Pytest fixtures with a real database | [TINY-222](TINY-222-database-fixture.md) AC1 to AC4 |
| Reading container logs | [TINY-214](TINY-214-container-logs.md) AC1 to AC3 |
| Tag at the end of the phase | [TINY-231](TINY-231-phase-2-demo.md) AC6 |
