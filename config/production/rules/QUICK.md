<!-- Generated from config/production/requirements.yaml by `agylite registry cards`. Do not edit. -->
# QUICK — Quick checklist for quickly built apps

Applies — not applicable: static-site, cli-or-library, browser-extension; with facet accounts: content-site; always: web-app, ecommerce, marketplace, mobile-app, api-service.
Not applicable when: no server with accounts; recheck if accounts or server routes are added.

## QUICK-01 — Row security on every table (blocker)

Row-level security is on for every table, view and function.

- Test: A schema query lists no table without row security.
- Phase: Hardening
- Refs: A01
- Sources: A§3.15, A§3.2

## QUICK-02 — Every route checks auth (blocker)

Every API route checks auth and denies by default.

- Test: The SERVER-01 walk passes.
- Phase: Hardening
- Sources: A§3.15, A§3.4

## QUICK-03 — Never trust the frontend (blocker)

Price, plan, role, balance and ownership are decided on the server.

- Test: The mass-assignment and price-tamper tests pass.
- Phase: Hardening
- Sources: A§3.15, A§2

## QUICK-04 — Shared rate limits (blocker)

Rate limits on a shared store with the real client address.

- Test: The ABUSE-01 and ABUSE-02 tests pass.
- Phase: Hardening
- Sources: A§3.15, A§3.6

## QUICK-05 — Schemas and escaping (blocker)

Input validated with schemas and output escaped.

- Test: The SERVER-03 and CORE-08 tests pass.
- Phase: Hardening
- Sources: A§3.15

## QUICK-06 — Parameterized queries (blocker)

Parameterized queries only.

- Test: The SERVER-02 test passes.
- Phase: Hardening
- Sources: A§3.15

## QUICK-07 — CORS locked (blocker)

CORS answers only the project's own addresses.

- Test: The SERVER-07 test passes.
- Phase: Hardening
- Sources: A§3.15

## QUICK-08 — HTTPS and HSTS (blocker)

HTTPS forced and HSTS on.

- Test: The CORE-07 test passes.
- Phase: Hardening
- Sources: A§3.15

## QUICK-09 — No IDOR (blocker)

The tampering matrix passes.

- Test: The IDOR suite is green.
- Phase: Hardening
- Refs: API1
- Sources: A§3.15, A§3.2a

## QUICK-10 — Debug off (blocker)

Debug mode is off in production.

- Test: The SERVER-13 test passes.
- Phase: Hardening
- Sources: A§3.15

## QUICK-11 — CAPTCHA on public forms (blocker)

Every public form has a CAPTCHA.

- Test: The ABUSE-06 test passes.
- Phase: Hardening
- Sources: A§3.15

## QUICK-12 — Admin log unchangeable (blocker)

Admin actions are logged in a log nobody can change.

- Test: The ADMIN-09 test passes.
- Phase: Hardening
- Only for: facets admin
- Sources: A§3.15

## QUICK-13 — Buckets private (blocker)

Storage buckets are private.

- Test: The bucket settings show public access off.
- Phase: Hardening
- Sources: A§3.15

## QUICK-14 — Admin pages hidden (blocker)

Admin pages look missing without a staff session and are checked on the server.

- Test: The ADMIN-02 test passes.
- Phase: Hardening
- Only for: facets admin
- Sources: A§3.15

## QUICK-15 — Packages updated (blocker)

Vulnerable packages are updated and scans run in CI.

- Test: The CORE-09 scan is clean.
- Phase: Hardening
- Sources: A§3.15

## QUICK-16 — Uploads checked by content (blocker)

Upload types are checked by content.

- Test: The UPLOAD-01 test passes.
- Phase: Hardening
- Only for: facets uploads, ugc
- Sources: A§3.15

## QUICK-17 — Security headers (blocker)

Security headers on every response.

- Test: The CORE-06 check passes.
- Phase: Hardening
- Sources: A§3.15

## QUICK-18 — Webhook signatures (blocker)

Webhook signatures are verified.

- Test: The PAY-03 test passes.
- Phase: Hardening
- Only for: facets payments-one-time, subscriptions
- Sources: A§3.15

## QUICK-19 — JWT and sessions (blocker)

JWTs are verified, sessions expire and revocation is decided.

- Test: The AUTH-03 and SESSION-01 tests pass.
- Phase: Hardening
- Sources: A§3.15

## QUICK-20 — Bots limited (blocker)

Bot and fake accounts are limited.

- Test: The ABUSE-07 bot test passes.
- Phase: Hardening
- Sources: A§3.15

## QUICK-21 — Subscriptions and refunds (blocker)

Subscriptions move only on verified events and the refund rule is written once.

- Test: The SUBS-01 and PAY-08 tests pass.
- Phase: Hardening
- Only for: facets subscriptions
- Sources: A§3.15
