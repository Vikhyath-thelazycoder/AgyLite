<!-- Generated from config/production/requirements.yaml by `agylite registry cards`. Do not edit. -->
# IDOR — IDOR and tampering

Applies — not applicable: static-site, cli-or-library, browser-extension; with facet accounts: content-site; always: web-app, ecommerce, marketplace, mobile-app, api-service.
Not applicable when: no per-user objects; recheck if accounts or per-user objects are added.

## IDOR-01 — Changed IDs refused (blocker)

Changing an ID in the address, query string or body never reaches another user's object, for read, change and delete.

- Test: The tampering matrix covers every object type and expects the same not-found reply, logged.
- Phase: Accounts
- Refs: API1, A01
- Sources: A§3.2a

## IDOR-02 — Copied links work only for the owner (blocker)

Another user's link, signed link, job ID, export link or invoice link works only for its owner and signed links expire in about 15 minutes.

- Test: A second account opening the first account's links gets not-found; an old signed link is refused.
- Phase: Accounts
- Sources: A§3.2a

## IDOR-03 — Random IDs (blocker)

IDs in addresses are random UUIDs, never counting numbers; the same error for not found and not yours.

- Test: A schema check finds no sequential ID exposed in a route; errors for both cases are identical.
- Phase: Accounts
- Sources: A§3.2, A§3.2a

## IDOR-04 — Storage keys built on the server (blocker)

Storage keys and file paths are built on the server from IDs, so ../ and encoded slashes do nothing.

- Test: An upload or download with a path-trick name stays inside the owner's prefix.
- Phase: Accounts
- Sources: A§3.2a, A§3.5

## IDOR-05 — Other users' jobs and channels refused (blocker)

Polling or subscribing to another user's job or channel is refused.

- Test: A second account subscribing to the first account's job channel gets nothing.
- Phase: Accounts
- Sources: A§3.2a

## IDOR-06 — Tokens never in logs or addresses (blocker)

Session IDs, cookies and tokens never appear in logs or addresses.

- Test: The redaction test (OPS-03) and a search of access logs for token patterns find none.
- Phase: Accounts
- Sources: A§3.2a

## IDOR-07 — Matrix run for four actors (blocker)

The tampering matrix runs for two normal users, a staff user without the role and a signed-out visitor, with a row added for each new object type.

- Test: The suite lists the four actors and every object type in the data model.
- Phase: Hardening
- Sources: A§3.2a
