# engineering/database — Database design

Tables, types, constraints, indexes and vector search — Postgres first, MySQL and MariaDB covered.

- **Use when:** database schema, data model, postgres, postgresql, mysql, mariadb, pgvector, sql index
- **Activation:** on-demand · priority 50 · context L2
- **Needs:** runtime none; codebase analysis first
- **Loads:** 7 bundled files; entry points: design-postgres-tables, mysql-patterns, pgvector-semantic-search, postgres-hybrid-text-search, postgres-patterns
- **Done means:** each index matches a query that exists · constraints hold in a test with bad rows · EXPLAIN shows the new index in use
- **Related:** engineering/migration, engineering/backend · **Fallback:** —
