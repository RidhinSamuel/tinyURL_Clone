# TINY-214: Read container logs during a failure

| Field | Value |
|---|---|
| **ID** | TINY-214 |
| **Type** | Practice |
| **Story** | [TINY-210: Run it anywhere](EPIC-TINY-200-compose-and-ci.md#tiny-210-run-it-anywhere) |
| **Epic** | [TINY-200: Compose and CI](EPIC-TINY-200-compose-and-ci.md) |
| **Priority** | Should |
| **Estimate** | 1 point |
| **Depends on** | [TINY-213](TINY-213-compose.md) |
| **Branch** | `TINY-214-container-logs` |
| **Status** | To Do |

## Summary

Practise finding out what happened inside containers by reading their logs, including during a failure that you cause yourself.

## Why it matters

On a server there is no terminal window with your application in it. Logs are often the only evidence. It is easier to learn to read them while you already know what went wrong.

## Scope

- Reading and following logs of one service and of both.
- One controlled database outage.
- A "Reading logs" section in the root `README.md` with the commands you found useful.

## Out of scope

- JSON logs and request IDs (phase 6).
- Changing the log format, including the client address that Uvicorn prints. [Architecture section 16.4](../../architecture/ARCHITECTURE.md#164-privacy) asks for that change, and the [roadmap](../ROADMAP.md) lists it in phase 6.
- A friendly 503 answer when the database is down (phase 5). In this phase the answer is a plain 500.

## Interface contract

This ticket adds no code. The Compose file and service names come from [TINY-213](TINY-213-compose.md).

| Deliverable | Content |
|---|---|
| Root `README.md` | Commands to show the last lines, follow new lines, and choose one service |
| Pull request description | A timeline of the outage, with one log line as evidence for each step |

Remove passwords and full database addresses from anything you paste.

## Acceptance criteria

- **AC1.** Given the running system, when you create a link and open it, then you can point to the application log line for each of the two requests, with method, path and status.
- **AC2.** Given the running system, when you read the `postgres` log, then you can point to the line that says it is ready to accept connections.
- **AC3.** Given that you stop only `postgres`, when you open a short link, then the status is 500, and you can point to the last line of the traceback, which names the cause.
- **AC4.** Given the same outage, when you request `/internal/healthz`, then the status is 200, and the application container has not restarted.
- **AC5.** Given that you start `postgres` again, when you open the short link again, then it works without restarting the application. The first attempt may still fail.
- **AC6.** Given the root `README.md`, when its log commands are copied into a terminal, then each one works.

## Tests

- Test file: none. This is a practice ticket.
- Manual check, from the root:

```powershell
docker compose -f infra/compose/compose.yaml logs --tail 20 app
docker compose -f infra/compose/compose.yaml stop postgres
curl.exe -i http://localhost:8000/1
docker compose -f infra/compose/compose.yaml start postgres
```

- To see whether a container restarted, compare its "Status" in `docker compose ps` before and after.

## Hints

- Docker documentation: `docker compose logs`, especially following, limiting, time stamps and filtering by time.
- Read a Python traceback from the bottom: the last line says what happened, the lines above say where.
- Several tracebacks can be joined by a sentence such as "The above exception was the direct cause". The first one is usually the root cause.
- Compare time stamps from both containers to put events in order.
- Which connections does the pool still hold after the database restarts? SQLAlchemy documentation: "Dealing with Disconnects".

## Learning goals

- Move from a symptom to a cause using logs only.
- See in practice why liveness does not check the database.
- Report an incident as a short timeline with evidence.

## Git steps

The full routine is on the [board](../README.md#routine-for-each-ticket).

1. Start from the latest `main`:

   ```powershell
   git switch main
   git pull --ff-only
   git switch -c TINY-214-container-logs
   ```

2. Work in small commits.
3. Suggested commits:
   - Describe how to read container logs
4. Rebase on `origin/main`, run the tests again, push, and open the pull request.
5. Pull request title: `TINY-214: Document reading container logs`
