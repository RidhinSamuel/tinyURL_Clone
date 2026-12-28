# Roadmap

All ten phases of the [architecture](../architecture/ARCHITECTURE.md) as epics. Phases 1 and 2 have complete tickets on the [board](README.md).

**Phases 3 to 10 are outlines.** Their stories and ticket titles are candidates. Descriptions, acceptance criteria, estimates and ticket IDs are written when the phase starts, because you will know the code better then. Finish each phase with a demonstration and a tag, for example `phase-3`.

| Epic | Phase | Status |
|---|---|---|
| [TINY-100](phase-01/EPIC-TINY-100-shorten-and-redirect.md) | 1. Shorten and redirect | Tickets ready |
| [TINY-200](phase-02/EPIC-TINY-200-compose-and-ci.md) | 2. Compose and CI | Tickets ready |
| [TINY-300](#tiny-300-link-features) | 3. Link features | Outline |
| [TINY-400](#tiny-400-accounts) | 4. Accounts | Outline |
| [TINY-500](#tiny-500-redis) | 5. Redis | Outline |
| [TINY-600](#tiny-600-scale-out) | 6. Scale out | Outline |
| [TINY-700](#tiny-700-analytics) | 7. Analytics | Outline |
| [TINY-800](#tiny-800-split-into-services) | 8. Split | Outline |
| [TINY-900](#tiny-900-hardening) | 9. Hardening | Outline |
| [TINY-1000](#tiny-1000-frontend) | 10. Frontend | Outline |

"Decisions first" lists what you must answer before the phase starts. The questions come from [architecture section 27](../architecture/ARCHITECTURE.md#27-open-decisions) and the proposed decisions in [architecture section 4](../architecture/ARCHITECTURE.md#4-decisions).

## TINY-100: Shorten and redirect

**Goal.** One FastAPI application and one PostgreSQL database that shorten and redirect. See the [epic](phase-01/EPIC-TINY-100-shorten-and-redirect.md) for its stories.

**Decisions first.** None block it. Tickets already follow proposed decision 12: the same URL twice creates two links.

## TINY-200: Compose and CI

**Goal.** One command starts everything, and broken code cannot reach `main`. See the [epic](phase-02/EPIC-TINY-200-compose-and-ci.md) for its stories.

**Decisions first.** None from the architecture. Whether `main` can be protected depends on the repository's visibility and your GitHub plan.

## TINY-300: Link features

**Goal.** Owners control their links: expiry, then disable and delete, then custom aliases.

**Decisions first**

- Do links expire by default? Recommended: no.
- Decision 13: delete is a soft delete, and a code is never reused.
- Decision 14: a deleted link returns 410.

| Story | User story | Candidate tickets |
|---|---|---|
| TINY-310 Safe schema changes | As the developer, I want versioned database changes, so that existing links survive every update. | Introduce migrations; Replace table creation at startup; Add the phase 3 link columns |
| TINY-320 Consistent answers | As an API user, I want every error in one format, so that my program can react to it. | Standard error body; Custom exceptions mapped to HTTP in one place; Answer HEAD requests on short links |
| TINY-330 Expiry | As a link creator, I want a link to stop working at a chosen time, so that old offers disappear. | Accept an expiry when creating; Link state enum and 410 for expired links |
| TINY-340 Manage a link | As a link creator, I want to view, change, disable and delete a link, so that I stay in control. | Get one link; Change target, expiry or active state; Soft delete; 410 for disabled and deleted links |
| TINY-350 Custom aliases | As a link creator, I want to choose the short name, so that people can remember it. | Alias rules and reserved words; Create with an alias and 409 when taken; Retry when a generated code conflicts |
| TINY-360 Phase demonstration | As the developer, I want to show the phase working, so that I know it is finished. | DevTools: compare 404, 409, 410 and 422; Demonstrate and tag `phase-3` |

## TINY-400: Accounts

**Goal.** Links belong to someone, and nobody can see another person's links.

**Decisions first**

- Can people create links without an account? Recommended: no, from this phase on.
- How do users log in? Recommended: email and password.
- Decision 16: refresh token in an `HttpOnly` cookie, access token in memory.
- Decision 17: no setting that turns authentication off.

| Story | User story | Candidate tickets |
|---|---|---|
| TINY-410 Register and log in | As a visitor, I want an account, so that my links are mine. | Users table; Password hashing in a separate thread; Register; Log in and issue an access token |
| TINY-420 Stay logged in safely | As a user, I want my session renewed without logging in again, so that I am not interrupted. | Refresh tokens and cookie; Rotation and reuse detection; Log out; Origin check for refresh and logout |
| TINY-430 Protected endpoints | As a user, I want only logged-in people to use the API, so that my data is safe. | Current user dependency; Require a token on link endpoints; `GET /users/me` |
| TINY-440 Ownership | As a user, I want to see and change only my own links, so that others cannot touch them. | Give existing links an owner; Filter every query by owner; List my links with a cursor |
| TINY-450 Safe retries | As an API user, I want to repeat a create request safely, so that a lost answer does not create two links. | Idempotency key on create |
| TINY-460 Testing with login | As the developer, I want to test without logging in each time, so that testing stays fast. | Dependency override fixtures; Authentication test set; Seeded development user and token script; Authorize button in `/docs` |
| TINY-470 Phase demonstration | As the developer, I want to show the phase working, so that I know it is finished. | DevTools: `Authorization` header and refresh cookie; Demonstrate and tag `phase-4` |

## TINY-500: Redis

**Goal.** Repeated redirects avoid the database, and abuse is limited.

**Decisions first**

- Decision 15: disabling a link is normally immediate, and takes 10 minutes at worst.

| Story | User story | Candidate tickets |
|---|---|---|
| TINY-510 Fast redirects | As a visitor, I want popular links to open quickly, so that I do not wait. | Redis in Compose; Cache-aside lookup; Cache unknown and inactive codes; One lookup for simultaneous misses |
| TINY-520 Changes take effect | As a link owner, I want a disabled link to stop at once, so that I can react to mistakes. | Invalidation marker; Test the late write race |
| TINY-530 Works without Redis | As a visitor, I want redirects even when Redis is down, so that links stay reliable. | Redis timeout and fallback; 503 when the source cannot answer |
| TINY-540 Fair use | As the operator, I want request limits, so that one client cannot overload the service. | Rate limiter with an injected clock; Limits for login and register; Limits for creating and other calls; Fallback counters without Redis |
| TINY-550 Phase demonstration | As the developer, I want to measure the improvement, so that I can explain it. | Timing decorator; DevTools: compare hit and miss, and trigger a 429; Demonstrate and tag `phase-5` |

## TINY-600: Scale out

**Goal.** HTTPS, several application copies, and codes that do not reveal their order.

**Decisions first.** None are open.

| Story | User story | Candidate tickets |
|---|---|---|
| TINY-610 HTTPS (6a) | As a visitor, I want an encrypted connection, so that nobody can read my traffic. | Nginx as the single entry point; Development certificate and TLS termination; Redirect HTTP to HTTPS; Trust forwarded headers only from Nginx |
| TINY-620 Several copies (6b) | As a visitor, I want the service to survive a crashed copy, so that links keep working. | Migrations as a separate step; Run three copies behind Nginx; Never repeat a failed POST; Readiness check; Clean shutdown and connection limits; Redirect limit per IP |
| TINY-630 Follow a request | As the developer, I want one ID in every log line, so that I can follow a request. | Request ID; JSON logs; Keep IP addresses out of all logs |
| TINY-640 Unique ID ranges (6c) | As the operator, I want each copy to have its own numbers, so that codes never clash. | "Source of IDs" protocol; ZooKeeper in Compose; Claim ranges with compare-and-set; Claim ahead and return 503 when empty; Detect a reset counter; Recovery runbook |
| TINY-650 Codes without a pattern (6c) | As a link creator, I want codes that do not show their order, so that others cannot simply count through them. | Feistel permutation with cycle walking; Switch to seven-character codes |
| TINY-660 Phase demonstration | As the developer, I want to show the phase working, so that I know it is finished. | DevTools: certificate, HTTPS redirect and request ID; Demonstrate and tag `phase-6` |

## TINY-700: Analytics

**Goal.** Count clicks without slowing redirects.

**Decisions first**

- Where does country information come from? Recommended: a free database file such as GeoLite2, after checking its licence terms.
- Check that the laptop's processor supports AVX, which MongoDB 5.0 and later need.

| Story | User story | Candidate tickets |
|---|---|---|
| TINY-710 Record clicks | As a visitor, I want redirects to stay fast while clicks are counted, so that analytics never slow me down. | Click event contract; Kafka in KRaft mode in Compose; Bounded queue and background sender; Country, device, browser and bot detection without storing the IP |
| TINY-720 Count reliably | As a link owner, I want each click counted once, so that I can trust the numbers. | MongoDB replica set of one and its indexes; Consumer that yields batches; Events and totals in one transaction; Commit offsets after the database |
| TINY-730 Handle bad messages | As the operator, I want bad events set aside, so that one cannot stop the rest. | Dead-letter topic; Wait and retry when MongoDB is down |
| TINY-740 See statistics | As a link owner, I want totals and recent clicks, so that I know how a link performs. | Statistics endpoint; Click history endpoint |
| TINY-750 Phase demonstration | As the developer, I want to show counts catching up, so that I can explain event-driven design. | Stop and restart the consumer; DevTools: watch statistics change; Demonstrate and tag `phase-7` |

## TINY-800: Split into services

**Goal.** Five services that can scale, fail and be deployed separately.

**Decisions first**

- Decision 9: are the five proposed service boundaries right? Review them now that you know the code.

| Story | User story | Candidate tickets |
|---|---|---|
| TINY-810 Contracts first | As the developer, I want typed contracts, so that services agree on what they send. | Proto files and generated code; Shared library for logging, request IDs and health checks; Error mapping, deadlines and retries |
| TINY-820 Separate databases | As the operator, I want users and links in separate databases, so that each service owns its data. | Practise backup and restore; Move users and links to their own databases |
| TINY-830 Extract the services | As the operator, I want each part to run alone, so that one failure stays contained. | Analytics Service; User Service; URL Service; Redirect Service; API Gateway; Nginx routes and Compose profiles |
| TINY-840 Follow requests across services | As the developer, I want one request ID across all services, so that I can debug them together. | Request ID in gRPC metadata; Health and readiness for each service; Separate CI job for each service |
| TINY-850 Phase demonstration | As a visitor, I want redirects to work while the Gateway is down, so that links stay reliable. | Failure tests from architecture section 19; Demonstrate and tag `phase-8` |

## TINY-900: Hardening

**Goal.** Know how the system behaves under load and failure, and deploy it automatically.

**Decisions first**

- Decision 11: deploy to a cloud server? If yes, which provider and what budget? Set a spending alert first.
- Do you want a real domain name? Let's Encrypt needs one.
- Before a public launch: account deletion, a reporting page and a check for unsafe sites are not part of version 1.

| Story | User story | Candidate tickets |
|---|---|---|
| TINY-910 See what happens | As the operator, I want charts and alerts, so that I notice problems before users do. | Metrics endpoints; Prometheus in Compose; Grafana dashboard; Alerts for conflicts, lost clicks and failed claims |
| TINY-920 Know the limits | As the operator, I want measured limits, so that my claims are honest. | Generate 100,000 test links; Load test the laptop target; Find and describe the first bottleneck |
| TINY-930 Survive failures | As a visitor, I want failures contained, so that most links keep working. | Circuit breaker; Recovery runbooks; Practise each failure |
| TINY-940 Deploy automatically | As the developer, I want a tested change to reach the server by itself, so that releases are routine. | Publish versioned images; Server setup and firewall; Deploy with migrations and a health check; Roll back; Let's Encrypt and renewal; HSTS |
| TINY-950 Phase demonstration | As the developer, I want to show charts and a public address, so that I can use them in interviews. | DevTools: public certificate and HSTS; Demonstrate and tag `phase-9` |

## TINY-1000: Frontend

**Goal.** People can use the product without API tools. About half may be AI-assisted.

**Decisions first**

- Which parts do you write by hand, and which may be AI-assisted?
- Decision 16 must be final, because it shapes how the page starts.

| Story | User story | Candidate tickets |
|---|---|---|
| TINY-1010 Foundation | As the developer, I want a React project that reaches the API, so that I can build screens. | Project setup and development proxy; Serve the built files from Nginx; Frontend job in CI |
| TINY-1020 Account screens | As a visitor, I want to register and log in, so that I can manage links in the browser. | Register and log in; Refresh on page load and after a 401; Log out |
| TINY-1030 Link screens | As a user, I want to shorten and manage links, so that I do not need API tools. | Create form; My links; Edit, disable and delete |
| TINY-1040 Statistics screen | As a link owner, I want charts of my clicks, so that I understand them quickly. | Daily chart; Top lists; Recent clicks |
| TINY-1050 Debugging practice | As the developer, I want to find frontend bugs with DevTools, so that I can fix them myself. | Console and Sources exercises; Cause and read a CORS error; React DevTools; Performance and Lighthouse |
| TINY-1060 Browser tests | As the developer, I want a few tests in a real browser, so that the main path keeps working. | Reusable login state; Register, shorten and view statistics |
| TINY-1070 Project demonstration | As the developer, I want to present the finished product, so that it supports my resume. | Final README and screenshots; Demonstrate and tag `phase-10` |
