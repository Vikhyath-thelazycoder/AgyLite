<!-- Generated from config/production/requirements.yaml by `agylite registry cards`. Do not edit. -->
# API — Public API

Applies — not applicable: static-site, content-site, mobile-app, cli-or-library, browser-extension; with facet public-api: web-app, ecommerce, marketplace; always: api-service.
Not applicable when: no API offered to others; recheck if customers or partners call the API.

## API-01 — API keys done right (blocker)

Keys are shown once, stored hashed, scoped and rotatable, with a prefix secret scanners recognise.

- Test: The key table holds hashes only; a revoked key is refused.
- Phase: Core features
- Sources: C:general

## API-02 — Per-key quotas (blocker)

Each key has quotas and limits with 429 and Retry-After, and customers can see their usage.

- Test: A key past its quota gets 429; the usage page shows the count.
- Phase: Core features
- Refs: API4
- Sources: A§3.6

## API-03 — OpenAPI in sync and fuzzed (blocker)

The OpenAPI description matches the routes and is fuzzed with unexpected inputs.

- Test: Schemathesis runs against staging with no server error.
- Phase: Hardening
- Sources: A§3.12

## API-04 — Versioning and deprecation

The version is in the path or a header; deprecations send Deprecation and Sunset headers with a written notice period.

- Test: A deprecated route returns both headers.
- Phase: Core features
- Sources: B#71, C:general

## API-05 — Outbound webhooks signed and safe (blocker)

Webhooks to customers are signed with HMAC and a timestamp, retried with backoff, carry event IDs, verify the endpoint first and never call private addresses.

- Test: A delivery to a private address is refused; a customer verifies the signature with the documented code.
- Phase: Core features
- Sources: A§3.5, C:general
