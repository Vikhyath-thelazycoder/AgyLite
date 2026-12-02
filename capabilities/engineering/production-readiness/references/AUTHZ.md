<!-- Generated from config/production/requirements.yaml by `agylite registry cards`. Do not edit. -->
# AUTHZ — Authorization

Applies — not applicable: static-site, cli-or-library, browser-extension; with facet accounts: content-site; always: web-app, ecommerce, marketplace, mobile-app, api-service.
Not applicable when: no per-user data; recheck if accounts or per-user data are added.

## AUTHZ-01 — Two locks on data (blocker)

The API checks identity, ownership, plan and role on every request and the database's row-level security repeats ownership.

- Test: The cross-account matrix (AUTHZ-06) passes through the API and through direct database calls.
- Phase: Accounts
- Refs: A01, ASVS-V8
- Sources: A§2, A§3.2

## AUTHZ-02 — Views and functions respect row security (blocker)

Every view runs as the caller and privileged functions live in a schema the public API cannot reach.

- Test: An RLS test reads each view and function as another user and gets nothing.
- Phase: Accounts
- Refs: A01
- Example: Postgres security_invoker = true
- Sources: A§3.2, A§3.10

## AUTHZ-03 — Bypassing endpoints turned off (blocker)

Database features that bypass the API, such as an auto-generated public GraphQL endpoint, are off unless used and protected.

- Test: A request to the auto-generated endpoint returns 404 or is refused.
- Phase: Accounts
- Example: Supabase pg_graphql off
- Sources: A§3.2, A§3.10

## AUTHZ-04 — Server-set fields never from the body (blocker)

user_id, plan, role, status, balance and price are set by the server and never read from the request body.

- Test: A mass-assignment test adds each field to every write route and the stored value is unchanged.
- Phase: Accounts
- Refs: API3, A01
- Sources: A§3.2, A§3.2a

## AUTHZ-05 — Least-privilege staff and workers (blocker)

Staff roles are least privilege, support staff see account context without tokens, secrets or card data, and workers use scoped service credentials.

- Test: A support account's view of a customer shows no token, secret or card field; the worker credential cannot read unrelated tables.
- Phase: Accounts
- Sources: A§3.2

## AUTHZ-06 — Cross-account test matrix (blocker)

User A tries to read, change and delete every object of user B through the API, direct database calls, signed links and background jobs.

- Test: The matrix suite runs in CI and every attempt fails with the same not-found reply.
- Phase: Accounts
- Refs: A01, API1
- Sources: A§3.2

## AUTHZ-07 — Logged-out public-key test (blocker)

Signed out, with the public database key from the browser, nobody can read or write any table, view or function.

- Test: The public-key suite reads and writes nothing.
- Phase: Accounts
- Refs: A01
- Sources: A§3.2, A§3.13

## AUTHZ-08 — Staff APIs check the role on every call (blocker)

Every staff API reads the role from the staff table on every call.

- Test: Removing the role mid-session makes the next staff call fail.
- Phase: Accounts
- Only for: facets admin
- Refs: API5
- Sources: A§3.2a, A§3.8
