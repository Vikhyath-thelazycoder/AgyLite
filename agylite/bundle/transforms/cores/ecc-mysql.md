# MySQL and MariaDB (core)

## Check the engine first

`SELECT VERSION();` tells MySQL from MariaDB. They differ:

- **Upsert:** MySQL 8.0.19 and later uses a row alias (`VALUES (…) AS new ON DUPLICATE KEY UPDATE x = new.x`) and has deprecated
  `VALUES(col)`. MariaDB, or a mix of both, uses `VALUES(col)`.
- Replication status is `SHOW REPLICA STATUS` in newer versions, `SHOW SLAVE STATUS` in older ones.
- JSON, `SKIP LOCKED` and online schema change also depend on the version: check before you use one.

Then read the existing tables, indexes and migrations, and follow their style.

## Tables

| For | Use | Not |
|---|---|---|
| Id | `BIGINT UNSIGNED AUTO_INCREMENT` | `INT` on a table that can pass 2 billion rows |
| Public id | `BINARY(16)` for a UUID | `VARCHAR(36)` as the primary key of a busy table |
| Money | `DECIMAL(15,2)` | `FLOAT`, `DOUBLE` |
| Text | `utf8mb4` | `utf8`, which cannot store every character |
| Time | `DATETIME` in UTC, set by one rule across the app | assuming it stores a time zone |
| A status that changes | `VARCHAR` with a check, or a lookup table | `ENUM` |

InnoDB, `NOT NULL` by default, foreign keys indexed. JSON only for extra data: a JSON field you filter on becomes a generated
column with an index; owner, tenant and lifecycle fields stay real columns.

## Indexes and queries

- In a composite index put the columns compared with `=` first, then the range or sort column:
  `(account_id, status, created_at)` serves `WHERE account_id = ? AND status = ? ORDER BY created_at`.
- Run `EXPLAIN` before and after. Look for `type: ALL` on a large table, `key: NULL`, a very high `rows`, `Using temporary` and
  `Using filesort`. `EXPLAIN ANALYZE` runs the query: not on production without a yes.
- Do not add an index blindly: each one costs writes, memory and migration time. Check that an existing one cannot be extended.
- Pages: keyset, not a deep `OFFSET`: `WHERE (created_at, id) < (?, ?) ORDER BY created_at DESC, id DESC LIMIT 50`, with an
  index on `(created_at, id)`.
- Name the columns; no `SELECT *` on busy paths. Always bind parameters.

## Transactions and locks

- Keep them short. No HTTP call inside one.
- Lock rows in the same order everywhere (`ORDER BY id … FOR UPDATE`), and index the columns that `UPDATE` and `DELETE` search
  on, or they lock far more rows than they change.
- On a deadlock retry the whole transaction, a few times at most. Read `SHOW ENGINE INNODB STATUS` soon: the next one
  overwrites it.
- Queue worker: `SELECT … WHERE status = 'pending' ORDER BY created_at LIMIT 1 FOR UPDATE SKIP LOCKED`, then mark it in the same
  transaction. `SKIP LOCKED` is for queues only, never for balances or stock.
- After a write, read from the primary. Replicas lag: no permission checks, checkout or repeat-key checks on them.

## Connections and access

- Recycle pooled connections before the server's `wait_timeout` (240 s for a timeout of 300) and test them before use. All app
  instances together must stay under `max_connections`.
- The app's user gets `SELECT, INSERT, UPDATE, DELETE` on its own database, over TLS; migrations use another user. Never
  `ALL PRIVILEGES`, and never edit `mysql.user` directly.
- Passwords come from the secret store, not from code or examples.

## Changing a live table

A change to a table with data needs a migration plan: `agylite skill load ecc/database-migrations`. Ask before you run anything
on production, including `SET GLOBAL`.

## Finish line

- The reply names the engine and version, and whether you checked or assumed them.
- `EXPLAIN` output before and after for each query you tuned, on realistic data, or a clear statement that it was not run.
- The exact SQL, how to undo it, and what it locks while it runs.
- The most serious correctness, locking and security problems come first in a review.

## Sections (same folder)

- `SKILL-schema.md`: version differences, a full table, indexing and `EXPLAIN` signals.
- `SKILL-queries.md`: both upsert forms, keyset pages, JSON, full-text search.
- `SKILL-transactions.md`: transfers, deadlocks, a queue worker.
- `SKILL-pools.md`: SQLAlchemy and `mysql2` pools. Read before setting up a pool.
- `SKILL-operate.md`: diagnostics, replication, users, server settings, wrong patterns, review output.
