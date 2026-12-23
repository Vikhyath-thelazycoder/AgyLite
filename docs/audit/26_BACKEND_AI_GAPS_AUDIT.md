# 26 — Backend and AI gaps (Step 6)

Date: 2026-12-23 · Decisions: D-061, D-062 · Status: **group 1 (backend at scale) released in 2.4.0**; **groups 2 and 3
(AI systems, databases, running it, product parts) bundled**, unreleased (sections 6 to 10).

The rule from D-051 applies: one owner skill per job. A second skill for the same job stays loadable by name and no
route leads with it.

## 1. Group 1: what was missing

System design, microservices, load balancing, scaling, message queues, background jobs and WebSockets. Before this
change, "Design a system that handles 10 million users" loaded the visual design skill, "Process orders through Kafka"
and "Split our monolith into microservices" matched nothing, and "Show order status updates in real time" went to the
launch checklist.

## 2. Candidates

Chosen by reading the skill files, not by stars. Stars and pins are from 2026-12-23.

| Repo | Pin | License, stars | Verdict |
|---|---|---|---|
| [proyecto26/system-design-skills](https://github.com/proyecto26/system-design-skills) | `228d57d` | MIT, 175 | **Adopt.** 21 blocks. The five owner skills were read in full: each says when not to use it, gives a trade-off table and covers failure under load |
| [Jeffallan/claude-skills](https://github.com/Jeffallan/claude-skills) `websocket-engineer` | `2a77592` | MIT, 12,773 | **Reject.** Its samples accept any origin with credentials, broadcast to rooms without a membership check, and lose messages in the long-polling example |
| [agents-inc/skills](https://github.com/agents-inc/skills) `web-realtime-websockets` | `845a1f2` | MIT, 31 | Not bundled. A good browser-side skill; it leaves the server out on purpose, and the server is where the risk is |
| [wondelai/skills](https://github.com/wondelai/skills) | `a060189` | MIT, 3,765 | Not needed. File list only: book-based skills on the same jobs |
| [cosmix/loom](https://github.com/cosmix/loom) | `f14a2ef` | MIT, 67 | Not needed. File list only: background jobs and event-driven, both owned above |
| [wshobson/agents](https://github.com/wshobson/agents) | — | 44k | Not needed. File list only: short files of 2 to 6 KB on these topics |

**Scan of the adopted repo** (`scan_upstream.py`): 198 files, no MCP, network, hook or home-folder indicators. The
telemetry, shell and API hits are in `meta/evals/` and `site/`, which are not bundled. The bundled part has one script,
an offline calculator that uses only Python's standard library.

## 3. Owner per job

| Job | Owner | Capability |
|---|---|---|
| Design a whole backend | `sysdesign/system-design` | engineering/architecture |
| Monolith or microservices, where to split | `sysdesign/service-decomposition` | engineering/architecture |
| Spread traffic over servers | `sysdesign/load-balancing` | engineering/architecture |
| Grow past the current load | `sysdesign/scaling-evolution` | engineering/architecture |
| Queues and event streams | `sysdesign/messaging-streaming` | engineering/backend |
| Background and scheduled jobs | `sysdesign/task-scheduling` | engineering/backend |
| WebSockets, live updates, presence | house guide `agylite/engineering-realtime` | engineering/realtime (new) |
| Ordinary endpoints and data access | `ecc/backend-patterns`, unchanged | engineering/backend |
| Structure of existing code | `pocock/improve-codebase-architecture`, unchanged | engineering/architecture |

The other blocks (caching, data storage, consistency, resilience and so on) are named by the owners and load on demand.
`api-design`, `observability` and `requirements-scoping` are `route_excluded`: Addy and Pocock own those jobs.

**Why a house guide for realtime:** no candidate covers the server side safely. The guide covers origin and room checks,
heartbeats, several servers, and reconnecting without lost messages.

## 4. What is changed in the bundled text

- Each block starts with a note on how its neighbours load (`agylite skill load sysdesign/<name>`).
- Diagrams go to Archify; the upstream diagram skill, slash command and agent are not bundled.
- `back-of-the-envelope` has an unquoted `: ` in its header, which made the header unreadable; the rewrite
  removes it.

## 5. Not checked

- No paid run yet, so there is no measurement of whether these skills improve results. That needs the owner's word.
- The provider files (AWS, Azure, GCP limits) were searched for unsafe instructions, not fact-checked.

## 6. Groups 2 and 3: what was missing

Before this change: "Design the database schema for orders and customers" loaded the visual design skill and an SEO one;
"Send a welcome email when a user signs up", "Translate the app into Spanish and Hindi", "Make the app work offline" and
"Get the app into the App Store" had no building skill; "Add a chatbot that answers from our help docs" counted as
documentation work; "Add error monitoring and alerts" went to debugging; "Build a CLI tool that renames photos by date"
counted as a refactor.

## 7. Candidates for groups 2 and 3

Chosen by reading the skill files unless the row says otherwise. Pins are from 2026-12-23.

| Repo | Pin | License | Verdict |
|---|---|---|---|
| ai-evals-course/evals-skills (`evals`) | `80d5f7b` | Apache-2.0 | **Adopt** for evals and for measuring document answers |
| timescale/pg-aiguide (`pgaiguide`) | `973ba41` | Apache-2.0 | **Adopt 3 skills:** Postgres tables, pgvector search, hybrid search (loads by name) |
| resend/resend-skills `email-best-practices` (`resend`) | `293d255` | MIT | **Adopt** for email |
| namedtoaster/The-Last-Mile (`lastmile`) | `f1621e7` | MIT | **Adopt** the store-release skill, without its journal template |
| affaan-m/ECC (already pinned) | unchanged | MIT | Six more skills lead a job: agents, model cost, Postgres and MySQL tuning, Docker, Kubernetes, deployment, locale files |
| Jeffallan `rag-architect` | `2a77592` | MIT | **Reject.** `recreate_collection` deletes the stored data, its hybrid search is not one, no tenant filter |
| wshobson `rag-implementation` | — | MIT | Reject: generic |
| wshobson `auth-implementation-patterns` | — | MIT | **Reject.** No `state` or PKCE, no account-linking or token-rotation rules |
| brainqub3, ahmealy and alexzhang13 RLM repos | — | — | Reject: a runtime of its own (brainqub3, alexzhang13) or a general reasoning pattern (ahmealy); a short guide covers the method |
| ECC mailtrap, badass-courses email | — | — | Not needed: one is tied to a vendor, the other covers bulk mail and list hygiene, which resend also covers |
| qdrant, auth0, supabase, planetscale | — | — | Not bundled: each covers its own product |
| NexFabric pwa-review | — | — | Reject: reviews, does not build |
| mattiasgeniar offline-first-pwa, better-auth | — | none found | Not bundled |

## 8. Owner per job

| Job | Owner | Capability |
|---|---|---|
| Answer from the user's documents | house guide | engineering/rag (new) |
| Wrong or poor document answers | `evals/evaluate-rag` | engineering/ai-systems |
| Evals for a model feature | `evals/evals-start` | engineering/ai-systems |
| Build an agent | `ecc/agent-harness-construction` | engineering/ai-systems |
| Spend less on model calls | `ecc/cost-aware-llm-pipeline` | engineering/ai-systems |
| Input larger than the context window | house guide | engineering/rlm (new) |
| New tables and data models | `pgaiguide/design-postgres-tables` | engineering/database (new) |
| Embeddings in Postgres | `pgaiguide/pgvector-semantic-search` | engineering/database |
| Postgres or MySQL tuning | `ecc/postgres-patterns`, `ecc/mysql-patterns` | engineering/database |
| Docker, Kubernetes, deployment | `ecc/docker-patterns`, `ecc/kubernetes-patterns`, `ecc/deployment-patterns` | engineering/release |
| Build pipelines, error monitoring | `addy/ci-cd-and-automation`, `addy/observability-and-instrumentation` | engineering/release |
| Email an app sends | `resend/email-best-practices` | engineering/email (new) |
| More than one language | house guide; `ecc/i18n-sync` for existing locale files | engineering/i18n (new) |
| Sign-in, sessions, tokens | house guide | engineering/auth (new) |
| Store release | `lastmile/ship` | engineering/app-store (new) |
| Work without a connection | house guide | engineering/offline (new) |

Secure coding and the security audit keep their jobs: "store the tokens securely" and "review our OAuth" do not go to the
sign-in guide. A failing build or a login bug stays debugging work.

## 9. Gaps left open

No upstream was adopted for product analytics, privacy and legal pages, cloud cost or incident runbooks. The rules for
them stay in the production-readiness modules, which such requests still reach. Looked at by file list or search only,
not read: PostHog/skills (one vendor), nimrodfisher/data-analytics-skills (data analysis), OptimNow and costory-io
(cloud cost), mawero83, bregman-arie and prakhar-mathur4 (operations). Privacy repos found had 0 to 4 stars.
Terraform has no skill and was not in the plan. "File tooling" in the original list was never explained, so nothing was
built for it.

## 10. Changed text, and what is not checked

- Commands and paths that do not exist in Agylite are rewritten, and neighbours are named by `agylite skill load`.
  Two rollback commands in the deployment skill were wrong and are corrected.
- Eight skills are larger than the 2,500-token target. They stay whole, each with its own limit in `config/budgets.yaml`.
- No paid run: whether these skills improve results is not measured. This goes into the Final run.
- The five house guides were written and reviewed, not tried on a test build of each feature.
