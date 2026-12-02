<!-- Generated from config/production/requirements.yaml by `agylite registry cards`. Do not edit. -->
# ATK — The 20-attack checklist

Applies — not applicable: static-site, cli-or-library, browser-extension; with facet accounts: content-site; always: web-app, ecommerce, marketplace, mobile-app, api-service.
Not applicable when: no server with accounts; recheck if accounts or server routes are added.

## ATK-01 — HTTP/2 Rapid Reset (blocker)

Serve only through an edge that absorbs it and never expose an origin.

- Test: The origin is unreachable directly; the edge's HTTP/2 protection is on.
- Phase: Hardening
- Sources: A§3.10

## ATK-02 — 72-byte bcrypt cut-off (blocker)

Never hash a username and password joined; let the auth provider hash passwords.

- Test: The AUTH-09 test passes.
- Phase: Hardening
- Sources: A§3.10

## ATK-03 — SAML bypass

No SAML unless needed; if added use a maintained library and test signature wrapping.

- Test: No SAML endpoint exists, or the wrapping test is refused.
- Phase: Hardening
- Sources: A§3.10

## ATK-04 — nOAuth email spoofing (blocker)

Link identities only on a provider-verified email and identify staff by user ID.

- Test: The AUTH-15 and AUTH-05 tests pass.
- Phase: Hardening
- Refs: A07
- Sources: A§3.10

## ATK-05 — GraphQL alias brute force (blocker)

Unused GraphQL endpoints are off; used ones have cost limits and per-operation rate limits.

- Test: An aliased batch of 100 sign-in attempts is refused.
- Phase: Hardening
- Sources: A§3.10

## ATK-06 — 2FA code replay (blocker)

Each code works once and 5 tries lock.

- Test: The AUTH-04 replay test passes.
- Phase: Hardening
- Sources: A§3.10

## ATK-07 — ReDoS (blocker)

No regex built from user input; input length capped before any regex; linear-time patterns.

- Test: A catastrophic-backtracking input returns within the timeout.
- Phase: Hardening
- Sources: A§3.10

## ATK-08 — JWT algorithm confusion (blocker)

Fixed algorithm list and asymmetric keys; always verify.

- Test: The AUTH-03 algorithm tests pass.
- Phase: Hardening
- Refs: A07
- Sources: A§3.10

## ATK-09 — Request smuggling (blocker)

No chain of the project's own proxies in front of the app.

- Test: The architecture shows one edge and the app; a smuggling probe on staging fails.
- Phase: Hardening
- Sources: A§3.10

## ATK-10 — Cache poisoning (blocker)

Cache only public HTML keyed on the right headers; private pages no-store.

- Test: An unkeyed-header probe does not change the cached page.
- Phase: Hardening
- Sources: A§3.10

## ATK-11 — Spoofed IP header (blocker)

Client address only from the edge's header; limits also per account and email.

- Test: The ABUSE-02 test passes.
- Phase: Hardening
- Sources: A§3.10

## ATK-12 — Views bypassing row security (blocker)

Views run as the caller and row security tests cover views and functions.

- Test: The AUTHZ-02 test passes.
- Phase: Hardening
- Refs: A01
- Sources: A§3.10

## ATK-13 — Predictable tokens (blocker)

Cryptographic randomness for every token, ID and code.

- Test: The CORE-21 lint passes.
- Phase: Hardening
- Refs: A04
- Sources: A§3.10

## ATK-14 — Timing attack (blocker)

Constant-time comparison for every secret, signature and key hash.

- Test: A code search finds no plain equality on secrets.
- Phase: Hardening
- Sources: A§3.10

## ATK-15 — Padding oracle (blocker)

Authenticated encryption only (AES-256-GCM) and never CBC.

- Test: A code search finds no CBC mode.
- Phase: Hardening
- Refs: A04
- Sources: A§3.10

## ATK-16 — Prototype pollution (blocker)

Schemas drop unknown keys and refuse __proto__; no deep merge of request JSON.

- Test: The SERVER-03 test passes.
- Phase: Hardening
- Sources: A§3.10

## ATK-17 — Template injection (blocker)

Logic-less templates that escape everything and raw HTML off.

- Test: A template-syntax payload renders as text.
- Phase: Hardening
- Refs: A05
- Sources: A§3.10

## ATK-18 — XXE (blocker)

Parse no XML, or turn off external entities and DTDs.

- Test: An XXE payload to any XML parser reads nothing.
- Phase: Hardening
- Sources: A§3.10

## ATK-19 — WebSocket hijack (blocker)

No sockets unless needed; if used check Origin and the session on connect.

- Test: A socket from a foreign Origin is refused.
- Phase: Hardening
- Sources: A§3.10

## ATK-20 — Unicode lookalikes (blocker)

NFKC plus confusable-skeleton comparison and plain ASCII staff emails.

- Test: The AUTH-08 test passes.
- Phase: Hardening
- Sources: A§3.10
