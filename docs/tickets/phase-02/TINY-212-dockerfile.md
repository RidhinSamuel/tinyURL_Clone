# TINY-212: Docker image for the backend

| Field | Value |
|---|---|
| **ID** | TINY-212 |
| **Type** | Infrastructure |
| **Story** | [TINY-210: Run it anywhere](EPIC-TINY-200-compose-and-ci.md#tiny-210-run-it-anywhere) |
| **Epic** | [TINY-200: Compose and CI](EPIC-TINY-200-compose-and-ci.md) |
| **Priority** | Must |
| **Estimate** | 3 points |
| **Depends on** | [TINY-211](TINY-211-health-check.md) |
| **Branch** | `TINY-212-dockerfile` |
| **Status** | To Do |

## Summary

Write a Dockerfile that packs the backend into a small image and runs it as an ordinary user.

## Why it matters

An image contains the exact Python version, libraries and code, so it behaves the same on your laptop, in CI and on a server. Running as a non-root user limits the damage if someone finds a hole in the application.

## Scope

- `backend/Dockerfile` and `backend/.dockerignore`.
- Runtime dependencies only, installed from `uv.lock`.
- A non-root user.

## Out of scope

- Compose and container health checks ([TINY-213](TINY-213-compose.md)).
- Building in CI ([TINY-224](TINY-224-ci-build-image.md)) and publishing images (phase 9).
- Nginx and TLS.

## Interface contract

| Item | Contract |
|---|---|
| Build context | `backend/` |
| Local image name | `tinyurl-app:dev` |
| Base of the final stage | A slim image with Python 3.13 |
| User | Set with `USER` in the final stage, and not `root` or `0` |
| Port | The application listens on 8000, on all interfaces inside the container |
| Configuration | Only through `DATABASE_URL` and `BASE_URL` when the container starts |
| Start command | Set with `CMD` in exec form (a JSON list), so stop signals reach the application. There is no `ENTRYPOINT`, so another command can be given to `docker run`. |
| `.dockerignore` | Excludes at least `.venv`, `tests`, `.env` files and Python caches |

The image must not contain secrets, test code or development tools. [Architecture section 24.5](../../architecture/ARCHITECTURE.md#245-do-not-add-a-disable-authentication-switch) relies on test code being absent from production.

## Acceptance criteria

- **AC1.** Given the repository root, when `docker build -t tinyurl-app:dev backend` runs, then it succeeds.
- **AC2.** Given `backend/Dockerfile`, when its final stage is read, then the base image is a slim Python 3.13 image, a non-root `USER` is set, the start command is a `CMD` in exec form, and there is no `ENTRYPOINT`.
- **AC3.** Given the image, when `docker run --rm tinyurl-app:dev id -u` runs, then the number printed is not 0.
- **AC4.** Given the image, when Python inside it tries to import `pytest`, then the import fails, and no `tests` folder or `.env` file exists in it.
- **AC5.** Given a running container connected to PostgreSQL, when `/internal/healthz` is requested from Windows, then the status is 200, and creating and opening a link works.
- **AC6.** Given that container, when `docker stop` runs, then it stops in less than 10 seconds and its log shows a clean shutdown.
- **AC7.** Given a change in `backend/app/` only, when the image is built again, then the step that installs dependencies comes from the cache.

## Tests

- Test file: `backend/tests/test_dockerfile.py`. It reads the Dockerfile and `.dockerignore` (AC2) and does not build the image.
- Run from `backend`:

```powershell
uv run pytest tests/test_dockerfile.py -v
```

- Manual check for AC5, from the root. A shared network lets the containers find each other by name:

```powershell
docker network create tinyurl-dev
docker network connect tinyurl-dev tinyurl-postgres
docker run --rm --name tinyurl-app --network tinyurl-dev -p 127.0.0.1:8000:8000 -e DATABASE_URL="postgresql+asyncpg://USER:PASSWORD@tinyurl-postgres:5432/tinyurl" tinyurl-app:dev
```

- Remove the network afterwards: disconnect `tinyurl-postgres` from it, then run `docker network rm tinyurl-dev`.

## Hints

- uv documentation: the guide "Using uv in Docker". Find out how to install from the lock file without changing it, and how to leave out development dependencies.
- Docker documentation: "Building best practices", "Multi-stage builds" and "Optimize cache usage in builds".
- Docker reuses a step if nothing before it changed. In which order should you copy the lock file and the code?
- Inside a container, `localhost` means the container itself. This affects both the database address and the address Uvicorn listens on.
- Wrong permissions are a common reason why a non-root container does not start. Who owns the files you copied?
- `docker history tinyurl-app:dev` shows what each step added to the size.

## Learning goals

- Order image steps so that rebuilds are fast.
- Explain why containers should not run as root.
- Explain the difference between build time and run time settings.

## Git steps

The full routine is on the [board](../README.md#routine-for-each-ticket).

1. Start from the latest `main`:

   ```powershell
   git switch main
   git pull --ff-only
   git switch -c TINY-212-dockerfile
   ```

2. Work in small commits.
3. Suggested commits:
   - Add Dockerfile tests and dockerignore
   - Build the backend image
   - Run as a non-root user
4. Rebase on `origin/main`, run the tests again, push, and open the pull request.
5. Pull request title: `TINY-212: Package the backend as an image`
