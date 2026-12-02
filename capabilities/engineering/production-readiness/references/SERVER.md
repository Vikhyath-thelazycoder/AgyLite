<!-- Generated from config/production/requirements.yaml by `agylite registry cards`. Do not edit. -->
# SERVER — API baseline for server routes

Applies — not applicable: static-site, cli-or-library, browser-extension; always: content-site, web-app, ecommerce, marketplace, mobile-app, api-service.
Not applicable when: no server routes of its own (forms go through the SITE rules); recheck if server routes or a database are added.

## SERVER-01 — Auth by default on every route (blocker)

Every API route needs a verified session unless it is on one reviewed public list; CI fails on a route in neither list.

- Test: A test walks every route signed out and expects 401 for everything not on the public list.
- Phase: Foundations
- Refs: A01, API5, ASVS-V8
- Sources: A§3.4

## SERVER-02 — Parameterized queries only (blocker)

Only the query builder or SQL with bound parameters; user input is never joined into SQL, filter strings or EXECUTE, and dynamic SQL in functions uses identifier and literal quoting.

- Test: Static analysis rule for string-built SQL passes; an injection payload list against every filter returns no extra rows.
- Phase: Foundations
- Refs: A05
- Sources: A§3.4

## SERVER-03 — Schema validation that refuses unknown keys (blocker)

Every route validates its body with a fixed schema that refuses unknown keys and __proto__, constructor and prototype; request JSON is never deep-merged.

- Test: A test sends an unknown key and a __proto__ key to each route and gets 400.
- Phase: Foundations
- Refs: A05
- Sources: A§3.4

## SERVER-04 — Input caps and output escaping (blocker)

Schemas set length caps and allowed characters where it matters; output is escaped and rich text cleaned with an allow-list.

- Test: Over-length input is refused with 400; the XSS list of CORE-08 passes.
- Phase: Foundations
- Sources: A§3.4

## SERVER-05 — Body size limits (blocker)

Every route has a body size limit (64 KB JSON unless the route needs more).

- Test: A test posts a body one byte over the limit and gets 413.
- Phase: Foundations
- Sources: A§3.4

## SERVER-06 — No state change over GET; CSRF defence (blocker)

No change over GET, an Origin check on every change request and a CSRF token where cookies authenticate.

- Test: A change request with a foreign Origin is refused; a GET to each change route does nothing.
- Phase: Foundations
- Sources: A§3.4, A§3.5

## SERVER-07 — CORS allow-list (blocker)

Browsers are answered only from the project's own listed addresses, never *, with credentials only for those; webhooks and health checks accept no browser calls.

- Test: A preflight from a foreign origin gets no allow header; the allow list in config matches the documented addresses.
- Phase: Foundations
- Refs: API8
- Sources: A§3.4

## SERVER-08 — Idempotency keys (blocker)

Paid or state-changing POSTs require an Idempotency-Key, one per user intent, and buttons disable while a request runs.

- Test: The same request sent twice with one key changes state once.
- Phase: Accounts
- Sources: A§3.4

## SERVER-09 — Stable error shape (blocker)

Errors return code, message, requestId and optional retryAfter, with no stack traces or provider details.

- Test: Forced errors on each route return the shape and no internal text.
- Phase: Foundations
- Refs: A10
- Sources: A§3.4

## SERVER-10 — Cursor pagination with a maximum

Every list uses cursor pagination with a maximum page size.

- Test: Asking for a page above the maximum returns the maximum.
- Phase: Foundations
- Refs: API4
- Sources: A§3.4, A§5

## SERVER-11 — Request IDs end to end

Every response carries a request ID that follows the request into worker logs.

- Test: One request's ID is found in the API log and the worker log of the job it started.
- Phase: Foundations
- Sources: A§3.4

## SERVER-12 — Health check

A health route returns status, version and a quick database check, with no secrets or user data, rate-limited and never cached.

- Test: The route answers in under a second, sends no-store and holds no secret or personal field.
- Phase: Foundations
- Sources: A§3.4

## SERVER-13 — No debug in production (blocker)

Production mode on, no public source maps, debug flags and test switches off, live keys only in production and dev-only pages removed or staff-only.

- Test: A request for a source map returns 404; a forced error shows a plain message and request ID; the config check lists every debug flag off.
- Phase: Foundations
- Refs: A02
- Sources: A§3.4

## SERVER-14 — Search requests debounced and cancelled

Search waits for typing to stop (about 300 ms) and cancels the previous request.

- Test: A browser test types a word and sees one request.
- Phase: Core features
- Sources: A§3.4

## SERVER-15 — Route and host inventory (blocker)

One list of every route and host; old API versions and preview hosts are removed or locked with noindex; staging holds no production data.

- Test: The list matches the router's routes and the DNS records; staging data is checked for real customer rows.
- Phase: Hardening
- Refs: API9
- Sources: A§3.16

## SERVER-16 — Outside API responses are untrusted (blocker)

Responses from payment, AI, media and social APIs are validated with schemas before use.

- Test: A test feeds a malformed provider response and the app refuses it without crashing.
- Phase: Core features
- Refs: API10
- Sources: A§3.16

## SERVER-17 — Responses return only needed fields (blocker)

Responses return only the fields each screen needs, never whole rows.

- Test: A response snapshot test per route shows no internal or other-user field.
- Phase: Foundations
- Refs: API3
- Sources: A§3.16
