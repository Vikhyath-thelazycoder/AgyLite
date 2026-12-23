# 26 — Backend and AI gaps (Step 6)

Date: 2026-12-23 · Decision: D-061 · Status: **group 1 (backend at scale) bundled** (bundle 796f10170c60), unreleased.
Later groups of Step 6 get their own section here.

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
