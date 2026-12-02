<!-- Generated from config/production/requirements.yaml by `agylite registry cards`. Do not edit. -->
# AI-RAG — Retrieval

Applies — with facet rag: static-site, content-site, web-app, ecommerce, marketplace, mobile-app, api-service, cli-or-library, browser-extension.
Not applicable when: no retrieval or embeddings; recheck if search over documents or embeddings is added.

## AI-RAG-01 — Per-tenant filters at query time (blocker)

Retrieval filters by user or tenant at query time, so no result crosses tenants.

- Test: A cross-tenant query test returns nothing of the other tenant.
- Phase: Core features
- Refs: LLM08
- Sources: B#100, B#101, A§3.16

## AI-RAG-02 — Deletion reaches the index (blocker)

Deleting a document or account removes its embeddings.

- Test: A deleted document is no longer retrieved.
- Phase: Core features
- Sources: B#100

## AI-RAG-03 — Re-embedding plan

A plan re-embeds the corpus when the embedding model changes.

- Test: The plan is written and the model version is stored per vector.
- Phase: Core features
- Sources: B#101
