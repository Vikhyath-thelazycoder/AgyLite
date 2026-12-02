<!-- Generated from config/production/requirements.yaml by `agylite registry cards`. Do not edit. -->
# SESSION — Sessions

Applies — not applicable: static-site, api-service, cli-or-library, browser-extension; with facet accounts: content-site; always: web-app, ecommerce, marketplace, mobile-app.
Not applicable when: no browser or app sessions; recheck if people sign in.

## SESSION-01 — Revocation scope decided (blocker)

Write down which APIs also check that the session still exists on every call; at least payments, plan changes, account and security settings, OAuth connect, export, deletion and every staff API.

- Test: A token copied before sign-out is refused by every listed API; the decision is in the decisions log.
- Phase: Accounts
- Decision (revocation-scope): Which APIs must refuse a signed-out session at once, and is a copied token acceptable on ordinary reads until it expires?
- Sources: A§3.1

## SESSION-02 — Session lengths decided (blocker)

Customer and staff session lengths are decided separately from token expiry, with idle and total limits.

- Test: The decision is logged and a test of each limit ends the session when passed.
- Phase: Accounts
- Decision (session-lengths): How long may customer and staff sessions stay idle, and is there a total limit?
- Sources: A§3.1

## SESSION-03 — Idle means the person did something (blocker)

last_active_at is recorded from requests the person started, at most once a minute (staff) or hour (customers); refreshes and marked background requests never count; a job ends idle sessions.

- Test: A tab that only polls is signed out after the idle limit.
- Phase: Accounts
- Sources: A§3.1

## SESSION-04 — Staff limits enforced by the app (blocker)

When staff need different lengths than customers, staff idle and total time are checked in the app on every staff call.

- Test: A staff session past its idle limit gets 401 on a staff API while a customer session of the same age works.
- Phase: Accounts
- Only for: facets admin
- Sources: A§3.1

## SESSION-05 — No-store on signed-in pages; full sign-out (blocker)

Signed-in pages send Cache-Control private, no-store; sign-out clears cookies and local storage and ends the session on the server.

- Test: After sign-out the back button shows no account data; the server rejects the old session.
- Phase: Accounts
- Sources: A§3.1

## SESSION-06 — Session fixation (blocker)

A new session ID is issued after sign-in and after any privilege change.

- Test: The session cookie value differs before and after sign-in.
- Phase: Accounts
- Sources: A§3.1

## SESSION-07 — Session list and sign-out everywhere

A sessions list, sign out this device or everywhere, other sessions ended after a password or email change, and a new-device email.

- Test: Changing the password ends the session in a second browser.
- Phase: Accounts
- Sources: A§3.1

## SESSION-08 — Cookie flags (blocker)

Session cookies are Secure, HttpOnly and SameSite=Lax (Strict for staff).

- Test: The cookie inspector shows the three flags.
- Phase: Accounts
- Sources: A§3.1
