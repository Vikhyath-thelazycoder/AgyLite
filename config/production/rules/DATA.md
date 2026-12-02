<!-- Generated from config/production/requirements.yaml by `agylite registry cards`. Do not edit. -->
# DATA — Data model

Applies — not applicable: static-site, cli-or-library, browser-extension; with facet accounts, ugc: content-site; always: web-app, ecommerce, marketplace, mobile-app, api-service.
Not applicable when: no database; recheck if a database is added.

## DATA-01 — Data model basics (blocker)

Owner ID on every row, foreign keys with chosen delete rules, status checks, indexes on hot lookups, UTC timestamps and money as integers in the smallest unit.

- Test: A schema review checklist is filled per table; a test asserts money columns are integers.
- Phase: Accounts
- Sources: A§11

## DATA-02 — No N+1 queries

No query inside a loop over rows; list endpoints load related data in one go.

- Test: A test counts queries per list endpoint and fails above a fixed number.
- Phase: Core features
- Sources: B#2

## DATA-03 — Connection pooling

Connections are pooled and sized to the database's limit; serverless code uses the provider's pooler.

- Test: A load test at launch traffic shows no connection errors and the pool size is documented.
- Phase: Foundations
- Sources: B#3

## DATA-04 — Migrations with an undo (blocker)

Every migration has a written undo or forward fix tried on staging, and works with old and new code (expand, move, contract).

- Test: The migration pull request shows the undo run on staging.
- Phase: Foundations
- Sources: B#5, A§11, A§6.4

## DATA-05 — Locked changes for scarce things (blocker)

Stock, seats, balances, allowances, coupons and bookings change in one transaction with a row lock or a conditional update.

- Test: 20 parallel requests for the last unit succeed once.
- Phase: Accounts
- Refs: A06
- Sources: B#9, B#10, A§3.16

## DATA-06 — Uniqueness in the database (blocker)

Email, handle, order number, idempotency key and webhook event ID are unique in the database, not only in code.

- Test: A schema check lists the unique constraints; a duplicate insert fails.
- Phase: Accounts
- Sources: B#11

## DATA-07 — Soft delete never blocks erasure

Soft delete only for business records with a purge job; personal data is still hard-deleted on erasure requests.

- Test: An erasure request removes personal fields from soft-deleted rows too.
- Phase: Accounts
- Sources: B#13

## DATA-08 — Backups with agreed targets (blocker)

Recovery time and acceptable data loss are agreed, with automatic backups and point-in-time recovery where needed.

- Test: The targets are in the decisions log and the backup console shows the schedule.
- Phase: Foundations
- Decision (recovery-targets): What recovery time and acceptable data loss do you need?
- Sources: A§3.9, A§11

## DATA-09 — Restore drill keeps deleted accounts deleted (blocker)

A restore drill runs in isolation and reapplies deletion records before logins, jobs, payments or posting start.

- Test: The drill log shows a deleted test account still deleted after restore.
- Phase: Hardening
- Sources: A§3.9, A§4.6

## DATA-10 — Media in immutable keys with a separate copy

Media is stored under immutable keys with a separately recoverable copy.

- Test: The storage config shows versioning or a second copy; a restore of one file is tried.
- Phase: Accounts
- Only for: facets uploads
- Sources: A§3.9

## DATA-11 — Fetch only what a screen shows

Screens fetch only their rows, never SELECT * into the browser or whole tables.

- Test: Network panel review of the main screens shows paginated, field-limited responses.
- Phase: Core features
- Sources: A§5

## DATA-12 — Query plans checked at target size

Hot lookups are indexed, no ORDER BY random() or full-table COUNT(*) on large tables, and query plans are checked at target size.

- Test: EXPLAIN output for the top queries at seeded target size shows index use.
- Phase: Hardening
- Sources: A§6.3
