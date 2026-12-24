> **Agylite:** this is for PostgreSQL. On another database keep the modelling rules (normalise, constraints, an index per real query) and take types and syntax from that engine: `agylite skill load ecc/mysql-patterns` for MySQL or MariaDB, its own documentation for the rest. A change to a table that holds data needs a migration: `agylite skill load ecc/database-migrations`.

# PostgreSQL table design (core)

Look first at the existing tables, the migration tool and the naming style, and follow them. Then list the questions the app
will ask the data: the indexes come from that list.

## Rules

- **Normalise first (3NF).** Copy data into a second table only for a read that was measured as slow.
- **Primary key:** `BIGINT GENERATED ALWAYS AS IDENTITY`. Use `UUID` when ids are created in several places or must not be
  guessable: `uuidv7()` on PostgreSQL 18, else `gen_random_uuid()`. Gaps in ids are normal. Logs and events may need no key.
- **`NOT NULL`** wherever a value is required, with a `DEFAULT` for common ones.
- **Every foreign key** states `ON DELETE` on purpose and gets its own index: PostgreSQL does not create one.
- **Rules live in the database:** `CHECK`, `UNIQUE`, `EXCLUDE`. A `CHECK` passes on NULL, so add `NOT NULL` too.
- `snake_case` names, never quoted.

## Types

| For | Use | Not |
|---|---|---|
| Text | `TEXT`, with `CHECK (length(col) <= n)` for a limit | `varchar(n)`, `char(n)` |
| Money, exact numbers | `NUMERIC(p,s)` and a currency column if there are several | `money`, floats |
| A moment | `TIMESTAMPTZ` | `timestamp`, `timetz`, `timestamptz(0)` |
| A day | `DATE` | a timestamp |
| Whole numbers | `BIGINT`; `INTEGER` when space matters | `serial` |
| True or false | `BOOLEAN NOT NULL` | text flags |
| A status that will change | `TEXT` with `CHECK`, or a lookup table | `ENUM` (only for lists that never change) |
| A period | `tstzrange`, bounds `[)` | two loose columns when overlap matters |
| Optional, varying fields | `JSONB`, for those only | JSONB for the core relations |
| Many of something | a second table; `TEXT[]` for simple tags | comma-separated text |
| Places | PostGIS | built-in `POINT` |

## Constraints worth knowing

- `UNIQUE` allows many NULLs. `NULLS NOT DISTINCT` (PostgreSQL 15 and later) allows one.
- Email that ignores case: `CREATE UNIQUE INDEX ON users (lower(email))`, and query with `lower(email)`.
- No double booking: `EXCLUDE USING gist (room_id WITH =, period WITH &&)`, with the `btree_gist` extension.
- Unique among live rows only: a partial unique index, `WHERE deleted_at IS NULL`. `ON CONFLICT` must repeat that condition.
- Per-user access in the database: row-level security. Test it as the application's role; owners bypass it unless forced.

## Indexes: one per real query

- **B-tree** by default. In `(a, b)` put the columns compared with `=` first, then the range or sort column. An index on
  `(a, b)` also serves `a` alone, not `b` alone.
- **Partial** for a hot subset (`WHERE status = 'pending'`), **expression** when the query wraps the column, `INCLUDE` to
  answer from the index alone.
- **GIN** for JSONB containment, arrays and full text; **GiST** for ranges; **BRIN** for huge tables in time order.
- For one JSONB field that is filtered or sorted, use a generated column with a B-tree index.
- Each index slows writes. Do not add one no query uses.

## Large or busy tables

- Partition only beyond about 100 million rows, or to drop old data by date, and only when queries filter on that key. A
  unique constraint must then contain the partition key.
- Many updates: keep hot columns in their own table, avoid indexing them, `fillfactor = 90`.
- Many inserts: few indexes, `COPY` or multi-row inserts.
- Changing a live table: `CREATE INDEX CONCURRENTLY` (outside a transaction). A volatile default such as
  `gen_random_uuid()` rewrites the whole table; a constant or `now()` does not.

## Example

```sql
CREATE TABLE orders (
  order_id   BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  user_id    BIGINT NOT NULL REFERENCES users(user_id) ON DELETE RESTRICT,
  status     TEXT NOT NULL DEFAULT 'pending' CHECK (status IN ('pending','paid','cancelled')),
  total      NUMERIC(12,2) NOT NULL CHECK (total >= 0),
  created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX ON orders (user_id, created_at DESC);
```

## Finish line

- The schema runs on an empty database of the project's version, through its migration tool, or the reply says it was not run.
- Every foreign key has an index and a chosen `ON DELETE`; every index names the query it serves.
- Bad rows are refused: a test or a tried insert for each important constraint.
- The reply states what you assumed about the data and what would change the design.

## Sections (same folder)

- `SKILL-types.md`: rules, surprises and every data type in full. Read for a type not in the table.
- `SKILL-constraints.md`: table kinds, row-level security, all constraints.
- `SKILL-indexes.md`: every index type, and partitioning. Read before partitioning.
- `SKILL-workloads.md`: update-heavy, insert-heavy, upserts, safe changes to live tables.
- `SKILL-jsonb.md`: generated columns, extensions, JSONB indexes. Read before indexing JSONB.
- `SKILL-examples.md`: users, orders and a JSONB profile.
