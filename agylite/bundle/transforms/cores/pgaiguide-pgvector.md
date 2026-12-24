> **Agylite:** when users may only see some rows, the access filter belongs in the same query as the vector search, never after it. For the whole answer pipeline (chunks, prompts, citations) load `agylite context engineering/rag`.

# Vector search in PostgreSQL with pgvector (core)

This covers storing and searching embeddings, not choosing the model or cutting text into pieces; both affect quality more
than the index does. Needs pgvector 0.8 or later (`SELECT extversion FROM pg_extension WHERE extname = 'vector'`).

## Default setup

```sql
CREATE EXTENSION IF NOT EXISTS vector;
CREATE TABLE items (
  id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  contents TEXT NOT NULL,
  embedding halfvec(1536) NOT NULL   -- your model's dimension, the same everywhere
);
CREATE INDEX ON items USING hnsw (embedding halfvec_cosine_ops);   -- after the first bulk load

SET hnsw.ef_search = 100;
SELECT id, contents FROM items ORDER BY embedding <=> $1::halfvec(1536) LIMIT 10;
```

- `halfvec` halves storage with almost no loss. HNSW with its defaults (`m = 16`, `ef_construction = 64`); IVFFlat only when
  memory or constant rewrites rule HNSW out.
- **The operator must match the index:** `halfvec_cosine_ops` with `<=>`, `halfvec_l2_ops` with `<->`. Otherwise the index is
  not used.
- The index is used only with `ORDER BY` the distance plus `LIMIT`. Cast the query vector explicitly.
- Same model for stored text and queries. Store the model's name; changing it means embedding everything again.
- `embedding NOT NULL` means the embedding exists before the insert. If a job fills it later, allow NULL and skip those rows
  in the search. No zero vectors with cosine distance.
- On a live table: `CREATE INDEX CONCURRENTLY`.

## Filters: the usual cause of missing results

HNSW finds the nearest rows first and filters afterwards, so a selective `WHERE` can return fewer rows than `LIMIT`, or none.

| The filter | Do this |
|---|---|
| Matches few rows (under about 10,000) | B-tree index on the filter column; PostgreSQL filters first, then sorts exactly |
| Selective, many rows | `SET hnsw.iterative_scan = relaxed_order;`, then raise `hnsw.max_scan_tuples` if still short |
| A handful of fixed values | One partial HNSW index per value |
| Many values or tenants, large table | Partition by the filter column |

Test with the smallest tenant, not the largest.

## Tuning, in this order

1. Measure recall: run the same query with `SET LOCAL enable_indexscan = off` for the exact answer and compare.
2. Raise `hnsw.ef_search` (40 is the default, 100 a good start, 200 to 400 slower and closer to exact). It must be at least
   the `LIMIT`. Set it with `SET LOCAL` in a transaction, so a pooled connection does not keep it.
3. Raise `m` or `ef_construction` only when recall stops improving and memory allows; it means a rebuild.
4. Slow with an idle CPU means the index no longer fits in memory. Roughly 2 to 3 million 1536-dimension `halfvec` rows fit in
   16 GB. Add memory or partition first; binary quantization with re-ranking is the last step.

Below about 100,000 rows an exact search without an index may be fast enough: measure first.

## Loading and upkeep

- Load with `COPY`, then build the index with a larger `maintenance_work_mem` and parallel workers.
- `VACUUM` after many updates or deletes; `REINDEX CONCURRENTLY` if search gets slower after heavy change.

| Symptom | Likely cause |
|---|---|
| Index not used (`EXPLAIN`) | No `ORDER BY` with `LIMIT`, the wrong operator, or a missing cast |
| Too few results with a filter | See Filters |
| Poor results without a filter | `ef_search` too low, or a different model for the query |
| Memory errors | Index larger than memory |

## Finish line

- `EXPLAIN (ANALYZE, BUFFERS)` shows the vector index on a realistic number of rows, or the reply says why there is none.
- A filtered query for a small group returns the full `LIMIT` when enough rows exist.
- One user cannot get another user's rows: the filter is inside the query and has a test.
- Recall was compared with the exact search on real queries, or the reply says it was not.

## Sections (same folder)

- `SKILL-setup.md`: default setup, core and type rules in full.
- `SKILL-indexes.md`: HNSW parameters, IVFFlat. Read before changing index settings.
- `SKILL-memory.md`: quantization, memory sizes, binary quantization with re-ranking, settings by size.
- `SKILL-filters.md`: every filter method with SQL. Read when a search has a `WHERE`.
- `SKILL-operate.md`: bulk loading, upkeep, monitoring queries, symptoms and fixes.
