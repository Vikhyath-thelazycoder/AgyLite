# Vikhyath AI Engineering OS v2 — Implementation Plan (living document)

| Field | Value |
|---|---|
| Branch | `feat/v2-os-transformation` (from `main` @ `d77834e`, v1.0.1) |
| Spec | Vikhyath AI Engineering OS Master Build Spec (Updated) |
| Total phases | **28 (P0–P27)** |
| Execution model | Phases are grouped into **8 milestones (M0–M7)** (D-007). Within a milestone, every phase is still tested, verified, committed and updated in this plan. Work stops for user review **only at the end of each milestone**. |
| Hard gate | Spec §64 gate **passed** at the end of M1 (D-025). File-level tasks for P4–P27 are in [FILE_LEVEL_PLAN.md](FILE_LEVEL_PLAN.md); deviations found while building are recorded there as "As built" notes and in the decisions log. |
| Decisions | [docs/audit/21_AUDIT_DECISIONS.md](../audit/21_AUDIT_DECISIONS.md) |
| Amendments | **A-1 (2026-10-05)**: Appllama selective merge (D-034) + local test-first verification, browser/Chrome/screenshot verification disabled by policy (D-035, D-036). Audit: [22](../audit/22_APPLLAMA_AND_VERIFICATION_POLICY_AUDIT.md). Every phase re-evaluated below ("Amendment A-1 — phase reconciliation"). |
| Verification policy | `config/verification.yaml`: **LOCAL TEST-FIRST** for every phase, project and host. Chrome DevTools, browser visual verification and screenshot verification are not part of any phase's verification method. |

Status vocabulary (spec §25): NOT_STARTED · PLANNED · IN_PROGRESS · PARTIALLY_COMPLETE · BLOCKED · READY_FOR_VERIFICATION · VERIFIED · COMPLETED · INTENTIONALLY_DEFERRED

## Milestones (review stops)

| Milestone | Phases | Status |
|---|---|---|
| M0 Baseline | P0 | **COMPLETED** |
| M1 Audit & final plan | P1, P2, P3 (ends at the spec §64 hard gate) | **COMPLETED** (gate passed, D-025) |
| M2 Foundation & bundle | P4, P5, P6, P7 | **COMPLETED** (reviewed; user started M3 on 2026-10-04) |
| M3 The brain | P8, P9, P10, P11, P18 | **COMPLETED** (accepted; user started M4 on 2026-10-10) |
| A-1 Amendment | P0–P3, P5–P8, P10, P11, P18 (built phases amended); P12–P27 plans updated | **COMPLETED** (2026-10-05; accepted with M3) |
| M4 Main domains | P12, P13, P14, P15 | **COMPLETED** (2026-10-10; accepted, user started M5) |
| M5 Specialist domains | P16, P17 | **COMPLETED** (2026-10-10; accepted, user started M6) |
| M6 Hosts | P19, P20, P21, P22 | **COMPLETED** (2026-10-11; accepted) |
| M7 Dashboard & ship | P23, P24, P25, P26, P27 | **COMPLETED** (2026-10-11; awaiting user review and release go-ahead) |

## Phase index

| Phase | Name | Stage | Depends on | Status |
|---|---|---|---|---|
| P0 | Current repository audit | Audit | — | **COMPLETED** |
| P1 | Upstream deep audit (14 repos) | Audit | P0 | **COMPLETED** |
| P2 | Capability, domain & extraction architecture | Audit | P1 | **COMPLETED** |
| P3 | Cross-cutting audits, target architecture, definitive file-level plan — **GATE** | Audit/Plan | P2 | **COMPLETED** |
| P4 | Core runtime & CLI foundation | Build: core | P3 | **COMPLETED** |
| P5 | Provenance & third-party notices | Build: supply | P4 | **COMPLETED** |
| P6 | Upstream bundling (staging → local bundle) | Build: supply | P5 | **COMPLETED** |
| P7 | Capability registry (single source of truth) | Build: core | P6 | **COMPLETED** |
| P8 | Routing engine | Build: core | P7 | **COMPLETED** |
| P9 | Context engine (levels, budget, cache) | Build: core | P8 | **COMPLETED** |
| P10 | Project state, plan index, decision memory | Build: core | P4 | **COMPLETED** |
| P11 | Multi-project isolation | Build: core | P10 | **COMPLETED** |
| P12 | Codebase domain (Graphify) | Build: domain | P9, P11 | **COMPLETED** |
| P13 | Engineering domain (+ lifecycle, completion discipline, project docs) | Build: domain | P12 | **COMPLETED** |
| P14 | Design domain (incl. merged Appllama native-mobile rules, D-034) | Build: domain | P9 | **COMPLETED** |
| P15 | Testing domain + local test-first verification (D-035) | Build: domain | P13 | **COMPLETED** |
| P16 | SEO domain + isolated BeyondSEO runtime | Build: domain | P15 | **COMPLETED** |
| P17 | Media domain (Brag) | Build: domain | P9 | **COMPLETED** |
| P18 | Observability (event model, history) | Build: core | P10 | **COMPLETED** |
| P19 | Claude Code adapter | Build: hosts | P8–P11, P18 | **COMPLETED** (files) |
| P20 | Codex adapter | Build: hosts | P19 | **COMPLETED** (files) |
| P21 | Cursor adapter | Build: hosts | P19 | **COMPLETED** (files) |
| P22 | Antigravity adapter | Build: hosts | P19 | **COMPLETED** (files) |
| P23 | Dashboard | Build: UX | P18 | **COMPLETED** |
| P24 | Update & rollback | Build: supply | P6, P7 | **COMPLETED** |
| P25 | Diagnostics & measured benchmarks | Verify | P4–P24 | **COMPLETED** |
| P26 | Documentation & migration guide | Docs | P25 | **COMPLETED** |
| P27 | Full integration, offline & host validation, final report | Verify | all | **COMPLETED** |

Ordering rationale vs. spec §66 anchors (D-004):
- **P4 core foundation is new.** v1.0.1 has no runtime (finding E-1), and every engine needs a package, CLI and test harness to live in.
- **The spec's "upstream audit" is split into P1–P3**, so the §64 gate items (matrices, target architecture, file-level plan) each have a verifiable phase.
- **P10 depends only on P4**, so project state can proceed in parallel with the registry/routing work if desired.

---

## P0 — Current repository audit · COMPLETED (2026-10-03)

| Item | Detail |
|---|---|
| Objective | Establish the factual v1.0.1 baseline before any change (spec §1, §98 steps 1–2). |
| Inputs | Repo @ `d77834e`; user's uncommitted `.claude-plugin/marketplace.json`. |
| Changes | Created branch; `.gitignore` += `.staging/`; added `docs/audit/{00,01,02,03,21}*.md`, `docs/audit/evidence/{phase0-file-inventory.tsv,upstream-staging-snapshot.yaml}`, this plan. `tests/security/test_security.py`: MCP walk now skips gitignored `.staging/` (it failed on `.staging/upstream/uiuxpromax/stack/.mcp.json`, which is upstream audit input, not plugin content). **No runtime file modified.** |
| Also done | Complete upstream snapshots of all 14 repos staged in `.staging/upstream/` (spec §3 staging rule, §98 steps 3–4); HEAD SHAs recorded. free-for-dev excluded and not fetched. |
| Tests | Baseline: unittest 20/20, doctor 50/0, validate 27/0 (with PyYAML). Without PyYAML: fails (E-1). |
| Acceptance criteria | ✔ every tracked file inventoried with hash · ✔ current routing, capability model and host support traced to evidence · ✔ every file classified (provisional) · ✔ gap analysis maps every spec area to a phase · ✔ MCP and free-for-dev status verified · ✔ v1.0.1↔v2 conflicts recorded with decisions. |
| Verification | Evidence files above; commands recorded in 01 §6–8. |
| Rollback | `git switch main && git branch -D feat/v2-os-transformation`; `rm -rf .staging`. |
| Evidence | `docs/audit/01_CURRENT_REPOSITORY_AUDIT.md` §1–11. |

## P1 — Upstream deep audit · COMPLETED (2026-10-03)

| Item | Detail |
|---|---|
| Objective | Audit all 14 complete snapshots per spec §3 steps 1–20 (code, config, scripts, hooks, agents/skills/workflows, plugin manifests, tests, deps, install/update, runtime, host assumptions, license files, network, filesystem, telemetry/background behavior, **MCP presence**). |
| Inputs | `.staging/upstream/*` @ SHAs in `upstream-staging-snapshot.yaml`. |
| Changes | `docs/audit/04_UPSTREAM_REPOSITORY_AUDIT.md` (one section per repo); `10_PROVENANCE_LICENSE_AUDIT.md` (inventory only, non-blocking per D-002); `12_SECURITY_AUDIT.md` (third-party script/hook/network/telemetry findings); `evidence/upstream-file-hashes/<repo>.tsv` (path, bytes, sha256). Pin decision per repo recorded in 21. |
| Dependencies | P0. |
| Tests | Script check: every tracked file of every snapshot appears in its hash TSV; every repo section answers all 20 audit points (or UNKNOWN + why/how/impact per §88). |
| Acceptance criteria | 14/14 repos audited; every MCP surface located; every executable/install/hook mechanism listed with a risk note; pins chosen. |
| Rollback | Docs only; delete files. |
| Known so far | MCP surfaces already seen: ECC (installed plugin exposes chrome-devtools MCP), UI/UX Pro Max (`stack/.mcp.json`: playwright, chrome-devtools, shadcn). Must be excluded from extraction (§2.1). |
| Result | **Done.** 14/14 repos audited (`04_UPSTREAM_REPOSITORY_AUDIT.md`), license inventory (`10_…`), third-party security audit with 16 controls (`12_…`), scanner `tools/audit/scan_upstream.py`, per-file hashes for all 26,588 files (inventory check: 14/14 PASS). Runtimes executed: Unlazy 188/188 ok; UI/UX Pro Max 164/164 OK; Graphify install + update + query OK; BeyondSEO 232/250 (9 browser-extra failures, UNKNOWN to confirm in P3). Pins: D-008. |
| Note | Largest audit phase (≈26k upstream files; OpenDesign alone is 12,940). Hash inventories are generated; reading focuses on executable surfaces, manifests, skills/agents and runtimes. |

## P2 — Capability, domain & extraction architecture · COMPLETED (2026-10-03)

**Result:** 7 domains / 62 capabilities (`tools/audit/domain-model.yaml`); machine-readable extraction rules (`tools/audit/extraction-rules.yaml`) applied to all 26,588 upstream files → **2,644 bundled files (50.7 MB)** after P3's AgentShield exclusion: ADAPT 973, COPY 644, PRESERVE 1,027; REFERENCE 686; EXCLUDE 21,257, each with a reason code. Dependency closure: **0 open gaps** (37 accepted with reasons; 23 closure files added). 37 in-bundle duplicate groups → content-addressed storage in P6. Docs 05–09 written; 05/06 generated by `tools/audit/render_matrix_docs.py`. Review correction: ECC `taste*` skills reclassified (music-video + paid fal.ai).


Produces `05_CAPABILITY_MATRIX.md` (§61), `06_DOMAIN_MAPPING.md` (§5–12), `07_SOURCE_EXTRACTION_MATRIX.md` (COPY/ADAPT/WRAP/REFERENCE/PRESERVE/EXCLUDE per component, §38–39), `08_DUPLICATION_ANALYSIS.md` (§37), `09_DEPENDENCY_RUNTIME_MATRIX.md`. Acceptance: every capability has the §13 metadata draft; every domain/subdomain is justified by a source path (no empty domains); complete-subsystem claims (Graphify, BeyondSEO, Brag) are proven by dependency traces.

## P3 — Cross-cutting audits, target architecture, file-level plan · COMPLETED (2026-10-03, gate passed D-025) · **GATE**

**Result:** docs 11, 13–20 written; decisions D-009…D-022; **file-level plan for P4–P27 in [FILE_LEVEL_PLAN.md](FILE_LEVEL_PLAN.md)**. Measured OLD-MODEL baseline: ≈30.4k est. tokens always loaded (v1.0.1 ≈212 + ECC ≈30,170). Host evidence: Claude Code installed (v1.0.1 + ECC); Codex/Cursor/Antigravity dirs present but CLIs absent and v1.0.1 not installed in them; the Antigravity "Runtime Tested" claim is unsupported. UNKNOWNs resolved: BeyondSEO browser extra → 250/250 OK (557 MB browser); AgentShield → `security-scan` excluded. §64 checklist: audit ✔, upstream audit ✔, capability matrix ✔, domain mapping ✔, gap analysis ✔, target architecture ✔, implementation plan ✔ (file-level), migration order ✔ (D-022), test plan ✔ (doc 17). **Open: Q-1 (BLOCKING for P6 only), Q-2/Q-3 (IMPORTANT, defaults set).** Gate passes on user review.


Produces `11_HOST_COMPATIBILITY_AUDIT`, `13_TOKEN_CONTEXT_AUDIT` (measured OLD-MODEL baseline incl. installed upstream plugins), `14_MULTI_PROJECT_ISOLATION_AUDIT`, `15_DASHBOARD_OBSERVABILITY_AUDIT`, `16_UPDATE_ROLLBACK_AUDIT`, `17_TESTING_AUDIT`, `18_MIGRATION_RISKS`, `19_OPEN_QUESTIONS`, `20_TARGET_ARCHITECTURE_RECOMMENDATION`, `00_EXECUTIVE_SUMMARY` (final), and **rewrites P4–P27 below as file-level tasks** (FILE · ACTION · PURPOSE · DEPENDENCIES · INPUTS · OUTPUTS · TEST · ROLLBACK, spec §63) with a migration order and test plan. Acceptance: §64 checklist complete; no open BLOCKING question; user review.

---

## P4 — Core runtime & CLI foundation · COMPLETED (2026-10-03, commit `dcdfd52`)

| Item | Detail |
|---|---|
| Changes | `pyproject.toml` (package `vikhyath`, Python ≥3.10, PyYAML); `vikhyath/{__init__,__main__,paths,cli}.py`; `vikhyath/diagnostics/{doctor,validate,benchmark}.py`; `scripts/{doctor,validate,benchmark}` → compatibility wrappers; `tests/manifests` read `VERSION`; `tests/unit/*`; CI installs the package. |
| Tests | 32/32; doctor 52/0 (50 legacy + 2 environment); validate 27/0; no-PyYAML path prints an install hint instead of crashing (E-1 fixed). |
| Acceptance | ✔ fresh-venv install · ✔ counts match v1.0.1 · ✔ `benchmark --baseline` reproduces doc 13 (ECC 120,682 B ≈ 30,170 est. tokens; total 121,523 B ≈ 30,380). |
| Deviations | Benchmark counts description-less agents by file stem (as hosts display them): v1.0.1 = 841 B, not 850 B; doc 13 corrected. Planned commands not yet built exit 2 with "planned for P<n>". |
| Evidence | `docs/evidence/P4/run.md` |
| Rollback | `git revert dcdfd52` |

## P5 — Provenance & third-party notices · COMPLETED (2026-10-03, commit `0d8553e`)

| Item | Detail |
|---|---|
| Changes | `vikhyath/bundle/{rules,provenance,notices}.py`; `tools/audit/extraction_matrix.py` imports the shared engine; generated `third_party/licenses.json` + `THIRD_PARTY_NOTICES.md`; `tests/bundle/{test_rules,test_provenance}.py`. |
| Tests | 45/45. Matrix regenerated from scratch after the move: byte-identical. |
| Acceptance | ✔ one provenance record per planned file, all valid, `original_hash` = audited blob SHA-1 · ✔ 14 upstreams: 12 MIT, 2 Apache-2.0, Karpathy recorded as declared-MIT without license text. |
| Rollback | `git revert 0d8553e` |

## P6 — Upstream bundling & central install · COMPLETED (2026-10-03, commit `2d08a91`)

| Item | Detail |
|---|---|
| Changes | `vikhyath/bundle/{closure,checks,store,build,fetch}.py`, `vikhyath/bundle/transforms/{__init__,gstack,rewrites}.py`, `vikhyath bundle fetch|build|verify|list`, `scripts/install`; rules updates (gstack generated files → renderer inputs, Angular MCP doc and UI/UX tooling tests excluded); CONTRIBUTING + PR template + security test updated for D-023; `tests/bundle/{test_build,test_transforms}.py`. |
| Result | Known-good bundle **`c98667e034f7`**: 2,594 files (50.3 MB), 64 transformed, 0 errors (closure, MCP config, provenance). Bundled Unlazy and UI/UX Pro Max self-tests pass. **A fresh networked `scripts/install` reproduced the identical bundle id** (153 MB sparse download vs ~1.1 GB full clones; 1m54s). |
| Tests | 60/60. |
| Deviations | **D-026:** hardlinked blob store dropped (broke Unlazy's single-link tamper check; saved only ~1 MB): files are plain copies, integrity via provenance hashes. **D-027:** gstack renderer uses strong anchors only (a weak anchor had put ship's table into review); unresolved placeholders (15 files) and adaptation debts (8 MCP mentions, 52 gstack runtime paths) are listed in `BUILD.json` and owned by P13–P17. Planned `strip_directives`/`section_split` transforms replaced by targeted rewrites now and section indexing in P9. |
| Open | Nothing installed into the real `~/.vikhyath` yet (all builds in scratch homes). |
| Evidence | `docs/evidence/P6/run.md` |
| Rollback | `git revert 2d08a91`; delete `$VIKHYATH_HOME/bundles/<id>` |

## P7 — Capability registry · COMPLETED (2026-10-03, commit `3eb2195`)

| Item | Detail |
|---|---|
| Changes | `capabilities/<domain>/<sub>/{card.yaml,CARD.md}` ×62, `capabilities/<domain>/domain.yaml` ×7, `capabilities/defaults.yaml`; `vikhyath/registry/{schema,loader,generate}.py`; `vikhyath registry check|cards|build|list|show`; `bundle build` writes `<bundle>/registry.yaml`; `config/priorities.yaml` → conflict hierarchy (role names) + `domain_defaults`; doctor/validate/tests/CI/docs moved off the retired files. **Removed:** `config/capabilities.yaml`, `integrations/*.yaml` (9), `tools/audit/domain-model.yaml`, `tests/validation/`. |
| Result | One registry source (D-028). Generated registry has all 29 spec §13 fields for all 62 capabilities; provenance fields derived, never authored. Web QA classes: 7 CORE + browser-fallback FALLBACK (headless OPTIONAL / visible FALLBACK) — *superseded by A-1/D-035: 8 CORE + `testing/browser-exception` DISABLED_BY_POLICY; 63 capabilities*. Real bundle rebuilt: same id **`c98667e034f7`**, registry valid, self-tests pass. Docs 05/06 and the extraction matrix regenerate unchanged from the cards. |
| Tests | 79/79 (19 new registry tests incl. planted-violation checks); doctor 45/0 (was 52: 9 integration-file checks replaced by 3 registry checks, `config/capabilities.yaml` YAML check removed); validate 20/0 (registry + 14 pins instead of 9 integration files). |
| Acceptance | ✔ exactly one registry (retired files gone; grep test finds no references outside history docs) · ✔ no repo-name capability ids (validator + test) · ✔ web QA classes recorded (§23A.13) · ✔ schema-validated, every §13 field present. |
| Findings for later phases | Engineering's 17 cards total ≈2,341 est. tokens: above D-014's provisional L1 ≤2k/domain, so P9 must load routed cards (or an index), not whole domains. `config/routing.yaml` is still v1 repo-keyed (replaced in P8). `conflicts` empty by design (D-028). |
| Evidence | `docs/evidence/P7/run.md` |
| Rollback | `git revert 3eb2195`; delete `$VIKHYATH_HOME/bundles/<id>/registry.yaml` (regenerated by the next build). |

## M2 review summary

M2 (P4–P7) delivered the foundation: the `vikhyath` core + CLI (P4), shared extraction rules + provenance + notices (P5), a reproducible local bundle with central install (P6), and the single capability registry generated into every bundle (P7). Bundle `c98667e034f7`: 2,594 files, 0 errors, reproducible from pins. **Next: M3 (P8 routing → P9 context → P10 state → P11 isolation → P18 observability)** after user review.

## P8 — Routing engine · COMPLETED (2026-10-04, commit `fec0373`)

| Item | Detail |
|---|---|
| Changes | `config/routing.yaml` v2 (D-029); `vikhyath/routing/{classify,rules,select,fallback_bm25,router}.py`; `vikhyath route`; `tests/routing/{scenarios.yaml,test_scenarios.py,test_routing.py}`; validate's routing section; `seo/ai-search` → depends on `seo/evidence`; routing entry skill + CLAUDE.md/AGENTS.md/Antigravity skill point at the CLI. |
| Result | Deterministic pipeline: rules/paths (strong) + card intent tags (weak) → suppression ("forbidden pairings") → project stage (new: no codebase; existing: impact analysis first) → limit → declared conflicts → dependency closure → fallbacks → BM25 only when not confident. Output: §54 change type, domains, capabilities in conflict-hierarchy order, dependencies, fallbacks, browser policy (`none`/`fallback-only`/`explicit-visual`; *A-1/D-035: `disabled`/`exception-requested` + `verification_mode`*), pipeline, suppressed list with reasons. |
| Tests | 96/96 (17 new). All 19 spec scenarios (§14 ×5, §23A.14 ×4, §70 A–H, Ponytail explicit-only ×2) pass with expected **and** forbidden sets. Doctor 45/0, validate 20/0. |
| Acceptance | ✔ all scenarios pass · ✔ routing p95 **0.333 ms** (< 100 ms; 950 calls) · ✔ no LLM call; BM25 only below the confidence threshold. |
| Deviations | Spec capability names without a registry id are mapped by an alias table in the scenario file (e.g. `testing/integration` → `testing/web-verification`). §70 I (multi-project) is tested in P11. |
| Evidence | `docs/evidence/P8/run.md` |
| Rollback | `git revert fec0373` |

## P9 — Context engine · COMPLETED (2026-10-04, commit `9b4b63a`)

| Item | Detail |
|---|---|
| Changes | `config/budgets.yaml` (D-014 values, each with a `why`); `vikhyath/context/{sections,budget,cache,loader,levels}.py`; `vikhyath/project/identity.py` (project id + `ProjectRef`, pulled forward from P10 because the cache is keyed by project); `vikhyath bootstrap`, `vikhyath context`; `tests/context/{fixtures,test_budgets,test_cache}.py`. |
| Result | L0 bootstrap (306 est. tokens here); L1 = routed CARD.md only; L2 = most relevant entry files' sections within 8k (≤ 3 capabilities full, rest index-only); L3 = one explicit `--file` (≤ 12k). Per-bundle context index (0.40 s once, 10 ms after). Per-project, per-session cache: bundle files keyed by provenance sha256 (no stat/read), project files by size+mtime. D-030. |
| Tests | 114/114 (18 new). |
| Acceptance | ✔ L0 ≤ 1.5k on fixtures (and on this repo: 306) · ✔ second identical load = cache hit with **no file reread** (instrumented reads; 12 real scenarios: all hits, 0 B read) · ✔ L3 only with an explicit flag. Every measured L1 ≤ 2k/domain, L2 ≤ 8k. |
| Deviations | `project/identity.py` built in P9 (needed for cache keys); P10 adds state on top. The cache elides content only when a session id is given (`--session`/`$VIKHYATH_SESSION_ID`); without one every load is sent. |
| Evidence | `docs/evidence/P9/run.md` |
| Rollback | `git revert 9b4b63a`; delete `$VIKHYATH_HOME/cache/context-index/` and `$VIKHYATH_HOME/projects/*/sessions/` (regenerable). |

## P10 — Project state, plan index, decisions · COMPLETED (2026-10-04, commit `7c145c9`)

| Item | Detail |
|---|---|
| Changes | `vikhyath/project/{state,plan_index,decisions,change,lifecycle,questions,reconcile}.py`; `config/questions.yaml`; `templates/project-docs/*.md` ×9; CLI `project init|status|questions|answer|relink`, `state`, `plan index|show|locate|add-task|set-status|reconcile`, `decide add|list|show`; `bootstrap`/`route`/`context` read the state (stage, stack, phase, plan pointer, relevant decisions); `tests/project/test_project.py`. |
| Result | `<project>/.vikhyath/{state,plan-index,decisions,verification}.yaml` (D-011, D-031). The markdown plan stays the one human document; the index answers per-turn questions (0.21 ms, one stat). Reconciliation adds a change to the right phase of that plan (§21, §56) with a §55 impact record; §25 transitions enforced, done states need evidence; §53 question engine; decisions separately discoverable by kind. |
| Tests | 130/130 (16 new). Doctor 45/0. |
| Acceptance | ✔ state read ≪ full docs: 2.35 KB state+index (158 B in L0) vs 9.1 KB of near-empty templates; < 1/5 with filled docs (test) · ✔ “Add Google Maps navigation to bookings” → T-3.3 in P3 Booking System, no new file in the project. |
| Deviations | `project relink` built here (listed for P10's CLI) rather than P11. Spec §56.7 "record decision if architecture changed" is surfaced as `decision_needed` in the reconcile report (the OS cannot invent the decision text). |
| Evidence | `docs/evidence/P10/run.md` |
| Rollback | `git revert 7c145c9`; projects keep their `.vikhyath/` files (plain YAML) and docs. |

## P11 — Multi-project isolation · COMPLETED (2026-10-04, commit `6172057`)

| Item | Detail |
|---|---|
| Changes | `vikhyath/isolation/{guard,locks,atomic}.py`; context loader/cache and every project state/plan/decision/session read and write routed through the guard, per-project locks and atomic writes (D-032); `tests/isolation/{test_multi_project,test_concurrency,test_cache_keys}.py`. |
| Result | Structural isolation: allowed roots = own project, own data dir, OS files; resolved paths (no `..`/symlink escape); violations reported to hooks for P18. Plan edits re-read the index under the lock. |
| Tests | 141/141 (11 new). |
| Acceptance | ✔ doc 14 tests: three interleaved projects, audit-hooked opens → 0 cross-project reads, other projects unchanged, no foreign decisions or credentials in output · ✔ 4×25 concurrent increments = 100 · ✔ 15 concurrent task adds = unique ids · ✔ no partial file under 300 concurrent reads · ✔ cache keys per project · ✔ relink (P10). |
| Evidence | `docs/evidence/P11/run.md` |
| Rollback | `git revert 6172057`; lock files under `$VIKHYATH_HOME/projects/*/locks/` are empty and disposable. |

## P18 — Observability · COMPLETED (2026-10-04, commit `7e54375`)

| Item | Detail |
|---|---|
| Changes | `vikhyath/events/{schema,redact,log,rules_cel}.py`; lifecycle emission from bootstrap, route, context loader, plan reconcile/status, decisions, init and the isolation guard; `vikhyath events list|observe|rules`; `tests/events/{test_events,test_rules}.py`, `tests/unit/test_redact.py`; routing CLI tests use a temporary home. D-033. |
| Result | Per-project, redacted, append-only JSONL event log with the doc 15 envelope; risk detection runs the bundled Beacon rules (77 rules, 535/535 embedded tests) over host tool events, with session correlation. |
| Tests | 160/160 (19 new). Doctor 45/0, validate 19/0. |
| Acceptance | ✔ events emitted for the full routing lifecycle (exact sequence asserted) · ✔ no secrets in logs (11 planted kinds; demo grep = 0) · ✔ each rule's embedded tests run as unit tests · ✔ observability cards (4) already in the registry since P7. |
| Deviations | Beacon rules are COPY'd, not adapted: they evaluate Beacon-shaped *host tool events* (`events observe`, fed by the P19+ adapters), while OS lifecycle events go to the log. The redactor runs on events; applying it to `doctor`/diagnostics output is left to P25 (diagnostics) and recorded there. |
| Evidence | `docs/evidence/P18/run.md` |
| Rollback | `git revert 7e54375`; event logs under `$VIKHYATH_HOME/projects/*/events/` are append-only data and can be deleted. |

## M3 review summary

M3 (P8, P9, P10, P11, P18) delivered the brain: a deterministic router (19 spec scenarios, p95 0.33 ms), a budgeted L0–L3 context engine with a per-session cache (second load: 0 bytes read), compact project state with one living plan, reconciliation, decisions and questions (Google Maps → existing booking phase, no new file), structural multi-project isolation (0 cross-project opens; no lost updates), and a redacted event log with Beacon risk detection (535/535 rule tests). 160 tests. **Next: M4 (P12 codebase → P13 engineering → P14 design → P15 testing)** after user review.

## Amendment A-1 — phase reconciliation (2026-10-05) · COMPLETED

**Change:** (a) Appllama audited against OpenDesign/Taste/UI-UX Pro Max/ECC; only proven-unique native-mobile rules merged into `design/frontend` + `design/motion` (APPLLAMA_STATUS = MERGED, D-034). (b) Browser visual verification, Chrome DevTools, screenshot verification/comparison, visual browser QA and simulator recording loops removed from the verification model; one global policy `config/verification.yaml` = **local test-first** (D-035); testing reshaped (D-036). **Reason:** user specification update (2026-10-05). **Dependencies:** none new; phase order unchanged. **Provenance:** Appllama pinned `dd5caae` (MIT), 4 files bundled; 15 browser/visual files moved to EXCLUDE (BROWSER_POLICY). **Rollback:** `git revert` of the A-1 commit + delete bundle `cb0635dbf824`. **Evidence:** [docs/evidence/D034-D036/run.md](../evidence/D034-D036/run.md). Details: doc 22.

Verification method for **every** phase below: local deterministic checks only — unit/integration tests, `vikhyath validate`, `vikhyath doctor`, `vikhyath registry check`, `vikhyath bundle build/verify`, measured numbers. No phase uses a browser, Chrome DevTools or screenshots as acceptance.

| Phase | Objective (A-1 view) | Deps | Affected capabilities | Affected files | Implementation changes | Test plan | Acceptance | Rollback | Status |
|---|---|---|---|---|---|---|---|---|---|
| P0 Repo audit | Locate every browser/Chrome/screenshot/MCP path; set up Appllama audit | — | testing/*, design/* | doc 22 §1 | Repo-wide search; classification required/optional/duplicated/incompatible | grep evidence | All browser + Appllama references identified ✔ | docs only | **AMENDED · COMPLETED** |
| P1 Upstream audit | Audit Appllama; classify browser/MCP/screenshot/remote deps in all 15 upstreams | P0 | — | `upstream-file-hashes/appllama.tsv`, `upstream-scan/appllama.json`, `upstream-staging-snapshot.yaml`, doc 22 §2–3 | Appllama snapshot pinned; scanner run; table UPSTREAM→BROWSER?→MCP?→EXTRACT/EXCLUDE | inventory + scan | 15/15 classified ✔ | delete evidence files | **AMENDED · COMPLETED** |
| P2 Capability/domain architecture | Appllama not a domain; design stays unified; testing = local verification | P1 | design/frontend, design/motion, testing/* | `capabilities/testing/*`, `capabilities/design/{frontend,motion,design-review}` | `web-verification`→`local-verification`, `browser-fallback`→`browser-exception` (DISABLED_BY_POLICY), + `testing/evidence`; no repo-named ids | registry tests | 63 capabilities; no `design/appllama` ✔ | revert cards | **AMENDED · COMPLETED** |
| P3 Cross-cutting / plan | Reconcile plan, file-level plan, target architecture | P2 | — | `docs/plan/*`, doc 22, D-034–D-036 (D-020 superseded) | This section; FILE_LEVEL_PLAN P12–P27 rows | review | One plan, one decision log ✔ | revert docs | **AMENDED · COMPLETED** |
| P4 Core | — | — | — | — | **NO CHANGE REQUIRED**: package/CLI unaffected; the new module `vikhyath/verify/` is packaged automatically | full suite | — | — | COMPLETED |
| P5 Provenance | Record Appllama source/license; record exclusions | P4 | design/frontend, design/motion | `tools/audit/extraction-rules.yaml` (reason codes BROWSER_POLICY, PAID_SERVICE), `third_party/licenses.json`, `THIRD_PARTY_NOTICES.md` | Regenerated notices: 15 upstreams (13 MIT, 2 Apache-2.0) | `tests/bundle/test_provenance.py` (2,583 records, SHA-1 = audited blob) | Exact SHA + license + paths for every extracted file ✔ | revert + regenerate | **AMENDED · COMPLETED** |
| P6 Bundling | Bundle only required files; no browser verification files; Appllama 3 files only | P5 | testing/*, design/* | rules, `vikhyath/bundle/transforms/rewrites.py` (Appllama SKILL 11 rewrites, gstack review exploratory step) | Exclusions; accepted closure gaps with reasons | `tests/bundle/test_transforms.py`; `bundle build --self-test` | Known-good `cb0635dbf824`: 2,583 files, 0 errors, closure 0 open, self-tests pass ✔ | `git revert`; previous bundle via `previous` | **AMENDED · COMPLETED** |
| P7 Registry | Every entry states `runtime_status`; browser verification DISABLED_BY_POLICY | P6 | all | `vikhyath/registry/{schema,generate}.py`, cards | `WEB_QA_CLASSES` = CORE/OPTIONAL/DISABLED_BY_POLICY; `requires_browser` only in SEO/media; disabled card can't be enabled | `tests/structural/test_registry.py` (+2 tests) | Registry valid; normal routing cannot reach the disabled card ✔ | revert | **AMENDED · COMPLETED** |
| P8 Routing | No browser for ordinary work; mobile → design/frontend; webhook → tests + security | P7 | testing/local-verification, design/frontend | `config/routing.yaml`, `vikhyath/routing/{rules,router}.py`, `tests/routing/scenarios.yaml` | `browser: disabled\|exception-requested`, `verification_mode`; rules `mobile-native`, `webhook-verification`; rule validation rejects disabled targets; BM25 method-label fix | 22 scenarios (3 new: webhook, React website, React Native) | Spec routing examples pass with forbidden sets ✔ | revert | **AMENDED · COMPLETED** |
| P9 Context | Never load browser/screenshot/Appllama-MCP instructions | P8 | — | — | **NO CHANGE REQUIRED** (code): those files no longer exist in the bundle; BM25 file ranking loads Appllama only for mobile queries (measured, doc 22 §8) | measured L2 runs | Web query loads 0 Appllama bytes ✔ | — | COMPLETED |
| P10 State | Record verification mode, disabled mechanisms, last result, evidence, exceptions | P4 | testing/evidence | `vikhyath/project/state.py` | `verification_block()` from policy; `record_browser_exception()`; L0 policy line | `tests/project/test_project.py` (+2) | `state.yaml` shows `mode: local-test-first`, 3 mechanisms `disabled` ✔ | revert; extra keys ignored by old readers | **AMENDED · COMPLETED** |
| P11 Isolation | Exceptions/evidence/test state never cross projects | P10 | — | `tests/project/test_project.py` | Exceptions written through the guard into the project's own `verification.yaml` | two-project test | Other project has no exception and no event ✔ | revert | **AMENDED · COMPLETED** |
| P12 Graphify | Graphify picks *what to test* (affected files → relevant tests); not a verifier | P9, P11 | codebase/impact-analysis, testing/local-verification | FILE_LEVEL_PLAN P12 | + `affected` → test-file mapping output for P15 selection | fixture repo: change → test set | Affected-file query also returns the relevant tests ✔ | revert | **COMPLETED** (2026-10-10) |
| P13 Engineering | Engineering material without browser execution paths | P12 | engineering/*, testing/strategy | FILE_LEVEL_PLAN P13 | D-027 debts + residual browser mentions in adapted gstack/ECC/Addy text removed or reframed (doc 22 §3) | grep test over engineering/testing bundle files | No executable browser step in engineering/testing files ✔ | revert | **COMPLETED** (2026-10-10) |
| P14 Design | One canonical design architecture incl. merged Appllama rules | P9 | design/* | FILE_LEVEL_PLAN P14 | Overlap matrix done (doc 22 §2); design-token checks (accent/grey/radius counts) as local tests; no screenshot design review | scenario D + mobile scenario | No duplicate design rules; mobile route loads the native rules ✔ | revert | **COMPLETED** (2026-10-10) |
| P15 Testing | **Local test-first verification engine** | P13 | testing/* | FILE_LEVEL_PLAN P15 (rewritten) | Test discovery, impact-based selection, run, diagnose, targeted rerun, static/build/security/a11y/perf checks, evidence writer, `vikhyath verify [--exception]`; **no Playwright runtime, no browser module** | `tests/verify/*` with fixture projects | Payment-webhook change selects unit/signature/integration/idempotency/security + typecheck/build; no browser process ever started; evidence machine-readable ✔ | revert | **COMPLETED** (2026-10-10) |
| P16 SEO | Unchanged architecture; browser use stays inside the SEO runtime | P15 | seo/* | FILE_LEVEL_PLAN P16 note | SEO capture evidence never becomes engineering verification | as planned | Scenarios E/F/I; SEO browser only in `runtimes/seo-*` ✔ | revert | **COMPLETED** (2026-10-10) |
| P17 Media | Showcase output separate from verification | P9 | media/* | FILE_LEVEL_PLAN P17 note | Media screenshots/videos are never verification evidence | as planned | Scenario H ✔ | revert | **COMPLETED** (2026-10-10) |
| P18 Observability | Record exceptional browser requests; no browser telemetry workflow | P10 | observability/events | `vikhyath/events/schema.py`, `project/state.py` | `BROWSER_EXCEPTION_REQUESTED` replaces `BROWSER_FALLBACK_ACTIVATED` | project test asserts the event | Event logged per project only ✔ | revert | **AMENDED · COMPLETED** |
| P19–P22 Hosts | Same verification policy on all four hosts | P8–P11, P18 | — | FILE_LEVEL_PLAN P19–P22 | Adapters render the policy reference; may not enable Chrome DevTools, screenshots, visual QA or MCP; test asserts it | `tests/hosts/test_policy.py` | Every adapter output references `config/verification.yaml`; none contains MCP/browser enablement ✔ | revert | **COMPLETED** (2026-10-11) |
| P23 Dashboard | Show verification status, evidence, disabled capabilities | P18 | observability/* | FILE_LEVEL_PLAN P23 | Read-only views of state/evidence; no visual-QA view; off unless a session is active or explicitly opened | `tests/dashboard/*` | Fixture data → correct status; no browser verification UI | revert | NOT_STARTED (plan updated) |
| P24 Update/rollback | Pin + diff + re-audit Appllama extracted files only | P6, P7 | — | FILE_LEVEL_PLAN P24 | Update of an upstream re-runs the overlap check for its extracted files; no MCP config handled | `tests/update/*` | Appllama update touches only its 4 bundled files (inventory diff reports exactly the bundled paths changed) ✔ | revert | **COMPLETED** (2026-10-11) |
| P25 Diagnostics | Detect policy violations | P4–P24 | — | `vikhyath/diagnostics/validate.py` (done), FILE_LEVEL_PLAN P25 | Done now: policy section + forbidden bundle paths. P25 adds doctor: host-installed MCP / Chrome DevTools detection, duplicate design rules, stale pins | fixture-based tests | The four example errors of the spec are emitted on planted violations ✔ (host Chrome DevTools/Playwright MCP, duplicate design files, pin age, policy violations in validate) | revert | **COMPLETED** (2026-10-11) |
| P26 Docs | Document local test-first default, Appllama status, no MCP | P25 | — | FILE_LEVEL_PLAN P26 | + `docs/architecture/VERIFICATION_POLICY.md`; TESTING/DESIGN architecture reflect D-034/D-035 | doc review | Docs state the policy verbatim ✔ | revert | **COMPLETED** (2026-10-11) |
| P27 Integration | Final reconciliation incl. the A-1 checklist | all | all | FILE_LEVEL_PLAN P27 | + checks: no MCP, no Appllama MCP, no paid dependency, no browser default, no screenshot verification, no repo-dump, no duplicate design/capability sources, no project-local OS | e2e + offline | doc 22 §9 checklist all ✔ ✔ | — | **COMPLETED** (2026-10-11) |

## P12 — Codebase (Graphify) · COMPLETED (2026-10-10)

| Item | Detail |
|---|---|
| Changes | `vikhyath/runtimes/{graphify,graphify_probe}.py` (isolated runtime: install, health, allowlist, per-project `GRAPHIFY_OUT`); `vikhyath/codebase/{impact,structural}.py` (affected files + related tests, code-surface limit, §74 structural fallback); CLI `vikhyath runtime status\|install graphify`, `vikhyath codebase affected\|update\|query\|path\|explain`; router `impact` step (route schema v3); doctor "Runtimes" section (MR-09); `skills/vikhyath-codebase/SKILL.md`; `graphify/serve.py` EXCLUDE → PRESERVE (rules, matrix, notices regenerated). D-037. |
| Result | Change → Graphify reverse traversal (depth 2) → ≤ 12 files + the tests that cover them, with `omitted` and `unknown` always reported. Graph lives in `$VIKHYATH_HOME/projects/<id>/graph`; the project is never written to (no `graphify-out/`, hooks or rule files). Graph rebuilt only when code changed (this repo: 3.2 s build, 0.15 s per later query). Without the runtime: structural fallback with the §74 notice. `hook/install/watch/serve/extract/label` blocked; no `graphify-mcp` script, no `mcp` package, no API keys passed. |
| Tests | 184/184 (19 new: `tests/context/test_code_surface.py` 9, `tests/runtimes/test_graphify.py` 10 incl. 3 opt-in real-runtime tests, run against the built bundle). Doctor 47/0, validate 23/0, registry valid. |
| Acceptance | ✔ affected-file query narrows the code surface on a fixture repo (32 candidate files → 12 + `omitted: 20`) · ✔ related tests returned (A-1 duty for P15) · ✔ graph outside the project, project tree unchanged · ✔ excluded subcommands blocked · ✔ §74 fallback with notice · ✔ known-good bundle `68fcabbc8e1b` (2,584 files, 0 errors, self-tests pass); runtime installs from it in 5.8 s. |
| Deviations | No `sections.yaml` files: the P9 context engine already splits bundle files into sections, so the 3 codebase cards needed no change beyond the re-rendered CARD.md. `affected` is a command the route points to (`impact` field), not run inside `vikhyath route` (D-037e). Upstream pytest: 5,853 passed / 66 failed / 263 skipped; the captured failures are optional language extras the OS does not install (Terraform, VB.NET, Erlang); full per-file breakdown deferred to P25. The closure trace missed `serve.py` (absolute import inside a function); P25 extends the trace. Old runtime directories are not garbage-collected yet (P24). |
| Evidence | `docs/evidence/P12/run.md` |
| Rollback | `git revert` of the P12 commit; delete `$VIKHYATH_HOME/runtimes/graphify-*` and `$VIKHYATH_HOME/projects/*/graph/` (regenerable); previous bundle `cb0635dbf824` via `bundles/previous`. |

## P13 — Engineering · COMPLETED (2026-10-10)

| Item | Detail |
|---|---|
| Changes | `config/lifecycle.yaml` + `vikhyath/project/lifecycle.py` (load/validate/steps_for); router `lifecycle` (schema v4); `vikhyath/bundle/transforms/domain.py` (TRANSFORM_VERSION 3) + 2 targeted rewrites; `laravel-plugin-discovery` excluded; `vikhyath/runtimes/unlazy.py`, `vikhyath gates`, `vikhyath runtime unlazy-hook`; entry skills engineering/security/review/production and the 3 agents rewritten (frontmatter); `workflows/` removed; doctor/README/CONTRIBUTING updated. D-038. |
| Result | Every engineering route carries its lifecycle with OS commands and exit criteria. Bundle `2d1356913230` (2,583 files, 0 errors): **D-027 debts cleared** — `unresolved_placeholders {}`, `debts {}` (was 13 files / 54 files); 253 gstack runtime code lines removed with markers, 94 prose lines marked, frontmatter hooks dropped from 5 skills. Unlazy gates run from the bundle; Stop hook only in `~/.claude/settings.json`, pointing at `bundles/current`. |
| Tests | 194/194 (10 new in `tests/engineering/test_engineering.py`; 3 opt-in skipped). Doctor 45/0, validate 22/0 (no unittest step), registry valid; bundle self-tests (Unlazy, UI/UX Pro Max) exit 0. |
| Acceptance | ✔ scenarios A, B, C route with lifecycle (A: requirements questions first; B: reconcile into the plan; C: bug fix test-first) · ✔ D-027 debts in engineering/testing files: none · ✔ no executable browser step left un-annotated in engineering/testing/codebase files. |
| Deviations | No per-capability `sections.yaml` (P9 sections cover it, as in P12). gstack's own runtime tools are removed, not ported; the affected steps point to OS commands. Graphify runtime lock now hashes only code + pins (doc rewrites no longer force a reinstall). |
| Evidence | `docs/evidence/P13/run.md` |
| Rollback | `git revert` of the P13 commit; previous bundle via `bundles/previous`; `vikhyath runtime unlazy-hook --disable` removes the hook. |

## P14 — Design · COMPLETED (2026-10-10)

| Item | Detail |
|---|---|
| Changes | `vikhyath/runtimes/uiux.py`; `vikhyath/design/tokens.py` + `config/design.yaml`; CLI `vikhyath design search\|system\|check`; `runtime status` lists uiuxpromax; `skills/vikhyath-design/SKILL.md`; domain transform covers design (TRANSFORM_VERSION 4). D-039. |
| Result | Design work has a deterministic local check (accents, grey families, radii, fonts) instead of screenshot review; the UI/UX engine searches and generates design systems from the bundle and persists only into the project's `design-system/`. Design decisions use the P10 memory (`--kind design`). Bundle `495f026f381e` (2,583 files, 0 errors, `debts {}`, self-tests pass). |
| Tests | 199/199 (5 new in `tests/design/test_design.py`; 3 opt-in skipped). Doctor 46/0, validate 22/0. |
| Acceptance | ✔ scenario D routes to design only (no lifecycle, no other domain) · ✔ React Native request selects `design/frontend` (merged Appllama native rules) · ✔ D-027 design debts cleared (gstack design-consultation / plan-design-review placeholders and runtime steps, D-038 transform) · ✔ design-token checks run as local tests. |
| Deviations | The 10 design cards already existed (P7) and needed no change; no `sections.yaml` (P9). `--persist` writes `design-system/<slug>/MASTER.md` (UI/UX Pro Max layout) rather than `DESIGN.md`. |
| Evidence | `docs/evidence/P14/run.md` |
| Rollback | `git revert` of the P14 commit; previous bundle via `bundles/previous`. |

## P15 — Testing & local test-first verification · COMPLETED (2026-10-10)

| Item | Detail |
|---|---|
| Changes | `vikhyath/verify/{detect,select,run,evidence,engine}.py`; CLI `vikhyath verify [--plan] [--paths] [--all] [--kind] [--include-e2e] [--task]`, `vikhyath verify exception --reason`, `vikhyath test`; `skills/vikhyath-testing/SKILL.md`. D-040. |
| Result | A change's impacted tests (P12) are run with the project's own runner, plus typecheck/lint/build; failures are diagnosed and rerun once; results are evidence JSON in the project and the project's last verification. No browser on any path. |
| Tests | 209/209 (10 new in `tests/verify/test_verify.py`; 3 opt-in skipped). Doctor 46/0, validate 22/0. |
| Acceptance | ✔ payment-webhook change selects webhook (api), signature (security), idempotency, integration flow and security tests — not the unrelated reports test — plus the build check · ✔ every subprocess recorded: no chrome/playwright/puppeteer/screenshot/browser · ✔ evidence has command + exit code + result + at, counts (5 passed) and validates; visual claims rejected · ✔ failing change → FAILED with counts, diagnosis and rerun · ✔ exception records only, no subprocess · ✔ on this repository: `vikhyath verify --paths vikhyath/verify/select.py` selected 13 tests + build, PASSED in 2.9 s (an earlier run caught a real failing assertion). |
| Deviations | Static/security checks run only when the project configures the tool (no installs); dependency audits needing the network (npm audit, pip-audit) are not run by default. Evidence lives in the project's `.vikhyath/evidence/` (project-owned state, D-011). |
| Evidence | `docs/evidence/P15/run.md` |
| Rollback | `git revert` of the P15 commit; evidence files are plain JSON and can be deleted. |

## M4 review summary

M4 (P12–P15) delivered the main domains: codebase intelligence (Graphify graph + structural fallback, affected files and their tests within 12 files), one engineering lifecycle in every route with gstack/MCP/browser adaptation debts cleared from the bundle (D-027 closed for engineering/testing/design), Unlazy gates with a central-only Stop hook, the design engine with deterministic design-token checks, and the local test-first verification engine with machine-readable evidence. 209 tests; known-good bundle `495f026f381e`. **Next: M5 (P16 SEO → P17 Media)** after user review.

## P16 — SEO · COMPLETED (2026-10-10)

| Item | Detail |
|---|---|
| Changes | `vikhyath/runtimes/{venv,seo,seo_probe}.py` (Graphify moved onto the shared venv helper); `vikhyath/seo/{evidence,authorization}.py`; CLI `vikhyath runtime install seo [--browser] [--reports]`, `vikhyath seo run\|evidence\|authorize`; `skills/vikhyath-seo/SKILL.md`. D-041. |
| Result | BeyondSEO 2.9.1 runs isolated (installed from the bundle in 3.0 s, core only); crawl output lands in the project's data dir; every claim can be labelled from the capture; live-site edits are gated per task. |
| Tests | 218/218 overall (6 new in `tests/seo/test_seo.py`). Upstream BeyondSEO suite in the SEO venv, core only: **340 passed, 9 failed, 17 skipped** — all 9 need the browser extra (rendered/auto-mode tests, `No module named 'playwright'`), as in the P3 baseline. |
| Acceptance | ✔ failed capture → "could not be inspected" (real crawl of a loopback site, refused by BeyondSEO's private-address guard → UNKNOWN) · ✔ `edit apply` blocked without authorization; scoped to site/task, expires, use logged · ✔ `watch` blocked · ✔ scenarios E/F route to SEO only (I: multi-project, P11) · ✔ browser only inside `runtimes/seo-*` and only on explicit `--browser`. |
| Deviations | No per-capability `sections.yaml` (P9). Browser-extra suite (250/250 in P3) not re-run here: it needs the 557 MB Chromium download, which stays opt-in. |
| Evidence | `docs/evidence/P16/run.md` |
| Rollback | `git revert` of the M5 commit; delete `$VIKHYATH_HOME/runtimes/seo-*` and `projects/*/seo/`. |

## P17 — Media · COMPLETED (2026-10-10)

| Item | Detail |
|---|---|
| Changes | `vikhyath/runtimes/brag.py`; CLI `vikhyath media plan [--full]`, `vikhyath media music-cues <audio>`, `vikhyath runtime install brag`; `skills/vikhyath-media/SKILL.md`. D-041. |
| Result | Dry run on a fixture project: mode `brag-slim` (Q-4 default), skill `files/brag/skills/brag-slim/SKILL.md` (7.8 KB) with its load command, tools found (ffmpeg, ffprobe, node, npx, python3), output `brag-output/`. `--full` without local Hyperframes stays on brag-slim and says why. |
| Tests | 3 new in `tests/media/test_media.py`. |
| Acceptance | ✔ scenario H ("Make a launch video plan for our product.") → `media/launch-video` only, no lifecycle, no impact step, no backend capability · ✔ media output marked as never verification evidence. |
| Deviations | The music-cue analyser venv (librosa) is installed only on request and was not installed in this run. |
| Evidence | `docs/evidence/P17/run.md` |
| Rollback | `git revert` of the M5 commit. |

## M5 review summary

M5 (P16, P17) delivered the specialist domains: an isolated BeyondSEO runtime (core by default, browser extra opt-in and scoped), evidence-labelled SEO claims from real capture quality, a per-task authorization gate for live-site edits, and the Brag media workflow (brag-slim default, full only with local Hyperframes). 218 tests; bundle `495f026f381e` unchanged. **Next: M6 (P19–P22 host adapters)** after user review.

## P19–P22 — Host adapters · COMPLETED (2026-10-11)

| Item | Detail |
|---|---|
| Changes | `vikhyath/adapters/{base,hosts}.py`; `bin/vikhyath` launcher; `hooks/hooks.json` (SessionStart bootstrap only); generated `.claude-plugin/plugin.json`, `.codex-plugin/plugin.json`, `.agents/plugins/marketplace.json`, `.agents/skills/vikhyath-os/SKILL.md`; `vikhyath adapters status\|render [--check]\|install\|uninstall`; bootstrap records host runs and shows the CLI path in L0; every entry skill names `config/verification.yaml`; README Codex command `codex plugin add` (H-4). D-042. |
| Result | One entry-skill set (11 skills) packaged for four hosts; no logic in adapters; honest status per host. |
| Tests | 228/228 (10 new in `tests/hosts/test_hosts.py`; 3 opt-in skipped). Doctor 49/0, validate 22/0. |
| Acceptance | ✔ adapters import no routing/state/context code · ✔ every adapter output references the verification policy; none contains MCP, Chrome DevTools, screenshot or Playwright enablement · ✔ Claude hooks = SessionStart bootstrap only · ✔ manifests match `VERSION` · ✔ Cursor/Antigravity install → INSTALLED, bootstrap record → RUNTIME_VERIFIED, uninstall removes only managed skills, foreign skills never overwritten · ✔ launcher bootstrap works with no central install (plugin source fallback) and records the run. |
| Host status on this machine | Claude Code: **FILES_PRESENT** — the v1.0.1 plugin is no longer in `installed_plugins.json` (ECC, UI/UX Pro Max and Open Design are installed directly); RUNTIME_VERIFIED needs the plugin installed from this branch and one session start. Codex, Cursor, Antigravity: **FILES_PRESENT**, host CLIs/apps absent → NOT VERIFIED (D-024). |
| Deviations | No Codex/Cursor hooks (formats not verified on this machine); skills instruct `vikhyath bootstrap --host <name>` instead. Version stays 1.0.1 until the release phase (P26/P27). |
| Evidence | `docs/evidence/P19-P22/run.md` |
| Rollback | `git revert` of the M6 commit; `vikhyath adapters uninstall --host cursor|antigravity`. |

## M6 review summary

M6 (P19–P22) packaged the OS for Claude Code, Codex, Cursor and Antigravity from one entry-skill set: generated manifests, a SessionStart-only Claude hook, a launcher that works with or without the central install, user-level installs for Cursor/Antigravity, and §34 status levels where RUNTIME_VERIFIED is recorded only from a real host bootstrap. 228 tests. **Open:** install the plugin from this branch in Claude Code to reach RUNTIME_VERIFIED there. **Next: M7 (P23 dashboard → P24 update/rollback → P25 diagnostics/benchmarks → P26 docs → P27 integration)** after user review.

## P23 — Dashboard (Agent Office) · COMPLETED (2026-10-11)

| Item | Detail |
|---|---|
| Changes | `config/dashboard.yaml` (6 rooms, 31 seats covering all 63 capabilities); `vikhyath/dashboard/{agents,api,server}.py`, `demo_events.json`, `static/{index.html,office.css,office.js}`; `vikhyath dashboard [--demo] [--open] [--port] [--idle-minutes]`; package data in `pyproject.toml`. D-043. |
| Result | The approved Agent Office runs live from the project's event log: agents light up on CAPABILITIES_SELECTED / CONTEXT_LOADED, wait on dependencies, block with a reason on failed verification, blocked tasks or risk alerts, and return to idle after 10 min; Browser QA is always disabled, Simplicity off unless asked for. Hosts and runtimes panels; activity log. |
| Tests | 236/236 (8 new in `tests/dashboard/test_dashboard.py`; 3 opt-in skipped). |
| Acceptance | ✔ every capability seated exactly once (validator catches double/missing seats) · ✔ fixture event sequences → exact states and bubble text · ✔ server binds 127.0.0.1 only, serves page + 5 JSON endpoints, 404 on path escape, 405 on POST (read-only) · ✔ stops by itself when idle, emitting DASHBOARD_STARTED / DASHBOARD_SLEEPING · ✔ no web fonts or external scripts (offline; CSP `default-src 'self'`) · ✔ event text inserted as text, never markup. |
| Deviations | Rendering is checked by the API/state tests and a served-page check, not by browser automation (D-035). A YAML pitfall was caught by the tests: a bare `off` parses as false, so fixed states are quoted. |
| Evidence | `docs/evidence/P23/run.md` |
| Rollback | `git revert` of the P23 commit. |

## P24 — Update & rollback · COMPLETED (2026-10-11)

| Item | Detail |
|---|---|
| Changes | `vikhyath/update/{__init__,core}.py`; CLI `vikhyath update`, `vikhyath rollback`, `vikhyath gc`; `tests/update/test_update.py`. D-045. |
| Result | Explicit, checked upstream updates that never touch the running bundle until everything passes; one-command rollback to a verified bundle; retention of current, previous and recent failures. |
| Tests | 242/242 (6 new; 3 opt-in skipped). |
| Acceptance | ✔ broken update (upstream removes a file a bundled skill links to) → failed with "dangling reference …", `current` unchanged · ✔ interrupted build (KeyboardInterrupt mid-transform) → `current` unchanged and intact · ✔ good update → new bundle active, `previous` = old, diff lists the changed bundled path and affected capability, the bundle records its new pin · ✔ rollback refuses a tampered bundle · ✔ gc keeps current/previous/recent failed, removes the rest and orphaned runtimes · ✔ real bundles: `rollback` → previous and back (`--to`), `gc --dry-run` lists 3 old bundles + 2 stale Graphify runtimes. |
| Deviations | The network fetch path (`git ls-tree` on a blobless clone) is not exercised offline; the same logic runs on local trees in the tests. Normal commands make no network calls (verified offline since P12: this machine has no DNS). |
| Evidence | `docs/evidence/P24/run.md` |
| Rollback | `git revert` of the P24 commit. |

## P25 — Diagnostics & measured benchmarks · COMPLETED (2026-10-11)

| Item | Detail |
|---|---|
| Changes | `vikhyath/diagnostics/benchmark.py` (`compare`, `render`, `--compare --out`); `vikhyath/diagnostics/doctor.py` (Host Environment + Supply Chain sections, redacted output); `vikhyath/bundle/closure.py` (absolute imports); rule excluding `graphify/tests/test_skillgen.py`; `docs/benchmarks/RESULTS.md`; `tests/unit/test_p25.py`. D-046. |
| Result (measured on this machine) | Every turn: OLD **31,792** est. tokens (ECC 2.2.3, Open Design 1.0.0, UI/UX Pro Max 2.13.0 descriptions) vs NEW **915** (own 13 skills/agents + 1,196 B L0). 22 spec tasks: OLD ≈ **1,019,809** vs NEW ≈ **176,408** est. tokens (**83 % less**). Routing **22/22**, p50 0.23 ms / p95 0.34 ms; L0 2 ms; L1+L2 p50 12 ms. Doctor on this machine: 50 passed, 0 failed, 10 warnings (3 separate plugins; Chrome DevTools/Playwright/Open Design/shadcn MCP servers enabled by them; 1 duplicate UI/UX design file). |
| Tests | 245/245 (3 new; 3 opt-in skipped). Bundle `a6c52114bc4d` known-good, 2,582 files, self-tests pass. |
| Acceptance | ✔ benchmarks measured, estimates labelled · ✔ planted host MCP (chrome-devtools) and `~/.claude.json` servers reported; secret-looking values never printed · ✔ the closure trace now catches function-local absolute imports (found and fixed one real gap). |
| Deviations | OLD per-task cost counts only the skill files a task triggers, not MCP tool schemas or hook output, so OLD is a lower bound. OLD routing accuracy is not measured (the host model chooses; no deterministic baseline). |
| Evidence | `docs/evidence/P25/run.md`, `docs/benchmarks/RESULTS.md` |
| Rollback | `git revert` of the P25 commit. |

## P26 — Documentation, migration and the Agylite rename · COMPLETED (2026-10-11)

| Item | Detail |
|---|---|
| Changes | Rename (D-044): package `agylite/`, CLI `agylite` (+ `vikhyath` alias), `~/.agylite` / `.agylite/` with pre-rename fallbacks, `AGYLITE_*` env (`VIKHYATH_HOME` still read), skills `agylite-*`, plugin `agylite@agylite-marketplace`, launcher `bin/agylite` (+ `bin/vikhyath`); 17 docs in `docs/architecture/` (incl. VERIFICATION_POLICY); `docs/migration/V1_TO_V2.md`; README, CLAUDE.md, AGENTS.md, CONTRIBUTING, CHANGELOG (2.0.0) rewritten; VERSION 2.0.0; Claude marketplace file generated by the adapter; CI checks `adapters render --check`. |
| Result | Docs describe the system as built, with measured numbers; the v1 claims ("zero vendoring", "runtime tested", "route to ECC") are gone. Bundle `07cd36edb5d9` (the rename changed transformed text only). |
| Tests | 245/245 (home fallback test covers fresh, legacy-only and both). Doctor 50/0, validate 22/0, adapter files current. |
| Deviations | The GitHub repository keeps its name (`Vikhyath-thelazycoder/vikhyath-ai-engineering-os`) until the owner renames it; audit and plan history keep the original names. |
| Rollback | `git revert` of the rename and docs commits; the `vikhyath` alias and legacy paths keep old setups working. |

## P27 — Integration, offline, hosts, final report · COMPLETED (2026-10-11)

| Item | Detail |
|---|---|
| Changes | `tests/integration/test_end_to_end.py` (whole flow with outbound network blocked); `route --project`; doc 22 §9 checklist closed; `docs/FINAL_REPORT.md`. |
| Result | 246 tests pass (+3 opt-in real-runtime Graphify tests pass against bundle `07cd36edb5d9`); doctor 50/0, validate 23/0, bundle intact, registry valid, adapter files current. Hosts: all FILES_PRESENT (Claude Code has v1.0.1 installed, others absent) — recorded as a limitation, not claimed. |
| Acceptance | ✔ end-to-end offline flow · ✔ doc 22 §9 all ✔ · ✔ final report with measured results and every limitation. |
| Evidence | `docs/evidence/P27/run.md`, `docs/FINAL_REPORT.md` |

## M7 review summary

M7 delivered the Agent Office dashboard, explicit update/rollback/gc, measured OLD vs NEW benchmarks (83 % fewer
est. tokens; 31.8k → 0.9k per turn; routing 22/22), host and supply-chain diagnostics, the Agylite rename with
compatibility aliases, the full documentation set and the final integration report. **The v2 transformation is
complete on the branch; release (merge to main, tag v2.0.0, reinstall in hosts) awaits the user's go-ahead.**

## P28 — Upstream tracking (weekly automatic updates) · COMPLETED (2026-10-11)

| Item | Detail |
|---|---|
| Request | User: upstreams update daily/weekly — the OS should pick up new commits automatically. |
| Changes | `config/upstreams.yaml`; `agylite/update/track.py` (check, mirror, latest, promote, schedule); `update()` accepts a mirror; CLI `agylite update --check \| --latest [--due] [--track] \| --promote \| --schedule install\|remove`; `.github/workflows/upstream-updates.yml`; `tests/update/test_track.py`. D-047. VERSION 2.1.0. |
| Result | Live check against GitHub: 11 of 15 upstreams have new commits since the 2026-10-03 audit. Real apply of Taste: 8 commits, mirror created, 13 bundled paths fetched, all checks passed, switched to bundle `392b5d77ffb9` (~75 s). |
| Tests | 251/251 (5 new, with real local git repositories as upstreams: check → latest via mirror, second run "none", incremental fetch of a further commit, broken upstream commit refused with current unchanged, due/manual/releases policies, promote, LaunchAgent opt-in; policy covers all 15 upstreams with their branches). |
| Rollback | `git revert`; `agylite rollback`; `agylite update --schedule remove`; disable the workflow. |

## P4–P27 — summary (file-level tasks: [FILE_LEVEL_PLAN.md](FILE_LEVEL_PLAN.md))

| Phase | Objective (outline) | Key acceptance criteria (outline) |
|---|---|---|
| P4 Core foundation | Python core package + `vikhyath` CLI; declared deps (fixes E-1); test harness; `scripts/{doctor,validate,benchmark}` become compatibility wrappers (§69). | Fresh venv: install + `vikhyath --version` + existing 20 tests pass (version assertions de-hardcoded). |
| P5 Provenance | Machine-readable provenance schema (§36), third-party notices tree (D-002), provenance validator. | Every bundled file traceable to repo+SHA+path+hash. |
| P6 Bundling | staging → extract → validate → bundle pipeline (§35); duplication control (§37); MCP stripping; known-good bundle snapshot. Replaces zero-vendor checks (D-001). | Bundle reproducible from pins; hashes match provenance; no MCP in bundle. |
| P7 Registry | One registry with full §13 metadata; retires `config/capabilities.yaml`, `integrations/*.yaml`, priority duplication (C-1). | Single source; schema-validated; web-QA classification CORE/OPTIONAL/FALLBACK recorded (§23A.13). |
| P8 Routing | Deterministic router per §15 (classification → domain → subdomain → capability set); semantic retrieval fallback only. | Spec routing examples (§14, §23A.14, §70) produce expected capability sets as tests. |
| P9 Context | Levels 0–3, budgets (§47), hash-keyed session cache (§17). | Measured bytes per level; cache hit skips reread. |
| P10 Project state | Compact `.vikhyath/` state, plan index (§49), decisions (§50–52), change classification (§54–56). | State read ≪ full docs; plan reconciliation test. |
| P11 Isolation | Structural per-project isolation (§2.4). | Concurrent A/B/C test: no cross-project reads. |
| P12 Codebase | Graphify integration as codebase-intelligence layer (§4.8, §23); failure fallback (§74). | Affected-file query narrows code surface on a fixture repo. |
| P13 Engineering | Engineering capabilities from ECC/Addy/Agency/gstack/Karpathy/Unlazy/Ponytail; lifecycle UNDERSTAND→RECONCILE; completion states; project doc templates; requirements question engine (§53). | Scenarios A, B, C (§70) route and plan correctly. |
| P14 Design | Unified design domain (OpenDesign + Taste + UI/UX Pro Max + merged Appllama native-mobile rules, D-034); inspectable anti-slop criteria (§27) as local token checks. | Scenario D routes to design only; mobile requests load the native rules; no duplicate design rules. |
| P15 Testing | Testing domain; **local test-first** verification engine (D-035): impact-based test selection, execution, diagnosis, reruns, static/build/security/a11y/perf checks, machine-readable evidence; browser only as a logged per-project exception the user operates. | Webhook change selects the right local suites; **no browser process ever started**; evidence recorded in project state. |
| P16 SEO | SEO domain; isolated, pinned BeyondSEO runtime with health/start/stop/test; evidence model FACT…UNKNOWN (§28). | Scenarios E, F, I; core env untouched by SEO deps. |
| P17 Media | Media domain from Brag (§29). | Scenario H (launch video) activates no backend capabilities. |
| P18 Observability | Event model (§30), history, redaction (§78–79). | Events emitted for full routing lifecycle; no secrets in logs. |
| P19–P22 Hosts | Thin adapters for Claude Code, Codex, Cursor, Antigravity (§33); separate statuses "files installed" vs. "host runtime verified" (§34). | Per-host evidence; no business logic in adapters. |
| P23 Dashboard | **Agent Office** (approved design D-043, `docs/design/agent-office-mockup.html`): pixel office, one agent per capability with live state from the event log; loopback-only, read-only, no daemon (§31–32). | Starts on demand, sleeps on idle, agent states follow a fixture event sequence exactly; reflects real state. |
| P24 Update/rollback | `vikhyath update` / `rollback` (§41–42). | Simulated broken update rolls back bundle+registry+provenance atomically. |
| P25 Diagnostics/benchmarks | Complete doctor (§59); measured token & performance benchmarks, OLD vs NEW (§92–93). | Benchmarks are measured, labeled estimates where tokenizer unavailable. |
| P26 Documentation | `docs/` per §80–83; README/CONTRIBUTING/SECURITY rewritten; migration guide (§69). | Docs describe the actual final architecture. |
| P27 Integration & report | Final test matrix (§91), offline validation (§45), host validations, final report (§95). | Every acceptance criterion in §94 has evidence or a recorded limitation. |

---

## Resume here (next session)

### What is left, in order (2026-12-27)

This table is the full remaining plan. The checklist under it keeps the history; where an old open box there disagrees,
this table wins.

| # | Work | State | Needs from the owner |
|---|---|---|---|
| 1 | **Step 7: product pipeline** (S7-0 to S7-7, section "Step 7 — product pipeline") | DONE 2026-12-27 (D-066); results in doc 28 §3 | Nothing |
| 2 | Release 2.7.0 with Step 7 | DONE 2026-12-27, tag v2.7.0 | Nothing |
| 3 | **Paid round 1:** ECC, then 3D websites, then design (section "Paid runs after Step 7") | ▶ RESUME: ECC done 2026-12-27, both gaps closed (R1-1b, 0.947 against 0.925); 3D suite done 2026-12-27 (R1-2: checks 100% against 82.5% for the original and 92.8% for no skill; gaps W1–W3 fixed in the 3D guide; repair re-tested: 12 min down to about 2, checks 9, 8, 10 of 10; W4, W5 now in the guide too, no paid re-test); design suite (R1-3) stopped by the owner 2026-12-27 after 5 of 27 sessions ($2.72, no judge scores); do not resume without the owner's word. To resume (22 left): the start command with `--suite design --runs 3 --model claude-sonnet-5-5 --judge-model claude-opus-5-6 --bundle ~/.agylite/bundles/948ed56f4029 --max-sessions 22 --yes-spend --resume ~/.agylite/benchmarks/quality/20261227T155451Z-design` | A yes before each suite |
| 4 | Fix what round 1 finds, with free checks | After round 1 | Nothing, unless a fix needs another paid run |
| 5 | **G3, reach:** L (Windows launcher, `npx skills` package), then I (free check that skills load on Codex or Cursor) | Planned | Access to a Windows computer for one real test |
| 6 | **Final paid run:** the remaining suites | Planned, cost worked out from a dry run first | Choose the scope and approve the cost |
| 7 | Results website, `PARITY_REPORT.md`, the waiting addy update | After the final run | Approve the addy update |

Waiting on a detail: the owner did the phone check of the 3D sample page on 2026-12-25; the phone model and the `?stats`
numbers are still to be added to doc 27 §7.

### Progress checklist (owner request 2026-10-23)

Done (on `main`):
- [x] Phase 0 setup · Phase 1 MP1 critical fixes · Phase 2 MP2 benchmarks · Phase 3 Plan B whole skills
- [x] Phase 4 MP3 engineering (+ skill-loading fix: the prompt hook carries the whole primary skill)
- [x] Phase 5 MP4 design (+ re-measure: design-taste inspector same / judge 0.92, pocock 0.71)
- [x] Phase 6 MP5 research, YouTube, Archify diagrams (paid: research same, archify = original, youtube 0.49 at n = 1)
- [x] Phase 7 browser verification on (D-049; gstack /qa installed: telemetry off, no global hooks)
- [x] Phase 8 MP6 update workflow (review → benchmark → owner approval)

- [x] The 7 owner-approved upstream updates (2026-10-23): agency, beacon, ecc, graphify, opendesign, uiuxpromax,
      ponytail — re-reviewed and approved one at a time, pins written into the repo, evidence/notices/cards
      regenerated, bundle 1bcd9beb5094 (self-tests pass), every gate green, pushed

Still to do:
- [x] **Owner request 2026-11-14 — skill and workflow quality upgrade. DONE 2026-11-15** (`docs/plan/SKILL_QUALITY_PLAN.md`,
  Phases 0–6): standard and strict free check; 14 entry skills, 3 agents and 7 guides rewritten or extended; 14 card
  finish lines fixed; hook finish line; two routing rules. Close: 528 tests, validate 24/24, doctor green, scratch
  bundle 983bee4b2e54 reproduces (ID unchanged), CHANGELOG "Unreleased". Owner 2026-11-15: no version bump until the
  candidate bundle is released; YouTube hook/title routing fixed; hook size checked on all 20 Step 5 prompts (the
  finish line changes delivery for none). **▶ RESUME at Step 5 below: dry run repeated 2026-11-15, 180 sessions,
  ≈ $143 (range $120–170). The owner APPROVED the estimate on 2026-11-15 but said not to start the paid run in that
  session: start it only on the owner's word, with `CLAUDE_CODE_OAUTH_TOKEN` exported (it was not set), detached,
  `--bundle` = a fresh scratch build of 983bee4b2e54. The two design routing problems found in the hook check were fixed on
  2026-11-15 (rule `static-page-brief` with `only_domains`; landing-conversion finish line in the hook); the eng-ecc
  misroutes (S3-2) are still open and will be measured as they are.**
- **Gap programme (owner 2026-11-15: all of A–L approved).** Source: `docs/research/open-source-frameworks-vs-agylite.md`
  (Superpowers, BMAD, Spec Kit, OpenSpec, Get Shit Done and Agent OS compared with Agylite). The proposals are merged
  into the steps below in this order; report and stop after each phase, every phase ends with all free checks green:
  - [x] **G1 — every-session basics. DONE 2026-11-15** (before the Step 5 paid run, so the one paid run measures them).
        - **5c, questions and chat are not work.** `prompt_hook.is_conversation` + `prompt_hook_conversation` in
          `config/discipline.yaml`: nothing is injected for a question about the plan or its status, or for a question
          or a reply opening with an acknowledgement that no routing rule matches. `task_patterns` ("can you…",
          "please fix…") always route. Tried on 14 real prompts of the 2026-11-15 session: 14 as wanted.
        - **A, `agylite next`.** `agylite/project/resume.py` `next_step`: open blocking question → handoff → task to
          verify → task in progress → blocked task → first planned task → add tasks / nothing open. RECONCILE in
          `config/lifecycle.yaml` now ends with `agylite next`.
        - **B, small change.** `small_change` in `config/routing.yaml` (phrases, `unless`, steps UNDERSTAND →
          IMPLEMENT → VERIFY): no completion gate, and the hook sends three lines, no skill, no cards. Route schema 9
          (`small_change`). Limit: it applies only when the request routes to a capability; "Fix the typo in the
          footer" matches nothing and gets no hook at all, as before.
        - **C, handoff.** `agylite handoff write|show|clear` (`.agylite` state dir, `handoff.yaml`, 600 characters per
          field); the session start shows it before the other state lines; `agylite next` returns its `next`.
        - **D, announce.** One hook line after the skill line ("Say which skill you are using, and make a todo per
          step."), one "habits" line in L0 on every host, rule 8 in the `CONTRIBUTING.md` standard. The 14 entry
          skills were not edited: `agylite-design` is at 6,499 of 6,500 bytes.
        - **Checks:** 535 tests, `validate` 24/24, `doctor` green, adapters current, skill check clean. Scratch bundle
          rebuilt: still 983bee4b2e54, live bundle untouched. Step 5 dry run: still 180 sessions. Hook size on the
          20 Step 5 prompts: +57 characters each, delivery unchanged for all 20; `click-path-audit` is at 9,579 of
          9,600 (21 spare). None of the 20 Step 5 prompts is silenced by 5c or treated as a small change.
        - **Not checked:** the task prompts of the older suites (eng-addy, eng-ponytail, eng-pocock, research,
          youtube, design-taste, design-extract, browser-qa) against 5c and the small-change phrases; check before
          the Final run. No real session has run with these changes yet.
  - [ ] Step 5 (paid batch) — **STARTED 2026-11-15, owner: one suite at a time; review each before the next.**
        Candidate bundle (permanent copy, hashes verified): `~/.agylite/benchmarks/candidates/983bee4b2e54` (built from
        main 3177e30 in a scratch home; the live `~/.agylite` stays on 6c8821eb00b7). Order and progress:
        - [x] security 18 — **DONE 2026-11-19, $4.48, verdict SAME**: expectations 1.0 on every arm; cost no skill
          $1.36 / original $1.35 / AgyLite $1.77, time 278 / 305 / 335 s. The tasks are at ceiling (no skill already
          1.0); the 3 original webhook cells never used their skill (no re-run, owner accepted). Follow-up: harder
          security tasks (forged/replayed webhook, spoofable IP header in rate limits, report-only CSP). Report
          `~/.agylite/benchmarks/quality/20261119T171128Z-security/report.json`.
        - [ ] spec-review 18 (≈ $32) — **STOPPED by the owner 2026-11-19 after 4 of 18 cells, ≈ $7.89 + one killed
          cell** (log `~/.agylite/benchmarks/step5-spec-review.log`, run `quality/20261119T174250Z-spec-review`). All 4
          scored 1.0. export-spec: no skill $0.24 (5 turns, no subagents) · original $2.48 (8 EGM subagents, Stages
          5–8) · AgyLite $4.88 (13 EGM subagents: it treated the doc as spec + plan and ran Stage 9 plus one re-audit
          round; every subagent inherits Opus). Cause: the EGM skill's own multi-agent flow, not Agylite routing; the
          expectations are at ceiling, so the extra reviewers buy nothing measurable. Decide with the owner before
          resuming: reviewer model, stage choice for small docs, harder expectations, or drop/shrink the suite.
          **Owner 2026-11-20: one pass instead of EGM's subagents.** `capabilities/engineering/spec-review/GUIDE.md`
          (EGM's eight lenses + keep/fix/ask resolve, no subagents) is now the primary skill; the full EGM flow only
          when the user asks for it by name; the "Stop" line for hosts without subagents removed. Re-run this suite
          with a candidate bundle built after this change (after the other suites; they do not touch spec review).
        - [x] design-elaya 18 — **DONE 2026-11-22, $22.66 recorded (+ one uncosted cell), verdict INCONCLUSIVE by
          formula, AgyLite best in practice.** Stopped by a usage limit at 17/18 on 2026-11-20, resumed 2026-11-22.
          No skill / Elaya / AgyLite: conversion 1 / 1 / 1 (ceiling); inspector_fail 10.3 / 12.2 / 0.83; lint_fail
          14 / 14.7 / 0. "Inconclusive" = the retention formula: Elaya is worse than no skill, so there is no upstream
          gain to retain. Cost $2.77 / $6.15 / $13.74 (AgyLite ≈ $2.75 per cell, 2.2× Elaya); agent time 817 / 2,147 /
          4,494 s. Findings: **(S5-1)** ledgerly agylite run 2 was cut off mid-session (trace ends without a result
          event, cost None) yet was graded and kept (inspector 5): the runner must mark a cell without a result
          event as an error, and `--resume` must re-run it. **(S5-2)** AgyLite design cost and time: look at what
          the design route loads (4 capabilities in a cell) before the `design` suite. Report
          `~/.agylite/benchmarks/quality/20261120T151644Z-design-elaya/report.json`.
          **S5-1 FIXED 2026-11-22:** `harness.run_session` marks a killed session or one without a result event as
          `error` ("session cut off …"); `tier1.score` leaves error cells out and `_valid` already makes `--resume`
          redo them (test `test_a_cut_off_session_is_an_error_not_scored_and_redone_on_resume`; 537 tests,
          validate 24/24). **S5-2 checked 2026-11-22, no change:** AgyLite cells make 41–70 tool calls (Elaya 8–14,
          no skill 1–7); they are the Taste draw → lint → inspect → fix loop that brings both counts to 0, not extra
          routed skills.
        - **Owner 2026-11-22: from now on paid runs use a cheaper model than Opus (Sonnet 5.5 or Haiku 5.5),** via
          `--model` / `--judge-model`. All three arms of a suite run on the same model, so a suite's verdict holds;
          rows on Sonnet/Haiku are not comparable with the Opus rows above (security, design-elaya).
        - [x] design 27 — **DONE 2026-11-27 (Sonnet 5.5, judge Sonnet), $15.02, verdict INCONCLUSIVE by formula,
          AgyLite best on every metric.** Stopped by the owner at 20/27 on 2026-11-22, resumed 2026-11-27 (9 cells).
          No skill / original / AgyLite: inspector_fail 4.44 / 5 / 0.5; lint_fail 2.67 / 3.33 / 0; judge 6.61 / 6.52 /
          7.66. Inconclusive = the original is no better than no skill, so there is no upstream gain to retain. Cost
          $2.80 / $3.01 / $9.21 (3.1×), agent time 1,030 / 1,256 / 4,956 s. Findings: **(S5-3)** `10__agylite__0` timed
          out at 1,500 s twice (the other two AgyLite runs of task 10 finished, 0 / 0): look at its trace; AgyLite n = 2
          there. **(S5-4)** 6 of 9 original cells (tasks 5 and 10) never used their skill. **(S5-5)** the prompt hook
          still routes task-notification events as work (17–41 KB per event this session); extend 5c to skip them.
          Report `~/.agylite/benchmarks/quality/20261122T065009Z-design/report.json`.
          **Step 5b triage (2026-12-02):** S5-5 FIXED — `prompt_hook.build` skips prompts that start with
          `<task-notification>` (test in `test_silent_cases`). S5-3 RECORDED — the 25 min had no hung step: the agent ran
          its own headless-Chrome screenshot loop ~8 times (100–200 s each) and never used `agylite verify --browser` or
          Taste inspect; a fix is skill text and needs a paid re-measure, so it moves to the Hallmark/design work. S5-4
          RECORDED — an upstream-arm property (the original skill is optional to the agent), not an AgyLite defect.
        - [ ] eng-ecc 54 (≈ $11 on Opus) · [ ] diagram-archify 45 (≈ $21) · [ ] spec-review re-run — all on Sonnet 5.5
          (`--model claude-sonnet-5-5 --judge-model claude-opus-5-5`; owner 2026-12-02: Sonnet runs, Opus judges, so judge scores are not comparable with the Sonnet-judged design suite). **ON HOLD (owner 2026-11-27): do not start eng-ecc or the other remaining suites until the owner picks them up again; ask first.**
        **Owner 2026-11-15: the token may live in the macOS Keychain** (item `agylite-bench`, stored once by the owner
        with `security add-generic-password -a "$USER" -s agylite-bench -w`), so the agent can start each suite:
        `export CLAUDE_CODE_OAUTH_TOKEN=$(security find-generic-password -s agylite-bench -w)` in the same command,
        never echoed, never in a plain file. Without the Keychain item the owner runs it from their own terminal
        (detached, so a closed Claude Code session does not stop it):
        ```bash
        cd ~/Developer/vikhyath-ai-engineering-os
        export CLAUDE_CODE_OAUTH_TOKEN=…   # from `claude setup-token`
        export AGYLITE_HOME=~/.agylite AGYLITE_NO_AUTO_UPDATE=1
        export PATH=$(echo "$PATH" | tr : '\n' | grep -v '.agylite/core/bin' | paste -sd: -)
        S=security   # then spec-review, design-elaya, design, eng-ecc, diagram-archify
        nohup caffeinate -ims env PYTHONPATH=. python -u -m agylite.cli benchmark --quality --tier 1 --suite $S --runs 3 \
          --bundle ~/.agylite/benchmarks/candidates/983bee4b2e54 --yes-spend > ~/.agylite/benchmarks/step5-$S.log 2>&1 &
        ```
        A stopped suite prints its own `--resume` line in the log. No engine or code change between suites (the
        earlier owner rule for paid chunks), so the suites measure the same thing.
  - [x] Then Step 5b (release). **DONE 2026-12-02: v2.2.0 published** (tag `v2.2.0`, bundle 983bee4b2e54). ▶ Next: PP1.
  - [x] **PP1 — requirement catalogue DONE 2026-12-02.**
  - [x] **PP2 — product detector and intake DONE 2026-12-02.**
  - [x] **PP3 — plan and documents from the profile DONE 2026-12-02.**
  - [x] **PP4 — capability, routing and the release gate DONE 2026-12-02.**
  - [x] **PP6 — close DONE 2026-12-02.** Production profiles are complete; PP5 was closed with Step 7 on 2026-12-27.
        ▶ Next: the Hallmark audit, then G2 (order below); releasing PP1–PP4 as 2.3.0 needs the owner's word.
  - [x] **SP — Single plugin (owner 2026-12-02, D-055), DONE 2026-12-02 (v2.2.1).** Everything ships inside the Agylite plugin:
        - [x] SP1 engine self-setup (DONE 2026-12-02: fresh HOME + plugin folder only → session 1 "setting itself up",
              session 2 L0 on v2.2.0; skipped under AGYLITE_PLUGIN_SOURCE so benchmark cells never install): the first session start runs `scripts/install` from the plugin's own source in the
              background (same lock and log as the auto-update); the launcher's "not set up yet" message becomes "setting
              up, ready next session"; the curl line stays as a manual fallback. Test: fresh HOME, plugin only → engine.
        - [x] SP2 gstack inside Agylite (DONE 2026-12-02: real install into a scratch home → ready, pinned b04cc35, 59
              skills in the private folder, ~/.claude/skills and settings.json unchanged, qa/SKILL.md 26 private paths and 0
              default ones; gstack's data folder stays ~/.gstack, data only; TRANSFORM_VERSION 11, so a new bundle id): `/qa` and `browse` install into `$AGYLITE_HOME/runtimes/gstack` (pinned commit,
              telemetry and update check off, no global hooks) and `testing/browser-qa` points there; no skills land in
              `~/.claude/skills`. Removing the old `~/.claude/skills/gstack` install: ask the owner first.
        - [x] SP3 (DONE 2026-12-02; README FAQ on browser verification corrected to D-049 too) one install command in README and CLAUDE.md; `doctor` warns when a separate gstack install remains.
        - [x] SP4 (DONE 2026-12-02: v2.2.1 published, bundle ff771c6004f8; plugin-only fresh HOME → v2.2.1, doctor 63/0,
              validate 24/24, no ~/.claude/skills created) release 2.2.1 after tests, validate, doctor and a scratch-HOME plugin-only install pass (ask first).
  - [ ] **Production profiles (PP) — widened from "Security profiles" (owner 2026-11-19; widened by the owner
        2026-11-27, D-054), right after Step 5b.** Goal: the user describes a product idea, says "make the plan", and
        Agylite works out the product type (static site, content site, web app, e-commerce, marketplace, Android/iOS
        app, API, CLI), its facets (accounts, payments, subscriptions, admin, uploads, AI, user content, children…) and
        markets (India, EU, UK, US), then writes every security, privacy, reliability, cost and launch rule that type
        needs into the project's plan and documents, each in its phase with a test, and asks only what it cannot tell.
        Sources: the owner's playbook (`docs/research/production/security-privacy-playbook.md`), a 103-item pre-launch
        checklist and web research → gaps and the module matrix in
        `docs/research/production/production-readiness-gaps.md`. Steps PP0–PP6 in the detailed section
        "Production profiles (PP) — detailed" below. **PP0 done 2026-11-27.** PP1–PP3 change no routing, skill or
        bundle, so they could start before Step 5b if the owner wants; PP4 (routing and the new capability) waits for
        Step 5b. The 2026-11-19 items (core, +auth, +e-commerce, +admin/CMS, +AI, +public API, infra, monitoring, the
        owner's two shipped projects distilled generically, no client or project names) are all inside the catalogue.
        Report after each PP step; report before Step 7 uses it.
  - [ ] **O56 — Opus 5.6 working rules (owner 2026-12-22, D-056), before the Hallmark audit.** Goal: the same
        quality with less time and fewer tokens. Steps O56-0 to O56-5 in "Opus 5.6 (O56) — detailed" below.
        **O56-0 to O56-4 done 2026-12-22**; O56-5 (paid) runs together with the paid part of O57-6.
  - [ ] **O57 — context diet (owner 2026-12-22, D-057). After O56-1, before the Hallmark audit.** Goal: a prompt loads
        about 2,000–2,500 tokens of skill text instead of up to 10,000–12,000, with no loss of quality. Steps O57-0 to
        O57-6 in "Context diet (O57) — detailed" below. **O57-0 and O57-1 done 2026-12-22**; O57-3 approved by the owner. O57-2 and O57-2b
        (Claude chooses the skill when the script is unsure, D-058) and O57-3 (cores, D-059) done 2026-12-22. O57-4 (block rules) and O57-5 (one check command, about 25 s; prompt audit) done 2026-12-22.
        O57-6 free part done 2026-12-22 (median 2,414 → 1,802
        tokens, largest 11,545 → 4,541). O57-6 paid stages 1 and 2 done and the findings fixed 2026-12-23. Page 5 measured again 2026-12-23 (see O57-6). **v2.3.0 published 2026-12-23** (tag `v2.3.0`, bundle fd4526d2248f). **v2.3.1** (same day, same bundle) fixes its size test. ▶ NEXT: the owner's choice.
  - [x] **Hallmark audit (owner 2026-11-19, after Step 5; audit, then decide).** `Nutlope/hallmark` (MIT, anti-AI-slop
        frontend design skill: build/audit/redesign/study, 22 themes, 65 pre-ship gates) is not bundled. Through the
        update-review process: pin, hash, scan, license; overlap audit against taste, uiuxpromax, opendesign and
        designlang; adopt only what is new (likely the pre-ship gates and audit mode); prove it in the design paid
        suite before routing to it.
        **Audit done 2026-12-23** (`docs/audit/25_HALLMARK_AUDIT.md`): recommended not to bundle it, because Taste owns
        the job and the missing checks found no faults in our saved pages. **Closed as not
        added** (owner 2026-12-23, D-060). The 1920 px check found one small fault in 12 pages: no rule (doc 25 §5).
  - [x] **G2 — safety and learning. DONE 2026-12-23 (unreleased):** **E** session diagnosis from the event log (`agylite diagnose`) and a project
        pitfalls file; **F** injection check on `agylite research read` output and on files written to the plan.
        **E, first half, done 2026-12-23:** `agylite diagnose` (`agylite/events/diagnose.py`), unreleased.
        **E, second half, done 2026-12-23:** `agylite pitfalls add|list|remove` (`agylite/project/pitfalls.py`,
        `.agylite/pitfalls.yaml`), unreleased; `diagnose` points to it.
        **F, done 2026-12-23:** `agylite/events/injection.py` (Beacon's rules; warns, never blocks) on `research read`,
        `plan add-task`, `plan reconcile` and `plan show`. Left out: the other `research` commands (comments,
        transcripts, feeds), and handoff, pitfalls and decisions. ▶ NEXT: category view, on the owner's word.
  - [x] Category view. DONE 2026-12-23 (unreleased): `agylite skills list [area]`.
  - [x] Step 6 (widened). **DONE 2026-12-23.** Group 1 (backend at scale, D-061, doc 26) done, unreleased:
        bundle 796f10170c60, routing, `engineering/realtime` guide, tests; seven per-skill text limits (owner
        2026-12-23). Its paid suite moves to the Final run.
        Groups 2 and 3 (AI systems, databases, running it, email, i18n, auth, app store, offline; D-062, doc 26 §6–10)
        done 2026-12-23. G and H done 2026-12-23 (D-063). Leftovers done 2026-12-24 (D-064): guides for analytics,
        privacy, cloud cost, incidents and files; eight more cores; `agylite skills approve`. All of it is released in
        2.5.0. Step 7 followed, see "Step 7 — product pipeline". Step 6 also took **G** project-local skills and routing rules (a
        folder in the project, checked by `validate`) and **H** a conventions file learned from the codebase and
        injected with the route, because both change how skills are found and loaded.
  - [x] **3D websites (3D-0 to 3D-5, owner request 2026-12-25, D-065).** Detailed section "3D websites (3D)".
        3D-0 (audit), 3D-1 (13 three.js skills bundled), 3D-2 (guide and recipes, doc 27 §5), 3D-3 (routes, doc 27 §6)
        3D-4 (proof page, doc 27 §7) and 3D-5 (scratch install, doc 27 §8) done, released as
        2.6.0 on 2026-12-25. The owner checked a phone (numbers not recorded yet). The paid
        comparison runs right after Step 7 (owner 2026-12-25).
  - [x] Step 7 — **J** the product pipeline (built on A, B and C) with an unattended mode and stop conditions, and
        **K** implementer subagents per task with a review and fix loop. Done 2026-12-27, detailed
        section "Step 7 — product pipeline"; results in doc 28.
  - [ ] **Paid round 1 (owner 2026-12-25: after Step 7):** ECC, 3D websites, design. Section "Paid runs after Step 7".
  - [ ] **G3 — reach:** **I** a free skill-trigger check on Codex or Cursor; **L** a
        Windows launcher and an `npx skills` package of the entry skills.
  - [ ] Final (paid) and the results website, as planned.
  Each of A–L gets tests; anything Agylite writes (a skill, guide or card) follows the standard in `CONTRIBUTING.md`.
- **Owner plan 2026-11-02 (new upstreams, D-051), in this order; report and stop after each step:**
  - [x] Step 1 — stage and audit Elaya (`elayadesign/ai-design-skills@456d9e0`), Cloudflare
        (`cloudflare/security-audit-skill@c1c8a8c`) and Trail of Bits (`trailofbits/skills@2be6433`): pins, hashes,
        scans, licenses, one-owner-per-job overlap plan → `docs/audit/23_NEW_UPSTREAMS_OVERLAP_AUDIT.md`,
        `docs/audit/evidence/candidates/`. Nothing bundled; the paid run's bundle stays frozen. Also: `test_p25`
        ceiling 8,000 → 10,000 bytes (owner: quality first; it failed at 8,005 on clean main)
  - [x] Step 2 — finish the Phase 9 paid run on the frozen bundle. **DONE 2026-11-05:** chunks 1–3, 9 suites,
        378 sessions, $119.29; every chunk reviewed (C1-1…C1-12, C2-1…C2-5, C3-1…C3-8)
  - [x] Step 3 — **CLOSED 2026-11-13** (verdicts: PARITY_REPORT "Step 3 verdicts"; owner accepted design-taste's partial 5/9 result, archify deferred to Step 5). Code parts 1–6 + new suites done 2026-11-12. History: paused by the owner 2026-11-05, before any fix. Done: `docs/plan/PARITY_REPORT.md` (results,
        findings, fix order). Not started: every code fix. Already handled outside code: C1-6 (run recovered by
        hand), C1-9 (grader scores question-only answers 0), C2-3 (browser runtime installed), C2-4 (resume
        commands), C2-5 (`caffeinate`). Open: C1-1…C1-5, C1-7, C1-8, C1-10…C1-12, C2-1, C2-2, C3-1…C3-8.
        **Owner 2026-11-10: go part by part, in the report's order: 1 measurement → 2 hook ≤ 9–10k chars → 3 routing →
        4 Ponytail exemption → 5 fixed overhead → 6 robustness and bookkeeping; report after each part.**
        - **(Historical) Step 3 re-measurement block — done; kept for its commands.** Started 2026-11-12 15:17 IST,
          detached (`nohup caffeinate`), `AGYLITE_BENCH_HOME=real` (token pastes failed; Keychain reads blocked for the
          agent), 8 suites, AgyLite arm only, 111 sessions, ≈ $40. Log: `~/.agylite/benchmarks/remeasure.log`.
          **Done:** eng-pocock 30/30 → AgyLite 0.86 vs original 0.75 vs no skill 0.53 (Phase 9: 0.77), $4.95 vs $5.44
          (ledger row 24, PARITY_REPORT "Step 3 re-measurement"). **Also done (notes in ledger + report):** eng-addy
          0.954 vs original 1.00 (gap = C1-2 severity labels), eng-ponytail same quality but +22% cost, research 1 =
          original, youtube hook 70.7 vs 71.4 (regression fixed), browser-qa 5/5, design-extract = original. Step 3 below
          also done (asked counter + grader-parse fix, tests). **design-taste stopped by the owner 2026-11-12 19:45 IST** after 5/9
          cells (run 20261112T130841Z, $11.80): inspector 0 and lint 0 in all 5, no judge (it runs after the last cell),
          no report.json (ledger note only). Nothing is running. To finish: re-run design-taste with the loop below for
          that suite alone (≈ $22) or accept the partial result.
          **Next session, in order:**
          1. `tail -30 ~/.agylite/benchmarks/remeasure.log` and `pgrep -fl "agylite.cli benchmark"`. Still running →
             wait. Stopped on a usage limit → run the `--resume` line it printed, prefixed with
             `env AGYLITE_BENCH_HOME=real nohup caffeinate -ims` and `> ~/.agylite/benchmarks/remeasure.log 2>&1 &`; any
             suite after it in the list must be started again with the same loop (drop the suites already done).
          2. For each finished suite: read `<run>/report.json`, compare with its Phase 9 ledger row, add a row note
             (`ledger.load()` → `next_step`), and add a line to PARITY_REPORT "Step 3 re-measurement".
          3. Fix the C1-9 "asked" counter (it misses questions followed by Ponytail's closing lines), with a test.
          4. diagram-archify (45 cells, all three arms) needs the per-session HOME and a real
             `CLAUDE_CODE_OAUTH_TOKEN` (`echo ${#CLAUDE_CODE_OAUTH_TOKEN}` ≈ 100; the owner copies the long
             `sk-ant-oat01-…` line, then `export CLAUDE_CODE_OAUTH_TOKEN="$(pbpaste | tr -d '[:space:]')"`), then
             `cd <checkout> && nohup caffeinate -ims env PYTHONPATH=. python -u -m agylite.cli benchmark --quality
             --tier 1 --suite diagram-archify --runs 3 --yes-spend > ~/.agylite/benchmarks/archify.log 2>&1 &`.
          5. Close Step 3: verdict per suite in PARITY_REPORT, then Step 4.
          sessions (eng-pocock, eng-addy, eng-ponytail, research, youtube, browser-qa, design-extract, design-taste;
          other arms reused) + diagram-archify 45 (all arms) = **156 sessions, ≈ $61** from the ledger's last AgyLite
          costs (design-taste $22, archify $21, pocock $6, …) plus graders/judges; no runtime missing. The new suites
          (eng-ecc 54, design 27) are NOT in this run (Step 5 batch). Command: the block below.
        - [x] **New suites, dry-run only (2026-11-12).** `eng-ecc`: ECC owns 7 capabilities' primaries; 6 cases (one
          per skill, Addy's shape and grader, Node fixtures with planted defects, expectations from each skill's own
          steps; the original arm reads the SKILL.md at the pinned commit from staging). Left out: benchmark-methodology.
          `design`: Open Design + UI UX Pro Max against both originals together (the 7 skills AgyLite routes to,
          exported whole from their pinned commits by `git archive`), on Taste evals 5, 8, 10 with design-taste's
          inspector, lint and blind judge; Elaya joins after Step 4, Astryx after 4b. BeyondSEO: no paid suite (owner
          default); a free test runs the real runtime through `agylite.runtimes.seo` on a local site with planted
          defects (`tests/fixtures/seo/planted-site`): crawl finds all 5, repeats identically, offline audit works.
          Tests: 2 suite tests, 3 SEO runtime tests; 497 OK, validate 23/23.
          **Findings for Step 4 (not fixed; out of this task's scope):** S3-1: ECC's `benchmark-methodology` (primary
          of `testing/performance`) benchmarks a design studio's brand positioning, not software performance — wrong
          owner. S3-2: AgyLite leads with an ECC skill on 0 of the 6 eng-ecc prompts; "GET /markets gets slower … Fix
          listMarkets" routes to `youtube/analytics`; onboarding → addy documentation, bug check → gstack/ship,
          verify branch → ponytail-review. S3-3: the local upstream clones in ~/Developer/os are off their pins for
          open-design (3b0df90 vs e03d5c2) and ui-ux-pro-max-skill (56ea9cf vs 28327f2) and lack the pinned commits;
          the new runners export from staging instead, but older runners still read those clones.
          Owner, once: `claude setup-token`, then `export CLAUDE_CODE_OAUTH_TOKEN=…` in the shell that starts the run
          (never in a file; a paid run refuses without it). Dry-run every suite first (drop `--yes-spend`, add
          `--dry-run`; it also names missing runtimes). Run detached, awake, without `|| exit` chains (C2-4, C2-5, C3-8):
          ```bash
          cd <checkout> && command -v agylite >/dev/null && echo "installed agylite on PATH: AGYLITE_PLUGIN_SOURCE pins the arm anyway"
          nohup caffeinate -ims sh -c 'for s in eng-pocock eng-addy eng-ponytail research youtube browser-qa design-extract design-taste; do
            env PYTHONPATH=. python -u -m agylite.cli benchmark --quality --tier 1 --suite $s --runs 3 --arms agylite \
              --reuse-from "$(ls -d ~/.agylite/benchmarks/quality/*-$s | tail -1)" --yes-spend; done
            env PYTHONPATH=. python -u -m agylite.cli benchmark --quality --tier 1 --suite diagram-archify --runs 3 --yes-spend' \
            > ~/.agylite/benchmarks/remeasure.log 2>&1 &
          ```
          A non-pass verdict exits non-zero; `;`/`for` keeps going (never `&&`/`|| exit` between suites). Watch with
          `tail -f ~/.agylite/benchmarks/remeasure.log`; closing Claude Code no longer kills it (`nohup`). Then the
          dry-run-only suites for the untested upstreams (Step 3 item below).
        - [x] **Part 6 — robustness and bookkeeping (2026-11-12).** C1-6: `agylite_home_for` copies a candidate bundle
          into the run (no link into a scratchpad). C1-7: `doctor` reports staging off its pins, and `bundle fetch` now
          resets the staging `bundle build` reads (the checkout's `.staging` when present; it used to reset
          `~/.agylite/staging` only); ran it: the 8 drifted repos are back on their pins, a build reproduces
          6c8821eb00b7. C1-8: `capabilities_selected` counts PROMPT_ROUTED capabilities. C1-12: a run writes
          `start.json` (commit at start, or the frozen snapshot's on an old resumed run) and the ledger row uses it.
          C2-3: suites declare `runtimes:` (browser-qa: browser); the dry run names a missing one and a paid run refuses;
          the stale "missing" browser-qa ledger row is marked superseded. C2-4/C2-5/C3-8: the resume block above.
          **Temporary HOME per session (owner 2026-11-10, option 1) built:** every `run_session` gets
          `HOME=<run_dir>/home/<label>`, with only the arm's declared home `reads` linked in (browser-qa: gstack's
          install, `~/.gstack`, Playwright's browsers); the token passes through the environment and is never written.
          This also closes C3-9 for runs (`~/.agylite/youtube/voice.md` is the session's own, empty). Not covered: the
          eng-ponytail suite runs Ponytail's own upstream runner, not `run_session`. 6 tests; 492 OK, validate 23/23.
          **Part 5 follow-up done (owner 2026-11-12: "whichever is best", option b):** 13 entry skills carry
          `disable-model-invocation: true`, so Claude Code (the prompt hook routes every prompt) no longer loads their
          descriptions (~3 KB) on every turn; they stay user-invocable (`/agylite:…`). `agylite-routing` keeps its
          description as the fallback for unrouted prompts. Cursor's installed copies drop the flag (Cursor honours
          it and has no hook); Codex reads `skills/` directly and is expected to ignore the field (its own
          implicit-invocation setting is separate); not verified on a live Codex install. 1 test; 486 OK.
        - [x] **Part 5 — fixed overhead (2026-11-12, C1-3 / C1-4 / C3-6).** (1) On hosts whose plugin routes every prompt
          (`levels.PROMPT_HOOK_HOSTS` = claude-code, hook on), L0's capability list becomes one line that says each
          prompt arrives routed and not to run `agylite route` / `context` again: L0 4,706 → 3,687 bytes on every turn.
          (2) The hook sends no route cards when a skill rides along (cards stay as the fallback when there is none).
          (3) "Done means: agylite verify passes" only on code-change types (`change_type_adds.types`), not on diagram,
          youtube, research, design or docs routes. Hook bytes on the real bundle: TDD 4,769 → 4,286, diagram 1,181 →
          458, youtube 4,243 → 3,656, research 4,235 → 3,020, bug fix 9,375 (cards were already squeezed out by the
          cap). Tests: 1 L0 test, 1 hook test; 485 tests OK, validate 23/23.
        - [x] **Part 4 — Ponytail exemption (2026-11-12, C2-1 / C3-3, owner: option A).** L0 loads before the prompt,
          so the prompt hook lifts Ponytail for one task: when the route's lead capability matches
          `config/discipline.yaml` `ponytail_exempt` (`youtube/*`, `media/*`, `engineering/diagrams`), the line after
          the route says Ponytail lite is off for this task and to do every iteration the skill asks for. All three
          youtube and all five archify benchmark prompts get it; code routes do not. 1 hook test; 483 tests OK,
          validate 23/23. Whether youtube hookscore iterations and archify's auth participant recover is for the paid
          re-measurement (option B, an iterate rule in the skills, stays the fallback).
        - [x] **Part 3 — routing (2026-11-12, C1-5 / C1-11 / C3-5).** (1) The hook carries at most the lead skill and
          its overlap partner: the route's second whole skill (another domain) no longer rides as a 3rd skill or an
          "Also load" command (`agylite context --route` still loads two). (2) Rules may be `only: true` (the route keeps
          only what `only` rules select) and set `change_type`; the three diagram rules use both, so every Phase 9
          archify prompt routes `DOCUMENTATION_CHANGE · engineering/diagrams` (was SECURITY/MEDIA with 3–7 engineering
          capabilities: "validates the JWT", "showcase quality profile"). Shortcut: a mixed "fix X and draw its diagram"
          routes the diagram only. (3) Static pages (static html, html/css/js, …) no longer fire `new-product`
          (planning, architecture, test strategy); `new-product-ui` keeps its own list, so they keep design direction.
          (4) A route wholly in one non-engineering domain turns a generic NEW_FEATURE/FEATURE_CHANGE ("make", "build")
          into that domain's type: taste tasks 1/2/7/10 route `DESIGN_CHANGE` with design capabilities only (no
          completion gate, no engineering cards). (5) New rule `code-identifier`: code in backticks (`mailer.send`) is
          engineering/implementation; Ponytail scope-recipients went to slides by BM25 on "message"/"per". Hook now:
          bug fix 9,369 chars (diagnosing-bugs only), TDD 4,749, diagram 970, static page 1,721. Tests: 3 new routing
          scenarios, `mp5-architecture-diagram` now forbids engineering/architecture, 1 hook test (no 2nd whole skill).
          481 tests OK, validate 23/23.
        - [x] **Part 2 — hook ≤ 9,600 chars (2026-11-12, C1-2 / C1-10 / C2-2).** `prompt_hook.max_chars: 9600` replaces
          `primary_skill_max_tokens` / `overlap_skill_max_tokens`; the whole hook (route lines, skills, cards) stays
          under it. Order: lead skill whole → its overlap partner only if it still fits → cards in what is left. A
          lead over the cap becomes one line, "read the whole skill <id> and follow it: <absolute SKILL.md path>"
          (archify ≈ 20k, Taste ≈ 43k chars). A skill read but not sent is dropped from the session cache
          (`ContextLoader.forget`), so a later prompt does not call it "already in context". Measured on the bundle
          6c8821eb00b7 with the checkout engine: bug fix 22,449 → 9,462 chars (diagnosing-bugs inline, Addy partner
          left out), TDD 22,643 → 7,115 (tdd inline), diagram 21,394 → 1,804 (Read path), landing 44,260 → 3,149 (Read
          path), research 4,211 and youtube 4,033 unchanged. Tests: cap in range and respected, over-cap lead → Read
          line and not cached, partner left out before the lead, cards dropped before the partner. Also: two launcher
          tests no longer inherit the caller's `AGYLITE_PLUGIN_SOURCE` (they failed under `agylite validate` run with
          it). 481 tests OK, validate 23/23. Open for part 3: BUG_FIX/TDD still add a 3rd skill as a load command (C1-11).
        - [x] **Part 1 — measurement (2026-11-10, commit `e2e3446`).** C1-1: `bin/agylite` honours `AGYLITE_PLUGIN_SOURCE=1` (skips
          `$AGYLITE_HOME/core` and PATH), the AgyLite arm sets it, `SESSION_STARTED` records `details.engine`, and
          `harness.engine_error` makes a cell invalid when the engine is not the run's snapshot (or never started).
          C3-2: `harness.skill_sources` (upstream clones, `~/.claude/plugins|skills`, the checkout's `.staging`/`new`,
          the engine home's bundles/candidates/quality/core/src/staging/runtimes); every session gets
          `--disallowedTools Read(//<source>/**)` for sources it does not use, and `skill_source_reads` scans every tool
          call (Bash included): a read of such a source, or a search of a folder holding one, is an isolation error.
          Arms declare what they use (`ArmSetup.reads`; both browser-qa arms read gstack's install). Replayed on all 288
          Phase 9 traces: exactly the 15 diagram-archify no-skill cells are flagged, no false positives. C3-1:
          `taste_runner.measure` reads `<shots>/report.json`. C3-7: the report lists original cells that never invoked
          their skill (only for suites whose original uses the Skill tool). C1-9: suite tasks with `acts: true`
          (eng-pocock tdd, diagnosing-bugs, to-tickets#2) count "asked instead of acting". 11 new tests.
          **Decided (owner 2026-11-10): option 1, a temporary HOME per session.** The archify leaks were all through
          Bash, which Read deny rules cannot stop. Claude Code is logged out in a temporary HOME (`claude auth status`
          checked), so: (1) the owner runs `claude setup-token` once and keeps the token in their shell
          (`export CLAUDE_CODE_OAUTH_TOKEN=…`, never in the repo or a log); (2) `harness.run_session` gives every
          session `HOME=<run_dir>/home/<label>` and passes the token through; without the token a paid run refuses to
          start (dry runs still work); (3) one test that the session env has the temp HOME and the token, none that
          the token is written anywhere. Do (2)+(3) before the Step 3 re-measurement, not before part 2. Rejected:
          changing archify's no-skill prompt (the arms would no longer get the same prompt).
          **New C3-9 (minor):** AgyLite's youtube skills read `~/.agylite/youtube/voice.md`, not `$AGYLITE_HOME`, so a
          run's arm would see the owner's real voice file (none exists today, so Phase 9 is unaffected); fix in part 6.
        **Resume with the report's fix order, step 1 = measurement: C3-2 (isolate arms from home-folder skill
        sources), C1-1, C3-1, C3-7, C1-9 count**; then hook ≤ 9,000 chars (C1-2), routing (C1-5/C3-5), Ponytail
        exemption test (C2-1/C3-3), overhead (C1-3/C1-4), robustness. Ask the owner before starting.
        Then: fix all findings, run the normal (free) tests, re-measure the AgyLite arm only
        (`--arms agylite --reuse-from <run>`). **Also (owner 2026-11-04): write the new suites for the untested
        upstreams, dry-run only (no paid sessions):** one combined `design` suite for Open Design + UI UX Pro Max
        (reuse design-taste's scorer and the Elaya tasks where they fit); an ECC suite only for the capabilities
        ECC owns (list them first); beyondseo only if the owner uses SEO seriously, otherwise free tests for its
        deterministic runtime. No paid suite for graphify (deterministic: a free output test), karpathy, unlazy,
        beacon, agency, appllama, brag — covered by the eng-* suites or free tests
  - [x] Step 4 — **DONE 2026-11-13**, candidate bundle 752ed8ac07dd (built in a scratch AGYLITE_HOME; the live
        ~/.agylite bundle is unchanged until the owner installs/updates). elaya, cfsecurity, tob pinned (23 upstreams,
        80 capabilities: + design/landing-conversion, engineering/secure-coding); Cloudflare leads engineering/security,
        Addy hardening leads secure-coding, ToB variant-analysis / sharp-edges via rule skill hints, ToB static-analysis +
        semgrep-rule-creator fill the empty testing/security; demotions = `route_excluded` (validate check); Taste + Elaya
        pair scoped to the landing-conversion rule (hook names both files when Taste is too big to inline);
        TRANSFORM_VERSION 9 (Elaya Part A rewrite). Gate: 507 tests OK, validate 23/0, doctor 65/0, routing 62/62,
        Tier 0 PASS. Details: doc 23 header, D-051.
        **Not done here, carried to Step 4b/5:** C1-2 (Addy severity labels), eng-ponytail +22% cost, S3-1 (ECC
        benchmark-methodology wrong owner of testing/performance), S3-2 (eng-ecc prompts never lead with ECC), S3-3
        (~/Developer/os clones off pins); paid `design-elaya` and security suites (Step 5).
        Original scope: bundle the three upstreams per doc 23 (security owners + REFERENCE demotions, ToB 4 plugins,
        Elaya Part A as `design/landing-conversion`, overlap test + validate check), normal tests green
  - [x] Step 4b — **DONE 2026-11-13**, candidate bundle 983bee4b2e54 (scratch AGYLITE_HOME; live ~/.agylite unchanged).
        26 upstreams, 82 capabilities (+ engineering/spec-review, design/react-design-system). Built: EGM review /
        resolve / review-loop (spec-review), drift-report (documentation entry, rule hint), 9 `agents/egm-*.md`, Caldo
        untangle (architecture entry, rule hint), 9 Astryx records in visual-quality/frontend/ux/typography, React guide
        gated on stack tags `react19` and not `ui-kit`, hero/landing also route design/design-system, the three misroutes
        fixed with regression scenarios, merged review (`review_merge`, hook line, entry skill step 6, gstack Review Army
        pointer rewritten), resolve gate, host `subagent_tool` flag (stop without one), spec review suggested after to-spec
        only. Side-by-side: Astryx reduced-motion and bidirectionality stay REFERENCE (no gap). Gate: 516 tests OK,
        validate 23/0, doctor 65/0, routing 68/68, Tier 0 PASS, verify PASSED.
        **Not built (carry to Step 5/6):** per-review subagent/token logging in observability events (the hook cannot
        see subagent spawns; needs a SubagentStop-style hook or `agylite used` input); the 4b.2 D re-check loop exists
        only inside Caldo's skill (no generic multi-batch lifecycle step); 4b.2 E drift check runs on request only (no
        automatic offer after a feature's last task). Note: the to-spec hook now carries the one-line spec-review offer
        (+150 chars on eng-pocock to-spec prompts).
        Original scope: bundle Astryx, Caldo and EGM per `docs/audit/24_ASTRYX_CALDO_EGM_AUDIT.md`
        §6, together with Step 4. **Audit done 2026-11-10** (pins `astryx@da3dbdc`, `caldo@f3cf477`, `egm@b7d9e27` in
        `docs/audit/evidence/candidates/`; nothing bundled). Design = one combined system: Taste (direction, polish),
        UI UX Pro Max (hero/landing patterns, palettes, fonts), Open Design (craft rules, motion), Astryx (new
        `design/react-design-system` via its npm CLI for React 19 projects without a design system + 9 design-principle
        records as references). Caldo `untangle-codebase` = whole-codebase refactor entry point of
        `engineering/architecture`. EGM = new `engineering/spec-review` (fresh-context review of specs before code) +
        `egm-drift-report` in `engineering/documentation`. Routing fixes for hero/landing, "design doc" ≠ visual design,
        "untangle … agents" ≠ ai-systems. **Plus the multi-agent upgrade** (owner 2026-11-10): 9 Goldfish reviewer
        agents, one synthesizer merge for every multi-reviewer review, a resolve gate for findings, a re-check loop with
        a decision log, a drift check after features, and no fake fresh review on hosts without subagents.
        **Full instructions: section "Step 4b — … (detailed)" below, before "Change history".**
  - [ ] Step 5 — **IN PROGRESS: suites written + dry-run 2026-11-13; waiting for the owner's approval of the estimate.
        ▶ RESUME HERE.** New: `security` (Cloudflare; notes-api with 4 planted holes + a safe decoy, webhook with 4 flaws;
        original = skills/security-audit whole as a project skill), `spec-review` (EGM; a spec and a plan with planted
        gaps + a decoy; original = the whole EGM plugin via --plugin-dir, prompt `/egm:egm-review …`, 40-min timeout),
        `design-elaya` (2 landing pages; Taste inspector + lint + a conversion grade; original = Elaya whole), shared
        `case_runner` (pinned `git archive` exports). Dry runs, 3 runs each: security 18, spec-review 18, design-elaya 18,
        design 27, eng-ecc 54, diagram-archify 45 = **180 sessions**. Estimate from the ledger's per-session costs (+ graders):
        eng-ecc ≈ $11, security ≈ $6, spec-review ≈ $32 (9 subagents per cell; widest range, $20–45), design-elaya ≈ $28,
        design ≈ $45, diagram-archify ≈ $21 (needs the OAuth token) → **≈ $143 (range $120–170)**. beyondseo: no paid
        suite (owner default). Astryx React tasks for `design`: not written (needs a React 19 fixture; next batch).
        Original scope: `design-elaya` (no skill / Elaya
        original / AgyLite), a new security suite (Cloudflare), `spec-review` (EGM, doc 24 §6; Astryx joins the
        combined `design` suite as React-app tasks; owner 2026-11-10: dry run + cost estimate first), diagram-archify (deferred from Step 3, 45 cells ≈ $21, needs the owner's token), and the Step 3 suites (Open Design + UI UX Pro Max
        `design`, ECC, beyondseo if approved). Not before the Step 3 fixes: they would measure the known bugs
  - [x] Step 5b (owner 2026-11-15, after Step 5) — **release what is built. DONE 2026-12-02:** S5-5 fixed, S5-3/S5-4
        recorded; VERSION 2.2.0 and CHANGELOG; clean-checkout install into a scratch HOME rebuilt bundle 983bee4b2e54,
        doctor 63/0, validate 24/24, session start shows v2.2.0; rollback = previous bundle or tag v2.1.6; owner approved;
        pushed with tag `v2.2.0`. Suites eng-ecc, diagram-archify and spec-review stay on hold (not in 2.2.0's numbers).
        The installed plugin is 2.1.6 on bundle
        6c8821eb00b7; the new upstreams and skills of Steps 3–4b and the skill quality upgrade exist only as candidate
        bundle 983bee4b2e54. Do: read the Step 5 results and fix or record what they show; bump `VERSION` (one version
        for the upstreams and the upgrade) and move "Unreleased" in `CHANGELOG.md` under it; install from a clean
        checkout into a scratch home and run `doctor`, `validate` and a session start; write the rollback line
        (`agylite bundle` previous); then publish. Ask the owner before publishing.
  - [x] Step 5c (owner 2026-11-15; DONE 2026-11-15 in G1) — **questions and chat are not work.** The prompt hook routes every prompt longer
        than three words. In the 2026-11-15 session "Okay, do all. Okay, like decision is all approved for you…" went
        to `testing/accessibility`, and "Is there any other steps missed…" became `SECURITY_CHANGE` with a whole
        security skill (20 KB). Do: a class for questions about the project, status checks, approvals and follow-ups
        that carries no skill and no cards (or one short line); keep real tasks phrased as questions ("can you fix
        the login bug?") routed. Scenario tests for both sides; measure the tokens saved on a real session log.
  - [ ] Owner idea 2026-11-02, after step 4: a category/subcategory folder view of every skill (security,
        security-audit, design, engineering architecture, agents, YouTube, …) so agents can search and load by
        category; new upstreams sorted into it automatically. Not started; to be designed with the owner
  - [x] Step 6, DONE 2026-12-23 except its paid suite, which moves to the Final run (owner 2026-11-02, after steps 1–5 and the category view) — **backend and AI-systems gap fill.** The
        2026-11-02 coverage check (`agylite skills search` + grep of cards and staged skills) found these covered:
        authn/authz, rate limiting, API integration, state management (frontend), caching/Redis, DB indexing,
        Docker, Kubernetes, CI/CD, Python, testing, monitoring, AI agents, building MCP servers. Partial (only side
        mentions inside framework skills): system design, scaling, queues, background jobs, WebSockets, RAG, vector
        DB. Missing: load balancing, microservices, RLM (recursive language models). Unclear: "file tooling" (ask
        the owner what it means first). Do it the same way as D-051, one topic group at a time, and report after each:
        **Widened 2026-11-15 (owner: yes) after a probe of 30 product requests** (router on main, `agylite skills
        search` on the bundle index). Add these groups and fix these routes in the same step:
        - Infrastructure and deploy (new capability, or under `engineering/release`): hosting/Vercel deploy, CI/CD,
          Docker, Kubernetes. "Deploy this app to production" and "Set up CI/CD with GitHub Actions" route to
          `engineering/release` only. Upstream skills exist; deploy-vercel-static and ci-cd-and-automation are not
          bundled.
        - Database design / data modelling (only ClickHouse and migrations today). "Design the database schema for
          orders and customers" routes `DESIGN_CHANGE` with `design/design-direction` and `seo/technical`.
        - Transactional email (ECC mailtrap skill, not bundled) and i18n (ECC i18n-sync, not bundled): "Send a
          welcome email when a user signs up" and "Translate the app into Spanish and Hindi" are unmatched.
        - Nothing suitable found: product analytics, privacy/GDPR and legal pages, cloud cost, offline/PWA, app store
          release, incident runbooks. "Reduce our cloud bill", "Make the app work offline" and "Get the app into the
          App Store" are unmatched. **2026-11-27: the rules for all six are now catalogue modules of Production
          profiles (PRIV, LEGAL, COST, OFFLINE, MOB-STORE, OPS; analytics rows in PRIV and LAUNCH) and route to
          `engineering/production-readiness` after PP4.** What stays here: look for maintained upstream skills that
          help *build* them (one owner per job), and fix the three unmatched prompts with scenarios.
        - Misroutes to fix with scenarios: "Build a CLI tool that renames photos by date" → `REFACTOR` (word
          "rename"); "Add a chatbot that answers from our help docs" and "Build a Discord bot that answers questions
          from our docs" → `DOCUMENTATION_CHANGE`, no `engineering/ai-systems`; "Add error monitoring and alerts" →
          `engineering/debugging`; "I have an idea for an app, help me figure out what to build" →
          `engineering/implementation` only (should be planning and grilling).
        - Paid runs (owner asked 2026-11-15 why there are three; not decided): option to fold this step's paid suite
          into the Final run, and to limit the Final run to suites whose skills or routing changed after their last
          paid run.
        1. Find upstream candidates for each gap (prefer an existing pinned upstream). Pin, hash, scan, license, and
           write the one-owner-per-job overlap plan → `docs/audit/26_BACKEND_AI_GAPS_AUDIT.md`. Write a house skill
           only where no upstream is good enough.
        2. Groups and their target capabilities:
           - `engineering/backend` (distributed systems): system design, microservices, load balancing, scaling,
             queues (Kafka/RabbitMQ/SQS), background jobs (framework-neutral), WebSockets/realtime
           - `engineering/ai-systems`: RAG, vector databases and embeddings, RLM
           - deepen the existing auth coverage with a framework-neutral auth skill (JWT/OAuth/OIDC/sessions)
             if the audit shows none
        3. Bundle, then add card entry points, routing rules (route a scenario test for each topic), the overlap test
           and a validate check. Normal tests stay green.
        4. Paid suite for the new skills only (no skill / original / AgyLite), with the owner's go-ahead first
  - [ ] Step 7 (owner 2026-11-15, after Step 6; design with the owner first) — **a product pipeline for new
        projects.** The owner's goal: say what to build and Agylite plans, asks, writes the documents and carries the
        build through backend, frontend, security, SEO and release. Today "Build me a SaaS app for invoicing
        freelancers" on a new project routes once (`engineering/planning`, `architecture`, `implementation`,
        `testing/strategy`, `security`, design direction with a UI): the requirement questions and the plan happen,
        but SEO, documentation and release are not in the route, the lifecycle is per change (UNDERSTAND … RECONCILE),
        and no step moves the project to the next stage, so the user must know to ask for each. To design: the stages
        of a product (for example requirements → documents from `templates/project-docs/` → design direction →
        backend → frontend → security review → SEO → deploy → launch material), which are skipped for which product
        (a CLI has no SEO or design), how the plan's phases are created from them, how the hook names the next stage
        after RECONCILE, and where the owner approves. Not checked on 2026-11-15: what a real session does with
        today's new-product route (only the route was read).
        **Input from Production profiles (2026-11-27):** the stored product type, facets and markets decide which
        stages run and which are skipped (a static site has no accounts or payments stage, a CLI no SEO or design, a
        mobile app adds a Store release stage, e-commerce adds a Payments gate); the production phases and gates that
        PP3 writes into the plan are the pipeline's security, legal and launch stages, so Step 7 does not define them
        again (PP5).
        Proposals J and K of the 2026-11-15 research belong here (see "Gap programme" below): J is this pipeline with
        an unattended mode and stop conditions, K is implementer subagents per task with a review and fix loop.
        Also open from the same check: no paid suite runs Cursor, Codex or Antigravity, where the 14 entry skills
        load; decide whether to measure one of them.
- [x] Phase 9 code (2026-10-23, df4ed7c + e14ba43 + this commit): option 2 (D-050: overlapping skills load both
      primaries; rules name their skill; to-spec/to-tickets/code-review/tdd/release routing fixes from the traces);
      gstack review rewrite fixed for D-049 (NEEDS_RULES → SECURITY_FAST_TRACK, candidate c12a18c20c27, Tier 0 PASS);
      TRANSFORM_VERSION 7 + guard test; browser fixture flows committed; research transcript task on a little-known
      video; addy re-reviewed (ADOPT_AFTER_TIER1, candidate fdf51ff600ac). Bundle 70c7149c3e1b, gate green
- [x] gstack 5cb5e1c → b04cc35 approved by the owner (2026-10-23), promoted, evidence regenerated; bundle 6c8821eb00b7
      (= the approved candidate, byte for byte); gate green
- [ ] Owner approval waiting: addy@aeac41d after its Tier 1 run
- [x] **Phase 9 full paid run (done 2026-11-05; owner go-ahead 2026-10-23; every suite, all three arms, n = 3, ≈ 378 sessions,
      ≈ $130; in chunks, the owner says when).** AgyLite arm on the addy candidate 3509e18d39d9 (= bundle 6c8821eb00b7
      + addy aeac41d; option 2 + gstack b04cc35 + new addy). **Stopped 2026-10-23 16:4xZ on the owner's request (usage
      running out) after 76 sessions, $11.50.** Resume in a new session with "continue the paid test":
      - [x] chunk 1a eng-ponytail 63/63 ($9.40): correct/safe = original, lines 0.955 retained, **cost worse than no
            skill** ($0.163 vs original $0.129, no skill $0.156) — investigate the hook's per-prompt tokens
      - [x] chunk 1b eng-addy 54/54 done (2026-10-24, $8.38): no skill 0.931 · original 1 · AgyLite 0.986, retained
            0.8, inconclusive (gain within noise). 12 of its 18 AgyLite cells ran the old installed engine (C1-1).
            They stay as they are (owner 2026-10-24: **no re-runs now**). Backups `records.before-c1-1.json`
      - [x] chunk 1c eng-pocock **90/90 done 2026-11-02 ($15.08): no skill 0.532 · original 0.753 · AgyLite 0.768,
            retained 1.07, inconclusive.** The last run did the 5 cells that had never run, plus the 2 ungraded
            original tdd cells (C1-9). The owner chose to re-run those 2; the old records are in
            `records.before-finish-2026-11-02.json`. 5 AgyLite cells ran the old engine (C1-1: grilling#1/#2,
            to-spec#1/#2, to-tickets#1, all run 0)
      - [x] **Chunk 1 done (2026-11-02): 207 sessions, $32.86** (ponytail $9.40, addy $8.38, pocock $15.08). Ledger
            rows for all three (the eng-addy row was lost with the /tmp checkout and was rebuilt from its
            report.json). Chunk 1 review below (C1-1…C1-12)
      - [ ] **Owner rules 2026-10-24 for the rest of the paid run:**
            1. Run chunks 1, 2 and 3 to the end. No re-runs and no engine or code changes in between.
            2. **After each chunk ends: a gap and cost review** (read-only; no fixes). For every suite in the chunk,
               compare the three arms and record each finding below as: gap/error → why → proposed fix. Check:
               (a) score gaps: which grader checks AgyLite missed vs the original, and why (trace: did the agent see
               the skill?); (b) cost: per-task cost, turns, tool calls, first-call prompt size vs no skill and
               the original; (c) hook: payload size vs Claude Code's ≈ 10,000-char hook limit, and whether the agent
               opened the saved hook file; (d) L0 size and the plugin skills/agents listed; (e) extra `agylite`
               calls; (f) the route (capabilities, skills, change type) per prompt; (g) the engine actually run
               (L0 has "PONYTAIL MODE" = the engine under test; a ≈ 1.5k-char L0 = old installed engine). Tools:
               traces in `<run>/traces/*.trace.jsonl.gz`, hook events in `<run>/agylite-home/projects/*/events`.
            3. Ask the owner before each next chunk.
            4. **After chunk 3 ends: generate the final report and save it** as `docs/plan/PARITY_REPORT.md`. It
               covers per suite the scores, retained, verdict and cost of all three arms, every finding (C1…C3), the
               fix list in order, and which cells ran the old engine. Also update the ledger. Then, with the
               owner's go-ahead, fix the findings for all three chunks systematically and re-measure only the AgyLite
               arm (`--arms agylite --reuse-from <run>`)
      - Chunk 2 note: the browser-qa original arm uses the gstack install (`~/.claude/skills/gstack`); rebuilt at
        b04cc35 on 2026-11-02 with the owner's approval (`bun install --frozen-lockfile` + `bun run build`, no `./setup`)
      - Paid-run findings, chunk 1 (early research 2026-10-24 on eng-ponytail and eng-addy; finish the chunk 1
        review with eng-pocock once it ends; nothing fixed yet). Owner's question: why AgyLite is not at 100% and why
        it costs more than no skill and the original:
        - **C1-1 (measurement, blocks valid AgyLite numbers):** the plugin launcher (`bin/agylite`) prefers any real
          `agylite` on PATH over the snapshot under test. When the run's shell has `~/.agylite/core/bin` on PATH (the
          2026-10-24 resume did), every AgyLite session runs the installed v2.1.6 engine from 2026-10-21: short L0
          (≈ 1.5k chars, no Ponytail ruleset), no inline skill. Valid: eng-ponytail 63/63 and eng-addy's 4 cells from
          2026-10-23 (all hook events carry `skills`). Workaround without code: run with that directory off PATH.
          Fix later: `agylite_arm` pins the launcher to the snapshot, and `check_isolation` fails a session whose L0
          is not the bundle under test. Check whether earlier paid runs (MP3–MP6) were hit too.
        - **C1-2 (the biggest cost and quality gap):** the prompt hook's text is over Claude Code's limit for hook output
          (≈ 10,000 chars), so Claude Code saves it to a file and the agent sees only a preview. New-engine payloads:
          2,861–7,237 est tokens (11–29k chars) on 20 of 22 routed prompts. The agent opened the file in 1 of 4 valid
          eng-addy sessions (+1 turn, +12k tokens, $0.25 for that task) and in the other 3 never saw the skill. The
          code-review severity-label miss is this. Fix: keep the hook under ≈ 9,000 chars. Inline only the lead skill,
          send the overlap partner as its key rules plus a load command, and leave out the cards when a skill is inlined.
        - **C1-3 (fixed overhead):** before any skill text, the AgyLite arm's first call is ≈ 4,000 tokens bigger than no
          skill (33.1k vs 29.1k). That comes from the L0 bootstrap (4.9k chars: nine domain lists, project/session
          lines, the Ponytail lite ruleset), 14 plugin skill descriptions and 3 agent descriptions in the system prompt,
          and the route line with up to 3 cards. The original Addy arm adds ≈ 6,000 tokens, but all of it is the
          skill. Fix: L0 down to the ruleset plus one line, list fewer plugin skills (or make them not
          model-invocable), and no plugin agents in benchmark sessions unless routed.
        - **C1-4 (extra turns):** ≈ 1.1 `agylite` Bash calls per eng-addy task ("Done means: agylite verify passes"
          prompts a verify/route call), and the hook-file Read. Each extra turn re-reads the whole ≈ 35k context.
          Fix: ask for verify only where the project has a verify config, and never ask for a route call when the
          hook has already routed.
        - **C1-5 (routing):** a Ponytail task routed to media/presentation (opendesign/slides). The code-review prompt
          routed NEW_FEATURE with backend + implementation cards. BUG_FIX adds ecc/ai-regression-testing as a third
          skill, and TDD prompts load 3 skills. Fix: rules for these phrasings, and at most lead + partner skills.
        - Why Ponytail's original is cheaper than no skill: its SessionStart ruleset (≈ 3.5k chars, no per-prompt hook)
          makes the agent write less. AgyLite carries the same lite ruleset but pays C1-2…C1-4 on top.
        - Scores: eng-ponytail AgyLite correct/safe = 1 (the 0.905/0.857 figures are no skill). eng-addy: one miss
          (code-review run 3, severity labels not from Addy's taxonomy) = C1-2. "Retained 0.8" comes from a tiny
          upstream gain (0.069), so one miss moves it a lot.
        - **C1-6 (resume fragility, found 2026-11-02):** the run's engine home, checkout and candidate bundle lived in
          a session scratchpad under /tmp, which a reboot cleared; the run dir copy in `~/.agylite` kept the records
          and the frozen plugin snapshot but its `agylite-home/{bundles/current,runtimes,staging}` were links into
          /tmp. Recovered by rebuilding the candidate (`update --review --repo addy --to aeac41d…` on 6c8821eb00b7 →
          `3509e18d39d9` again, same content-addressed id, Tier 0 PASS), copying it into the run's own
          `agylite-home/bundles/`, and relinking runtimes/staging to `~/.agylite`. Backup:
          `records.before-resume-2026-11-02.json`. Fix: `agylite_home_for` copies (not links) a candidate bundle into
          the run dir, and run dirs never point into a scratchpad.
        - **C1-7 (staging drift):** the repo checkout's `.staging/upstream` is off its pins on 8 repos (ecc, agency,
          gstack, ponytail, graphify, opendesign, uiuxpromax, beacon); a candidate build from it fails the audited-hash
          check. `~/.agylite/staging` matches all 20 pins and was used. Fix: `agylite doctor` reports staging that is
          off its pins, and `bundle fetch` resets it.
        - **C1-8 (counter bug, no effect on scores):** `harness.agylite_usage` counts an event named
          `CAPABILITIES_SELECTED` that the engine never writes; the capabilities are inside `PROMPT_ROUTED`. Every
          AgyLite cell shows `capabilities_selected: 0` although routing works (e.g. grilling → pocock/grilling +
          addy/interview-me, 4,826 est tokens). Fix: count `len(PROMPT_ROUTED.capabilities)`.
        - **C1-9 (grading gap):** Pocock's original `tdd` stops to ask the user two questions before writing a test
          (tdd#2 upstream run 1): no code, `grading: null`, so the cell is dropped from the mean (not scored 0) and
          `_valid` would re-run it on a later resume. The arm's n shrinks silently. Fix: record such cells as
          "asked instead of acting" with their own count in the report, and decide with the owner whether the grader
          scores them. **Update 2026-11-02:** the 2 cells were re-run (owner) and the grader now scores the
          question-only answers 0. Original tdd = 0.13 (tdd#1 0.27, tdd#2 0/3): headless, it asks for seam
          confirmation every time. That one task is why AgyLite's suite mean (0.768) beats the original (0.753).
          Without tdd: no skill 0.465 · original 0.908 · **AgyLite 0.744 (retained ≈ 0.63)**.
        - **Chunk 1 review, eng-pocock (2026-11-02, read-only; checks (a)–(g) on all 30 AgyLite cells):**
          - (a)+(c) **C1-10 (the main eng-pocock gap = C1-2 in action):** every new-engine hook payload was
            4,552–5,802 est tokens (≈ 18–23k chars), so it was always saved to a file. The agent opened that file in
            10 of 25 new-engine cells: always on planning prompts (grilling, to-spec, to-tickets#1), never on
            action prompts (diagnosing-bugs, tdd, to-tickets#2). When it opened the file, AgyLite matched the
            original: to-spec 1.0 vs 0.97, grilling 0.81 vs 0.875, to-tickets#1 0.875 vs 1. When it did not, it
            behaved like no skill: **diagnosing-bugs 0.46 vs original 0.79 vs no skill 0.33.** It missed "build a
            red feedback loop before theorising" and "state ranked hypotheses". In tdd#1, 3 of 3 cells missed "name
            the seam first". Fix = C1-2 (keep the hook under ≈ 9,000 chars, lead skill inline).
          - (f) **C1-11 (routing adds a 3rd skill, = C1-5):** diagnosing-bugs routes BUG_FIX/FEATURE_CHANGE to
            pocock/diagnosing-bugs + addy/debugging + **ecc/ai-regression-testing**, and tdd#1 routes NEW_FEATURE
            + **addy/incremental-implementation**. These are the largest payloads (5.6–5.8k) and exactly the ones
            the agent never opened. The diagnosing-bugs#2 slowdown prompt routes FEATURE_CHANGE, not BUG_FIX. Fix:
            at most lead + partner skills; a rule for "is slow"/"slowdown" phrasings.
          - (b) cost: AgyLite $0.201 per cell vs original $0.181 vs no skill $0.121. First call ≈ 33.0–33.7k tokens
            vs no skill ≈ 29.5k and original 30.1–33.0k (C1-3). Opening the hook file costs +1–2 turns (grilling
            3.0–3.7 turns vs original 1.0–1.7). AgyLite is cheaper than the original only on diagnosing-bugs,
            because it skipped the original's loop (that is the quality gap, not a saving).
          - (e) `agylite` Bash calls: 0.83 per cell (C1-4). to-tickets#2 makes 2 per cell.
          - (d)+(g) L0 4,747–4,876 chars with PONYTAIL MODE on 25 cells (engine under test). ≈ 1.5k chars on the 5
            old-engine cells. Those 5 explain the to-spec dip (old-engine to-spec 0.4/0.2 vs new 1.0/1.0).
          - **C1-12 (bookkeeping):** a ledger row records the checkout's HEAD when it is appended, not the commit
            the run started on. The eng-addy row was written into the /tmp checkout and lost (rebuilt
            2026-11-02). Fix: the run writes its start commit into report.json, and the ledger reads it from there.
        - **Chunk 1 fix order (for after chunk 3; nothing fixed now):** 1. C1-1 (pin the launcher, isolation check)
          → 2. C1-2/C1-10 (hook ≤ 9,000 chars, lead skill inline) → 3. C1-5/C1-11 (max two skills, routing rules)
          → 4. C1-3 (smaller L0 and fewer plugin descriptions) → 5. C1-4 (no needless verify/route calls) → 6. C1-9
          (asked-instead-of-acting count) → 7. C1-6, C1-7, C1-8, C1-12 (run and bookkeeping robustness)
      - Paid-run findings, chunk 2 (2026-11-04, read-only review; nothing fixed). 99 cells, $15.97; every AgyLite
        trace has "PONYTAIL MODE" in L0 (check (g): the candidate engine ran, C1-1 guard held). Scores no skill /
        original / AgyLite:
        - research `20261103T140925Z`: success 0.917 / 1 / 1 (retained 1, inconclusive); $1.61 / $1.49 / $1.82;
          agent time 319 / 318 / 231 s. Only miss: `github__baseline__1`
        - youtube `20261104T133241Z`: hook_verdict 34.1 / 71.4 / 51.6 (**retained 0.467, regressed**);
          on_screen_beats 0.333 / 1 / 1; $1.60 / $3.69 / $3.03
        - browser-qa `20261104T141003Z`: 5 / 5 / 5 reported and fixed (same; plain Claude already finds all 5);
          $0.63 / $1.40 / $0.69
        - design-extract `20261104T141924Z` (no model, $0): color_hit 0 / 0.667 / 0.667, font_hit 0 / 1 / 1,
          design_md_sections 0 / 8 / 8 (same)
        - **C2-1 (youtube, the only real regression):** not noise; the original scores 68–74 on all 9 cells, AgyLite
          40–65. The yt-script text matches the original line for line (only `hookscore.py` → `agylite youtube
          hookscore`), but AgyLite runs hookscore 4–18 times per cell against the original's 21–30, so it settles on
          a weaker HOOK line. Likely cause (hypothesis, to test): Ponytail lite in L0 ("least work", "smallest
          version") cuts the creative search loop short. Fix to try: exempt creative/youtube routes from Ponytail, or
          the yt-script card states "iterate hookscore until the top two score ≥ 70"; re-measure the AgyLite arm only
        - **C2-2 (cost, = C1-2/C1-10):** research AgyLite costs $0.33 more than the original for the same score
          (the per-prompt hook payload); youtube is cheaper than the original only because it iterates less (C2-1)
        - **C2-3 (gate gap):** browser-qa's browser check needs `~/.agylite/runtimes/browser-1.64.0`; it was not
          installed, so the first 9 cells failed at $0 before any session. Installed 2026-11-04 (`agylite runtime
          install browser`, pinned playwright, `--ignore-scripts`) and resumed. Fix: the Tier 1 dry-run checks each
          suite's runtimes, and the ledger drops (or marks superseded) the stale "missing" browser-qa row 27
        - **C2-4 (run script):** `benchmark --quality` exits non-zero on any non-pass verdict, so a `|| exit` chain
          stops after an "inconclusive" suite; and zsh's `which` prints "not found" (non-empty), so the C1-1 guard
          must use `command -v agylite`. Fix the documented resume commands (IMPLEMENTATION_LOG) to both
        - **C2-5 (environment):** the Mac slept on battery mid-run; the 600 s session timeout (monotonic clock)
          does not count sleep, so a session hung ~40 min wall. Run chunk 3 under `caffeinate -ims`, plugged in
        - browser-qa and design-extract show no upstream gain to retain; no finding
      - Paid-run findings, chunk 3 (2026-11-05, read-only review; nothing fixed). 72 cells, $70.46; every AgyLite
        trace has "PONYTAIL MODE" in L0 (check (g): the engine under test ran in all 24 AgyLite cells). Scores no
        skill / original / AgyLite:
        - diagram-archify `20261104T143729Z`: validation 0.533 / 1 / 1 (retained 1), semantic 0.067 / 0.333 / 0.2
          (0.5), first_pass_usable 0 / 0.133 / 0; inconclusive; $5.88 / $6.97 / $7.73
        - design-taste `20261104T182103Z`: inspector_fail 6.78 / 0 / 0 (same), lint_fail 11.8 / 0.111 / 0 (same),
          judge 6.5 / 6.96 / 6.97 (retained 1.04, inconclusive: the original's gain is within noise); $6.87 / $20.94 /
          $22.07. Per task judge: 1 → 6.48 / 6.88 / 6.5, 2 → 6.5 / 7.13 / 7.3, 7 → 6.52 / 6.85 / 7.12
        - **C3-1 (measurement, design-taste):** the original arm's `inspector_fail` is `None` on 1#2 and 2#2 (n drops
          to 7). `taste_runner.measure` parses inspect.mjs's stdout; those two reports are the largest (50–55 KB), so
          the stdout JSON was most likely cut off. The saved `pages/<cell>/inspect/report.json` has 0 FAIL in both.
          The verdict does not change. Fix: read `<out>/report.json` instead of stdout
        - **C3-2 (validity, diagram-archify, the biggest finding):** the no-skill arm is not isolated. The prompt
          says "Use the Archify skill in this repository". The empty no-skill workspace has none, so the agent
          searched the home folder in 15/15 cells and found Archify in 11 (the `~/Developer/os/archify` clone, the
          agylite marketplace plugin, `~/.agylite/bundles`): it read its SKILL.md and ran its CLI. All 8 no-skill
          validation passes are leaked cells; the 4 clean cells score 0. The original's and AgyLite's real gain is
          larger than the report shows. No other paid run's no-skill traces touched skill sources (checked all 10).
          Fix: the harness hides `~/Developer/os`, `~/.claude/plugins`, `~/.agylite` and `~/.claude/skills` from
          every arm except where that arm needs them (temporary HOME or deny rules), and `check_isolation` fails a
          no-skill cell that reads a skill source; then re-run diagram-archify (all arms)
        - **C3-3 (AgyLite gap, archify semantic):** cache-miss.sequence AgyLite 0/3 vs original 2/3. All 3 AgyLite
          candidates draw "the API validates the JWT" as a step inside the API with no `auth` participant. The case
          requires api → auth "verify JWT". Both arms read the same bundled example, and it has `auth`. Hypothesis
          (to test with C2-1): Ponytail lite ("smallest version") makes the agent leave out a participant that the
          prompt does not name; the SECURITY_CHANGE route (C3-5) does not help. Fix: test exempting diagram and
          creative routes from Ponytail, then re-measure the AgyLite arm only
        - **C3-4 (archify first pass, noise):** web-runtime first_pass_usable AgyLite 0/3 vs original 2/3. Every
          AgyLite cell is semantic and validation 1 and fails only the model visual reviewer's `label-overlap`. Both
          arms used Archify's CLI the same way (validate 0–2, no visual-check). Treat it as reviewer noise at n=3;
          no fix
        - **C3-5 (routing, = C1-5/C1-11):** archify prompts route as MEDIA_CHANGE or SECURITY_CHANGE (when they say
          JWT/auth) with 3–5 engineering cards (security, implementation, backend, review); the skill is right
          (archify only). design-taste: task 7 routes Taste alone and has the best AgyLite judge (retained 1.82). Task
          1 routes DESIGN_CHANGE + `addy/incremental-implementation` + 4 engineering cards and scores as no skill
          (6.5, retained 0.04). Task 2 adds `pocock/improve-codebase-architecture`. Judge spread is wide (5.8–7.4),
          so this is not proven, but it matches C1-11. Fix: diagram and page prompts route one skill, a
          diagram/design change type and no engineering cards
        - **C3-6 (cost and hook, = C1-2/C1-3):** hook payloads are 10.7–11.0k est tokens (design-taste) and
          5.5–5.6k (archify): always over the limit and saved to a file. Unlike eng-pocock, the agent opened the
          file in every AgyLite cell (1–2 grep/sed reads), so it saw the skill. First call 33.7–33.9k tokens vs
          29.8–30.2k for no skill and the original (+3.6–3.9k, C1-3). Cost per cell: design-taste $2.45 vs original
          $2.33 (+5%), archify $0.52 vs $0.46 (+11%); turns are the same (39.8 vs 39.2). The 10–20 `agylite design
          taste` calls per cell are Taste's lint/inspect loop (the original runs the same checks through node), not
          overhead; one stray `agylite verify` and one `agylite context` call in 9 cells (C1-4)
        - **C3-7 (arm validity, design-taste original):** 7#2 of the original arm never invoked `taste-skill` (14
          turns, $0.83, lint 1, judge 6.5, like no skill), so 1 of 9 original cells is really a no-skill cell. Claude
          Code's built-in `dataviz` skill was invoked by 2 no-skill task 7 cells. The built-ins are present in every
          arm, so this is noted only. Fix: the report counts original cells with empty `skill_loads` as "skill not
          used" and the owner decides whether they are re-run
        - **C3-8 (operations):** the resumed run died when the Claude Code session that launched it closed (13/27).
          Fix: start paid runs detached (`nohup` / a separate terminal) and say so in the resume block. The live log
          prints `judge_overall None` because the judge runs after every cell has finished (cosmetic)
        - **Chunk 3 fix order (after the owner's go-ahead):** C3-2 first (it decides whether archify can be
          trusted), then C3-1 and C3-7 (measurement), then C3-5 together with C1-5/C1-11, C3-3 together with C2-1, C3-8
      - [x] chunk 2 research 36, youtube 27, browser-qa 9 (gstack install updated to b04cc35), design-extract 27
            (99 sessions, done 2026-11-04, $15.97). Owner 2026-11-04: youtube back in (reverses the 2026-11-03 skip)
      - [x] chunk 3 diagram-archify 45, design-taste 27 (72 sessions, done 2026-11-05, $70.46; review C3-1…C3-8)
      - [ ] after: approve addy if eng-addy/eng-pocock hold; ledger + PARITY_REPORT.md + results website
- [ ] Final: every test incl. every paid suite (≈ $80–120 at n = 3; tell the owner the total first), then the results
      website (per task: plain Claude vs the original skill vs AgyLite — code, grader checks, answer, score, cost) and
      `PARITY_REPORT.md`


**Parity upgrade (2026-10-21 →, plan in `/Users/vikhyathmgowda007/Developer/os/IMPLEMENTATION_PLAN.md`, Phases 0–9):**
Phases 0–4 done and on `main` (MP1 critical fixes, MP2 quality benchmarks, Plan B whole skills, MP3 engineering).
Phase 5 (MP4 design) is done: both fixes landed and the AgyLite-only re-measure moved design-taste from regressed to
inspector same / judge 0.92 and eng-pocock from 0.37 to 0.71; eng-addy stays at no-skill because its tasks route to the
Pocock/Ponytail primaries (owner decision carried into Phase 9). Phase 6 (MP5: research, YouTube, Archify diagrams) code
is done and signed off (paid: research same, diagram-archify equal to the original, youtube hook score 0.49 at n = 1).
Phase 8 (MP6) is done: upstream updates are review → benchmark → owner approval (`agylite update --review`, `--approve`,
`--pending`); a real review found 8 approvable candidates and 1 NEEDS_RULES, none approved. Phase 7
(browser verification, D-049) is done: tests and browser for UI work, gstack /qa installed (telemetry off, no global
hooks). **Next: the 7 approved security fast-track updates, Phase 9 (parity loop, option 2 first), then every test +
the results website.** The step-by-step resume point, gate commands and every
report are in `docs/plan/IMPLEMENTATION_LOG.md` → "RESUME FROM"; benchmark results in `docs/plan/PARITY_LEDGER.md`.
Paid Tier 1 sessions (`claude -p`) run only with the owner's approval.

**Paid tests at the end of every master prompt (owner, 2026-10-22):** when a master prompt's code is done and green,
run its paid Tier 1 suites (approved), record results and errors in the ledger and IMPLEMENTATION_LOG.md, then fix the
errors right away or carry them into the next phases here. Never in the middle of a master prompt.

**After MP6 (owner, 2026-10-22 — do not drop):** run every test, including all paid Tier 1 suites (approved), then
build a results website: for each task, what plain Claude (no skill), the original skill and AgyLite each produced
(the code, the grader's checks, the answer), side by side with scores and cost. Not before MP6 is done.

**Open fix carried into the next phases (owner, 2026-10-22 — do not drop):** the MP3 paid test showed the agent never
runs `agylite skill load` (0 loads in 37 AgyLite sessions), so Addy (0.903 = no skill) and Pocock (0.572 vs 0.745)
are not the same as the originals; Ponytail is near (87% retained) only because its rules sit in L0. Fix: deliver the
primary skill's text in the prompt hook (within a budget) instead of only naming the load command; then re-run the
AgyLite arm only (`--arms agylite --reuse-from <run>`). Do it before or inside Phase 9; every later phase (MP4 design,
MP5 skills) depends on the same skill loading. Details: IMPLEMENTATION_LOG.md → "MP3 Tier 1 measurement".

Earlier state (v2.x release, 2026-10-11): `main` released v2.0.0 → v2.1.x; central install in `~/.agylite`; Claude Code
plugin `agylite@agylite-marketplace` installed and runtime-verified. Tests: `python -m unittest discover -s tests`.

## Step 4b — Astryx, Caldo, EGM and the multi-agent review upgrade (detailed) · DONE 2026-11-13 (D-052; see the checklist entry for what was not built)

**Read this whole section before starting Step 4b.** It is written so a future session can carry it out without this
conversation. Audit and evidence: `docs/audit/24_ASTRYX_CALDO_EGM_AUDIT.md` (per-file verdicts),
`docs/audit/evidence/candidates/` (pins, hashes, scans). Staged clones: `.staging/upstream/{astryx,caldo,egm}`
(gitignored; re-clone at the pinned commit if missing: `git clone --filter=blob:none <repo> <key> && git -C <key>
checkout <pin>`; Astryx is 648 MB, so use `--depth 1` and fetch the pin).

### 4b.0 Where this sits in the order (owner 2026-11-10)

1. Step 3: the parity fixes found by the Phase 9 paid run (paused; ask the owner before starting), then the free
   tests, then re-measure the AgyLite arm only.
2. Step 4: bundle Elaya, Cloudflare and Trail of Bits (doc 23).
3. **Step 4b (this section), in the same bundle rebuild as Step 4:** Astryx, Caldo, EGM and the agent upgrade.
   Do Step 4 first inside the rebuild: Cloudflare becomes the security-review owner, and 4b.5 has it join the review
   merge as one of the reviewers.
4. Step 5: one batch of paid suites with **one cost estimate for the owner first** (dry run only until approved).
5. The category folder view, then Step 6 (backend and AI-systems gaps, audit doc **25**).

Do not start 4b before Step 3 is done: the paid-run bundle stays frozen until its fixes are measured.

### 4b.1 Why these three repos (what each one is best at)

| Rank | Repo | Best part | What Agylite gains |
|---|---|---|---|
| 1 | **EGM** (google/elephant-goldfish-model, Apache-2.0) | fresh-context reviewers + an Elephant that resolves their findings | the first independent review of a spec or plan **before** code; a real multi-agent pattern (Agylite has only 3 agents today) |
| 2 | **Caldo** (caldoai/skills, MIT) | `untangle-codebase`: whole-codebase refactor loop with a decision log | a whole-codebase restructuring job no bundled skill does |
| 3 | **Astryx** (meta/astryx, MIT) | a full React 19 design system + framework-neutral layout rules | a React baseline for projects with no design system; 9 layout-rule records nothing else covers |

Terms used below:
- **Elephant**: the main session. It holds the conversation and the project context, writes the document, and
  decides what to do with findings.
- **Goldfish**: a subagent started with **no** conversation history. It reads only the target document and the files
  it cites, so it catches what the conversation took for granted.
- **Synthesizer**: an agent that takes several reviewers' reports, removes duplicates, ranks the findings and maps
  each one to an action.
- **Resolve**: the Elephant's pass over the merged findings. It keeps what was right (with the reason), fixes what
  was wrong, and asks the owner only at real decisions.

### 4b.2 Agents and subagents (the core of 4b)

Today `agents/` holds `engineering-architect.md`, `production-reviewer.md` and `security-reviewer.md`. Each agent file
must have frontmatter `name: <file stem>` and `description:` (`tests/engineering/test_engineering.py::
test_agents_have_frontmatter`). **EGM's files are named by role (`zoom_out.md`) but declare `name: egm-zoom-out`, so
rename every file to its `name:` when bundling** (`agents/egm-zoom-out.md`, …).

**A. Nine Goldfish reviewers** (bundled from `egm/agents/`, ADAPT paths only; LICENSE + Apache NOTICE copied):

| Agent file | Looks for | Used in |
|---|---|---|
| `egm-zoom-out` | too complex, YAGNI, existing code that could be reused | spec review stages 1 and 4 |
| `egm-inventive-catalyst` | contradictions solved by a compromise instead of a better design (TRIZ) | stage 1, in parallel with zoom-out |
| `egm-comprehension` | undefined terms, acronyms, gaps a newcomer would trip on | stage 2 (spawned directly, not through the synthesizer) |
| `egm-design` (file `design_critic.md`) | scale, cost, failure modes, unmitigated risk | stage 3 |
| `egm-structural` | heading hierarchy, template compliance | stage 3; review-loop |
| `egm-style` | clarity, brevity, filler words | stages 3 and 5; review-loop |
| `egm-implementation-readiness` | decisions left to the implementer, steps that are not actionable | stage 5 |
| `egm-codebase-details` | doc claims that do not match the code; reuse missed | stage 5 |
| `egm-synthesizer` | merges parallel reviewers, dedupes, ranks 🔴 blocker / 🟡 major / 🟢 nit, traceability matrix | every multi-reviewer stage |

Each reviewer checks against a standard in `egm/resources/document_standards/` (bundle the folder with them).
`egm-bootstrap-orchestrator` → REFERENCE (README bootstrap is a duplicate job).

**B. One merged review (synthesizer for every Agylite review).** Today a review request can load several reviewers
that each write their own report: Ponytail review + gstack review (with its "review army" of stack specialists,
`gstack/review/sections/review-army.md`), plus the three Agylite agents when they are called. Change:
- When a review runs more than one reviewer (spec review, or a code review that adds security/architecture/
  production), they run **in parallel as fresh subagents** and `egm-synthesizer` merges their reports into one ranked
  list with a traceability table. Reviewers for a code review: Ponytail review (lead, unchanged),
  `engineering-architect`, `security-reviewer` (which now uses Cloudflare `security-audit`, doc 23),
  `production-reviewer`. Only the ones the route selects run.
- gstack's review-army dispatch becomes REFERENCE for Agylite routes (one owner per job: the merge is the job). gstack
  `review` stays loaded for its checklist content, not for dispatching agents.
- Single-reviewer reviews stay as they are: no synthesizer and no extra cost.

**C. Resolve gate for every finding list** (`egm-resolve`, whole skill). After any merged review, spec or code, the
Elephant goes through each finding. It either keeps the current choice with a one-line reason (the finding was
wrong) or applies the fix. It asks the owner only where the finding is a real trade-off. It never applies every
suggestion blindly. Record the outcome per finding in the review report (kept / fixed / asked).

**D. Re-check loop with a decision log (from Caldo).** For whole-codebase refactors (Caldo) and any multi-batch change:
after each batch, `agylite verify`, then fresh subagents scan again for the four problem kinds (special cases,
hidden links, needless links, surplus). Stop when they find nothing worth fixing. Each round is appended to a
decision log in the project's plan (problem → fix → files), so a context reset or compaction loses nothing. This
replaces Caldo's "do not stop until done" with Agylite's lifecycle: plan step → batch → verify → re-check → log.

**E. Drift check after features land** (`egm-drift-report`, entry point of `engineering/documentation`). After a
feature's last task, or on request ("check docs vs code", "did we drift from the plan"), one agent compares the
plan/spec/README with the code and reports **only the differences**: missing features, missing fields, hard-coded
values where logic was planned, a different pattern or library than designed. "No drift detected" when clean.
gstack `document-release` keeps its job (updating docs after a release); drift reporting is new.

**F. No fake fresh review.** If the host has no subagent tool (check per host adapter: Claude Code `Agent`, Codex
`spawn_agent`, Antigravity `invoke_subagent`), spec review and merged review **stop and say so**. A review in the
same context is not a Goldfish review (EGM's own rule). Add a host-capability flag so the route can say this before
it starts, not halfway through.

**Cost rule for A–E:** a full spec review spawns about 9 subagents. Agylite **suggests** it on `FEATURE` /
`ARCHITECTURE_CHANGE` routes after `to-spec`, and runs it only on request or with the owner's yes. Never on bug fixes
(EGM: no design docs for bug fixes). Record the subagent count and tokens per review with the existing observability
events (`observability/token-metrics`) so the Step 5 estimate is grounded.

### 4b.3 New and changed capabilities

| Capability | New/changed | Loads (whole) | Intent tags / routing |
|---|---|---|---|
| `engineering/spec-review` | **new** | `egm-review` (lead) + `egm-resolve`; agents A; standards | review a design doc / spec / plan / RFC before implementing, fresh-eyes review, goldfish review |
| `engineering/review` | changed | unchanged skills + synthesizer merge (B) + resolve (C) | unchanged |
| `engineering/documentation` | changed | + entry point `egm-drift-report` | drift, docs vs code, did we follow the plan |
| `engineering/architecture` | changed | + entry point Caldo `untangle-codebase` via a routing rule with `skill:` (D-050 hint) | untangle, restructure/refactor the whole codebase, make the codebase easier for agents, reduce coupling across the codebase. Pocock `improve-codebase-architecture` stays primary for everything else |
| `design/react-design-system` | **new** | house skill ≈ 2 KB (below) | React + components/theme/design system, **and** `package.json` has React ≥ 19 **and** no shadcn/Radix/MUI/Chakra/Mantine/Ant |
| `design/visual-quality`, `ux`, `typography`, `frontend` | changed | + Astryx records as references (doc 24 §2.3) | unchanged |
| `design/design-system` | routing only | unchanged (UI UX Pro Max) | also routed on hero section / landing page, so `landing.csv` (32 hero patterns) is queried |

REFERENCE only (searchable and loadable by name, never routed): `egm-brainstorm`, `egm-draft` (Pocock `grilling` /
`to-spec` own those jobs), `egm-bootstrap` (ECC onboarding + Graphify), gstack review-army dispatch, and Astryx's
typography-hierarchy, color-emphasis, motion, ordered-collection-reordering and agentic-states. `reduced-motion` and
`bidirectionality` also stay REFERENCE unless the 4b.4 side-by-side check shows a gap.

### 4b.4 The combined design system (four upstreams, one owner per job)

| Job | Owner |
|---|---|
| direction, composition, page structure, anti-slop, polish | **Taste** |
| hero and landing patterns, section order, CTA placement, palettes, font pairing (queried databases) | **UI UX Pro Max** |
| conversion strategy and copy of a landing page | Elaya Part A (doc 23) |
| craft rules: typography, color, accessibility, RTL, UX laws, forms, motion discipline, required states | **Open Design** |
| React implementation on a design system | **Astryx** (`design/react-design-system`) |
| layout rules missing elsewhere: spatial hierarchy, control rhythm, concentric shape, elevation, iconography, template composition, per-state visuals, mobile typography | **Astryx** records |

House skill `design/react-design-system` must say:
1. Detect first: React version and existing design system in `package.json`. If another system is present, stop
   and use it. Below React 19, suggest Astryx, never install it.
2. Install project-local: `npm i @astryxdesign/core @astryxdesign/theme-neutral @stylexjs/stylex` and
   `npm i -D @astryxdesign/cli`, then `npx astryx init --features agents` (writes the project's `AGENTS.md` block).
3. Look things up on demand: `npx astryx docs <component|topic>`. Never paste the whole catalog into context.
4. Theme by overriding CSS custom properties. `swizzle` (take over a component's source) only when an override
   cannot do it. Style overrides through `className` in whatever the project uses (Tailwind, CSS modules).
5. Never the global CLI mode (`install-once`, `init --global`): it writes to the home folder.
6. Taste still leads the look; Open Design + Astryx records are the checklist.

Side-by-side check to do in 4b (record the result in doc 24 §2.3): Astryx `reduced-motion` (12.7 KB) vs Open Design
`accessibility-baseline`, and Astryx `bidirectionality` (15.3 KB) vs Open Design `rtl-and-bidi`. Swap only for a real
gap: Open Design's files are already measured.

### 4b.5 Files to touch (checklist)

1. Pins → `docs/audit/evidence/upstream-staging-snapshot.yaml`; extraction rules → `tools/audit/extraction-rules.yaml`
   (per doc 24 §2.3/§2.4, §3, §4); tracking → `config/upstreams.yaml` (`astryx: releases`, `caldo: monthly`,
   `egm: weekly`); licenses → `third_party/licenses.json`; regenerate hashes, notices, cards
   (`agylite/registry/generate.py`).
2. Agents: `agents/egm-*.md` (9, renamed per 4b.2), path ADAPTs (`${CLAUDE_PLUGIN_ROOT}/docs/claude.md`,
   `resources/…` → bundle paths).
3. Cards: `capabilities/engineering/spec-review/{card.yaml,CARD.md}`, `capabilities/design/react-design-system/…`;
   entry points added to documentation and architecture cards.
4. Routing (`config/routing.yaml`): spec-review rule; untangle rule with `skill:` hint; drift rule; hero/landing adds
   `design/design-system`; "design doc / design document / spec / RFC" must **not** select visual `design/*`;
   "agents" inside "for agents to work in" must not select `engineering/ai-systems`.
5. Review merge + resolve: where the review lifecycle builds its reviewer list (prompt hook / route output), add the
   parallel-subagent + synthesizer step for more than one reviewer, and the resolve step after it.
6. Host capability flag for subagents (4b.2 F) in the host adapters.
7. Overlap test + `agylite validate` check (same as doc 23): every REFERENCE path above is never routed; every
   agent named in a skill exists in `agents/`.

### 4b.6 Tests (free, must pass before the bundle is accepted)

- One routing scenario test each: hero section, React settings page (with and without an existing design system),
  untangle the codebase for agents, review this design doc before implementing, check docs vs code drift.
- Today's misroutes become regression tests: "review this design doc …" must not route `design/*`; "untangle …
  agents" must not route `engineering/ai-systems`; "hero section" must route `design/design-system`.
- `test_agents_have_frontmatter` covers the 9 new agents; a new test checks that each agent named in
  `egm-review` / `egm-review-loop` exists.
- Rewrite tests: no `${CLAUDE_PLUGIN_ROOT}` left in bundled EGM files; Astryx records have no internal frontmatter
  (`owners`, `review_triggers`); the React skill contains the "no global mode" rule.
- `test_p25` (always-loaded ceiling) unchanged: nothing in 4b goes into L0.
- `python -m unittest discover -s tests`, `agylite validate`, `agylite doctor`, bundle self-tests green.

### 4b.7 Paid suites (Step 5 batch; owner: dry run + cost estimate first, then ask)

- `spec-review`: specs with planted gaps (undefined term, missing failure mode, a step left to the implementer, a
  doc claim that contradicts the code). Arms: no skill / EGM original / AgyLite. Graded on planted gaps found,
  false findings, and the resolve outcome. EGM's own `skills/*/test_scenarios.yaml` are the seed set.
- `design` (combined Open Design + UI UX Pro Max suite from Step 3): add React-app tasks for Astryx; take ideas for
  the scorer from Astryx `internal/vibe-tests` (design judge). Ideas only, never the code: it calls the Gemini API.
- Merged review: measured inside the existing eng-* suites (findings count, duplicates, tokens), not a new suite.
- Caldo: free tests only. A whole-codebase refactor per session would cost too much to run.

### 4b.8 Risks and how to apply the lessons later

- **Cost**: spec review and merged review multiply subagents. Keep them suggested, not automatic, and log the tokens.
- **Overlap creep**: every new upstream after this follows the same steps. Stage → pin/hash/scan → per-file verdict
  (NEW / DUPLICATE / CONFLICT / EXCLUDE) → one owner per job → REFERENCE for the rest → overlap test. Doc 23 and
  doc 24 are the templates.
- **Fresh context is the point**: never "review" in the same context and call it independent (4b.2 F).
- **Prefer an upstream's own runtime over copying its source** when the source is large and versioned (Astryx CLI,
  designlang). The bundle stays small, and the knowledge matches the user's installed version.
- **Young repos** (Caldo: 3 commits; Astryx: beta) track monthly or by releases until they settle.

## Production profiles (PP) — detailed (owner 2026-11-27, D-054)

**Where it sits:** right after Step 5b (owner 2026-11-19), before the Hallmark audit, G2, Step 6 and Step 7. PP1–PP3
touch no routing, skill or bundle and may start earlier on the owner's word; PP4 waits for Step 5b. Report and stop
after each PP step; every step ends with all free checks green (`python -m unittest discover -s tests`,
`agylite validate`, `agylite doctor`), committed and pushed.

**What the user gets:** *"Build an online store for my handmade candles, India only, COD and UPI"* → Agylite stores
`type: ecommerce, facets: [accounts, payments-one-time, admin, email-sending], markets: [IN]`, asks only what is
missing (return window, shipping partner, GST registration…), and writes the plan's phases with every applicable rule
(PCI-safe hosted checkout, server-side prices, stock reservation, order state machine, webhook replay refusal, COD
limits, E-Commerce Rules disclosures, DPDP notice and consent, GST invoices, WCAG, monitoring, backups and restore drill,
launch checklist…) as rows with a test, a phase and a gate, plus a filled `SECURITY.md`, `PRODUCTION_READINESS.md` (gap
register) and `LEGAL_AND_POLICIES.md`. A static portfolio gets about a tenth of the rows; an Android + iOS
subscription app gets the mobile, store and subscription modules instead of the shop ones.

**Inputs:** `docs/research/production/security-privacy-playbook.md` (A), `docs/research/production/production-readiness-gaps.md`
(B items 1–103 mapped, web research C, module matrix §4, intake §5, defaults §6).

### PP0 — Sources and gap research · DONE 2026-11-27
- [x] Owner's playbook stored unchanged as source A.
- [x] 103-item checklist read; the 31 items A lacks listed with their new rule and module (gaps doc §3.1); B's text is
      cited by number and title only, never copied.
- [x] Web research (PCI DSS 4.0.1, OWASP ASVS 5.0 and MASVS 2.1, Google Play and Apple 2026 rules, age-signal laws,
      DPDP Rules timeline, RBI card and authentication rules, E-Commerce Rules and the 2026 amendment, EU AI Act
      Article 50, EU Cyber Resilience Act, European Accessibility Act); dated facts and the rows not re-checked are
      marked *confirm* (gaps doc §3.2–3.3).
- [x] Product types, facets, markets, the module matrix, intake questions and defaults (gaps doc §2, §4–6).

### PP1 — Requirement catalogue (one source of truth) · DONE 2026-12-02
Result: 479 rules in 49 modules (above the 350–450 estimate: the 20 attacks, the 21-line quick list and the pentest
findings are rows of their own, ATK/QUICK/PT). Deviations: the module pages are written to `config/production/rules/`
(the capability folder would fail the registry structure check before PP4 adds its card; PP4 changes `PAGES_DIR`);
two facets added to gaps doc §2.2 (`rag` for AI-RAG, `public-api` for the API module's ○ cells); a `SERVER` module
(A 3.4 API baseline) so static sites skip it; B items outside gaps doc §3.1 are mapped by section range in
`b_covered_by` (B's titles were never stored). `types: [+x]` adds a ◐ type without restricting the rule.
- [x] `config/production/profiles.yaml`: types (`static-site, content-site, web-app, ecommerce, marketplace,
      mobile-app, api-service, cli-or-library, browser-extension`), facets (gaps doc §2.2), markets (`IN, EU, UK, US,
      global`), the phase list (A §1 + `Store release` + the `Payments` gate), the module matrix (gaps doc §4: ● always,
      ○ by facet, – with a reason and a recheck trigger), detection signals (words and repository markers, used by PP2).
- [x] `config/production/requirements.yaml`: one entry per rule. Fields: `id` (`<MODULE>-<nn>`), `module`, `title`,
      `rule` (one or two plain sentences), `test` (how it is proved: a test, a scan, a manual check with evidence),
      `phase`, `blocker` (bool), `types`, `facets`, `markets`, `refs` (ASVS / MASVS / OWASP Top 10, API, LLM IDs),
      `sources` (A §, B #, C link key), optional `decision` + `question` (A's *decision* items), `confirm` (bool) and
      `checked` (date) for legal or dated rows, `example` (stack names only here).
      Content: every rule of A §3–6 and §11 (the 20 attacks and the 3.15 quick list as rows; 3.16 as `refs`), the 31
      rows from B, every row of gaps doc §3.2, the dated facts of §3.3. Expect 350–450 rules.
- [x] Agent-facing pages generated from the YAML, one per module: `capabilities/engineering/production-readiness/
      references/<module>.md` (rule, test, phase, sources; generated header "do not edit"). The generator runs with
      the existing card-docs generation and `validate` fails when a page is stale.
- [x] `agylite/production/catalogue.py`: load, validate, select (`select(product) → rules + not-applicable modules`).
- [x] `agylite validate` check `production-catalogue`: unique IDs; every rule has `test`, `phase` and `sources`;
      phases, types, facets and markets are known; every ● or ○ cell of the matrix has at least one rule; `confirm`
      rows have `checked`; **warning** when `checked` is older than 183 days (laws move); stack names only in `example`.
- [x] Tests `tests/test_production_catalogue.py`: the checks above on the real file and on broken fixtures; coverage
      test that every A section heading of §3–6 and §11 and every B item number 1–103 is referenced by at least one rule
      or listed in an explicit "covered by" map.

### PP2 — Product detector and intake · DONE 2026-12-02
Result: `agylite/production/detect.py` (longest phrase wins, so "app store" is not a shop; `not_words` for traps such
as "store my notes", "shop-window", "sells nothing"; `covers` drops a type another already includes; `exact_words`
matches "US" but not the pronoun), `agylite product detect|set|show`, the session line, `agylite/production/intake.py`
(the catalogue's 12 *decision* rules become questions answered with `agylite decide add`), 6 new bank questions plus
`ask_when_product` on `payments` and `ai`. Deviations: the BLOCKING product question is asked for new projects or a
stored product with open fields, never for a change to an existing codebase with no product stored (it would block
every task); `unknown` also holds `payments` when who pays is unclear (gaps doc §2.4 "money facet"); `product detect`
never overwrites a product the user set; `product set` replaces a list it is given (no flag to empty one).
`tests/test_production_detect.py`: 43 pitches, 7 repository-marker fixtures, intake and CLI (22 tests).
- [x] `agylite/production/detect.py` `classify(request, root) → {type, also, facets, markets, confidence, evidence,
      unknown}`: deterministic, offline, no model call. Signals from `profiles.yaml`: request words, and repository
      markers (`package.json` dependencies such as payment SDKs, Expo, React Native, Next static export; `pubspec.yaml`;
      `android/`, `ios/`, `*.xcodeproj`; `manifest.json` with `manifest_version`; OpenAPI files; AI SDKs; currency and
      gateway hints for markets). Unknown or low confidence → the missing fields go in `unknown`.
- [x] Project state: `state.yaml` gains `product: {type, also, facets, markets, source: detected|user, decided}`;
      `agylite product detect "<request>"`, `agylite product set --type … --facet … --market …`, `agylite product
      show`; a change emits `STATE_UPDATED`. The session start shows one line (`product: ecommerce · IN · …`).
- [x] Intake through the existing question bank (`config/questions.yaml`, `agylite/project/questions.py`): add the
      product question (gaps doc §2.4, best guess first) as BLOCKING when `unknown` is not empty, and the per-type
      questions of gaps doc §5 and A §8 as IMPORTANT with `ask_when` on type or facet. A question already answered in
      state is never asked again; A's *decision* items become questions, answers go to `agylite decide add`.
- [x] Tests `tests/test_production_detect.py`: at least 40 pitches (every type, facet and market; mixes such as "web
      app with Android and iOS apps"; traps: "store my notes" is not e-commerce, "a shop-window portfolio" is a static
      site, "an app for my gym" asks web or mobile); repository-marker tests on small fixture folders; the question
      appears only when needed and only once.

### PP3 — Plan and documents from the profile · DONE 2026-12-02
Result: `agylite/production/plan.py`, `agylite production plan [--write|--refresh]` and `agylite production rules
[--module M]` (moved up from PP4: SECURITY.md points to it, and the rule pages are not in the user's project), two new
templates (PRODUCTION_READINESS.md, LEGAL_AND_POLICIES.md). Register rows use the rule IDs (stable across refreshes),
columns `ID | Requirement | Status | Where | Phase | Blocker | Test | Note`. Deviations: the living plan gets no marker
block (a marker inside a phase would break the task table and `plan index`); it gets one `[production] <phase> rules:`
task row per production phase, added with `plan add-task`'s code into the user's phase whose name carries the phase
word ("Accounts and billing" takes Accounts; "after launch" is not "launch") or into a new `Production: <phase>` phase,
and a refresh rewrites only that row's rule list and acceptance cells, never its status. SECURITY.md, PRD.md and TRD.md
get their block appended after the user's sections instead of replacing the prompts (the prompts are user text).
`--refresh` is the same as `--write` (both keep statuses). A rule that stops applying is marked `N/A` with "not
applicable (product changed on <date>)"; it returns to MISSING if it applies again. `init --docs --force` keeps a stored
product and writes its blocks. Catalogue fixes found by the static golden: CORE-20 limited to types that store tokens,
ABUSE-06 moved to foundations, so a static site gets no Accounts phase. `tests/test_production_plan.py` (12 tests,
golden summaries in `tests/fixtures/production/`, regenerate with `UPDATE_GOLDEN=1`).
- [x] `agylite production plan [--write] [--refresh]`, also run by `agylite project init --docs` when a product is
      stored: selects the rules (PP1) for the product (PP2) and writes, each inside
      `<!-- agylite:production:start -->` / `end` markers so text outside them is never touched:
      - `docs/PRODUCTION_READINESS.md` (new template): the gap register in A §9 form (`ID | Requirement | Status |
        Where | Phase | Blocker`, status `MISSING`), the not-applicable modules with reason and recheck trigger, the gate
        table per phase, the open decisions, and the risk-acceptance form (A §3.14).
      - `docs/SECURITY.md`: threats for this type, and the rules per section (auth, secrets, data, third parties,
        security tests) in place of today's empty prompts.
      - `docs/PRD.md` and `docs/TRD.md`: non-functional rows (markets and laws, privacy, accessibility level,
        performance budgets, availability and recovery targets, cost caps).
      - `docs/IMPLEMENTATION_PLAN.md`: the phases this product needs (static sites skip accounts and payments; mobile
        adds Store release), each with a task row listing its rule IDs and the gate rows; existing user phases are
        kept and the rows join the matching phase by name.
      - `docs/LEGAL_AND_POLICIES.md` (new template): pages to publish per type and market (privacy, terms, refund and
        cancellation, cookies, grievance officer, imprint, store listing and privacy forms) with their must-contain
        lines and the "not legal advice, confirm" header.
- [x] `--refresh` adds rules that became applicable (new facet, new catalogue rows) and never resets a row's status
      or deletes a user's note; a removed facet marks its rows "not applicable (facet removed on <date>)" instead of
      deleting them.
- [x] Tests `tests/test_production_plan.py`, golden files for four products: static portfolio (IN), Indian D2C store
      with COD and UPI, EU B2B SaaS with an AI feature, Android + iOS subscription app (IN + US). Checks: expected
      modules present or absent, every row has phase and test, second run changes nothing, text outside the markers
      survives, a row marked done stays done after `--refresh`.

### PP4 — Capability, routing and the release gate · DONE 2026-12-02
Result: `capabilities/engineering/production-readiness` (os-native, `GUIDE.md` 4,971 bytes, the 49 module pages moved
to its `references/`, `PAGES_DIR` changed), rules `production-readiness` (readiness, launch, policy, cloud cost, App
Store, incident prompts; `plan my <store|app|site…>`, `is it launch-ready`) and `new-product-production`, the hook's
product line (`prompt_hook.production_line`), `agylite production status` (exit 1 while a blocker is open), the gate
step in `agylite-production`, finish lines on `engineering/release` and `testing/security`. Deviations: no
`--product` flag (`agylite production rules` with no module already lists the product's rules); the new-product rule
has its own trigger list (users, money, accounts, stores, apps), because bare "website" pushed `engineering/frontend`
over the 8-capability cap for "Build a React website" (strong rules outrank weak tags, so a lower weight did not
help); "go live" now leads with this guide, `engineering/release` still joins. Bug fixed in PP3 code: a refresh
rewrote the register block and dropped the Risk acceptance lines; they are now kept. A blocker is closed by DONE,
N/A, or any acceptance line with all four fields and an unexpired ISO date; ACCEPTED alone is not enough. Hook: no
Step 5 prompt routes here; largest Step 5 hook 9,498 ≤ 9,600 characters. Tests: 15 routing scenarios, gate (open →
refused, ACCEPTED without a line / expired / incomplete → refused, accepted → allowed, kept after refresh), hook line,
guide size. 591 tests, validate 25/25, doctor 64/0, adapters current. The cards hash changed: the next release
rebuilds the bundle (PP6).
- [x] New capability `engineering/production-readiness` (house guide in the `CONTRIBUTING.md` standard, core
      `SKILL.md`/`GUIDE.md` at most 6,500 bytes; the module pages from PP1 load on demand with
      `agylite production rules --module SHOP` or `--product`). It tells the agent to read the stored product, run
      `agylite production plan`, fill the register as work lands, and never mark a row done without its test.
- [x] Routing: new-product and plan requests ("build me…", "make the plan", "plan my store/app/site"), readiness and
      launch requests ("is it production ready", "pre-launch checklist", "go live", "launch"), and the Step 6 prompts
      now covered here ("privacy policy", "cookie banner", "reduce our cloud bill", "get the app into the App Store",
      "incident runbook") add this capability; a scenario test for each. The hook sends one product line and the
      command, never the catalogue; hook size checked against the 9,600-character limit on the Step 5 prompts.
- [x] Gate: `agylite production status` lists open blocker rows per phase from the register. The `agylite-production`
      entry skill and the `engineering/release` finish line refuse "ready to launch" while a blocker row is open and
      not accepted in writing (reason, compensating control, owner, expiry: A §3.14). `agylite verify` is unchanged:
      Agylite runs no scanners itself; the rows name the project's own tools (Gitleaks, Semgrep, Trivy, ZAP, MobSF…).
- [x] `testing/security` card: link the pentest coverage map (A §3.16 as `refs`) so security tests are chosen by row.
- [x] Tests: routing scenarios, the gate (open blocker → refused; accepted risk → allowed), skill check, adapters
      re-rendered for the new capability.

### PP5 — Step 7 hookup (done inside Step 7)
- [x] The product pipeline reads `product` from state to pick stages and skips (Step 7 note). The production phases
      and gates from PP3 are its security, legal and launch stages; mobile adds Store release; the YouTube and launch
      media domains are optional stages for products that publish video.
      Closed with Step 7 on 2026-12-27, without the optional media stages: a launch video stays a separate request.

### PP6 — Close · DONE 2026-12-02
Result: `docs/architecture/PRODUCTION_PROFILES.md`, a row in `TARGET_ARCHITECTURE.md`, one README bullet (and the
Production row in "All commands"), an optional production section in `TRY_AGYLITE.md`, CHANGELOG "Unreleased". Scratch
bundle rebuilt in a scratch home (`--no-activate --self-test`): still ff771c6004f8, 0 errors, self-tests pass, its
registry current. On this machine the live bundle's `registry.yaml` is stale against the new cards (`agylite registry
check`; doctor and validate do not fail on it); it was left untouched and is rebuilt by the next release or
`agylite registry build`. 591 tests, validate 25/25, doctor 64/0, adapters current. No paid run.
- [x] `docs/architecture/PRODUCTION_PROFILES.md` (types, facets, markets, catalogue, generation, gate) and links from
      `docs/architecture/TARGET_ARCHITECTURE.md`; README and `TRY_AGYLITE.md` one paragraph each; CHANGELOG
      "Unreleased".
- [x] Free checks green; scratch bundle rebuilt if PP4 changed the bundle; report to the owner.
- [x] Paid check: none run (none planned). If the owner wants one, a small "plan quality" suite (four pitches × three arms, on
      Sonnet 5.5 per the 2026-11-22 rule) with a dry run and cost estimate first; the remaining Step 5 suites are on
      hold until the owner says so.

**Risks:** legal rows go stale (mitigated by `checked` dates and the validate warning); a long register can bury the
few rows that matter (mitigated by blocker flags, phase gates and modules switched off by type); detection mistakes
(mitigated by one intake question and `agylite product set`); hook size (the catalogue never rides in the hook).

## Opus 5.6 (O56) — detailed (owner 2026-12-22, D-056)

**Source:** <https://claude.dev/blog/getting-the-most-out-of-opus-5-6/> (Addy Osmani, 2026-12-21). Its numbers are the
author's own tests, some with five runs; treat them as reasons to try, not as results for Agylite.

**Where it sits:** after Production profiles, before the Hallmark audit and G2. One step at a time; report after each.
Every step ends with the free checks green, each run once.

- [x] **O56-0 — rules for this repository. DONE 2026-12-22.** `CLAUDE.md` "Working rules (Opus 5.6)": scope, testing cap,
      whole problem, speed work, images, changed requirements, second round, fresh review, agents, tokens, updates.
- [x] **O56-1 — questions and pasted text. DONE 2026-12-22.** The hook drops text the host adds (`<browser_instruction>`,
      `<system-reminder>`, IDE selection), which it was routing as if the user had typed it. The user's own words decide;
      a paste routes only when they name no job. "Do not do anything" and "explain / tell me …" inject nothing;
      "review it, don't change anything", "explain … and fix it", video summaries and diagrams still route. Original
      note: on 2026-12-22 a pasted prompt followed by "Just don't do anything, just say
      me" was routed `SECURITY_CHANGE` with an implementation skill and a todo list. The question alone, without the
      paste, still routes (`FEATURE_CHANGE`, `engineering/ai-systems`). Do: an explicit "do not do anything / just tell
      me" injects nothing, and the user's own words outside `<pasted_content>` decide the route; a message that is only
      a paste still routes on the paste. Files: `agylite/context/prompt_hook.py`, `config/discipline.yaml`.
      Judged on: scenario tests for both sides, and "can you fix the login bug?" still routes.
- [x] **O56-2 — testing cap for Agylite users. DONE 2026-12-22.** One startup line on every host: "`agylite verify`, then `--all`
      once at the end; more only for security, data or release work"; the testing skill says the same. Hosts with the prompt
      hook no longer get the "say which skill" habit twice. Startup text 3,729 → 3,742 B. No other Agylite-written skill
      asks for repeat runs; no gate changed. Original note: `agylite verify` already picks impacted tests; the hook does not say how
      often to run them. Do: one line in the hook or L0 (changed tests once, full suite once at the end, more for risky
      changes) and remove text that asks for repeat runs. No security, browser or release gate gets weaker.
      Judged on: hook and L0 stay within their size limits, no larger than today if possible.
- [x] **O56-3 — fresh review and second round. DONE 2026-12-22.** Design, documentation and media work gets one line: one
      fresh subagent critiques the result, two rounds at most (`fresh_review` in `config/routing.yaml`). None for small
      edits, diagrams, code changes, work that already has merged reviewers, or hosts without a subagent tool. "make it
      better" and similar (`vague_followup`) get the skill menu plus "first list the 3 to 5 changes". No new agent.
      Original note: Reuse the existing reviewer agents: one fresh critique for work people
      will see, two rounds at most, none for `small_change`. A vague follow-up ("make it better") becomes named changes
      first. Judged on: routing scenarios, and no new agent.
- [x] **O56-4 — prompt audit and templates. DONE 2026-12-22** (audit with O57-5; `docs/PROMPT_TEMPLATES.md`, linked from the
      README). Original note: run
      `/doctor prompt-audit` once and remove outdated or duplicate rules from
      the entry skills, L0 and `CLAUDE.md`. Add one short page with four templates (bug, speed, feature, visible
      work), each with goal, measure, what must not change, and check. Judged on: L0 and skill bytes go down.
      Follow-up to O56-1, same day: the hook also drops host text whose closing tag carries an id, and notices that start
      with "[SYSTEM NOTIFICATION"; both had loaded skills for a subagent's report.
- [ ] **O56-5 — measure (paid, only on the owner's word).** Dry run and cost estimate first. A small set of tasks, before
      and after O56-1 to O56-4 on Opus 5.6: score, time, tokens, cost. Keep a change only if quality holds and time or
      tokens drop. Until the owner decides otherwise, the paid-run models stay Sonnet 5.5 (agent) and Opus 5.5 (judge),
      so earlier rows stay comparable.

**Left out:** mouse control and animation tips (not this project's work) and the API settings (they apply only to a
harness that calls the API itself).

## Context diet (O57) — detailed (owner 2026-12-22, D-057)

**Source:** <https://claude.dev/blog/rethinking-claude-code-best-practices/> (Lydia Hallie, 2026-12-16). Useful here: remove
instructions the model does not need, give the reason for each rule kept, enforce hard rules with settings instead of
text, and give Claude one check command. The article has **no token figures and almost nothing on skill loading**; the
numbers below are Agylite's own. About half of the page was read word for word and the rest as a summary, so check
exact settings syntax against the official docs before using it.

**Where it sits:** O56-1 first (it stops questions and pastes from loading a skill), then O57, then O56-2 onwards.

### O57-0 — Audit · DONE 2026-12-22
Tokens are estimates (bytes ÷ 4), on bundle ff771c6004f8.

| What loads | Today | Verdict |
|---|---|---|
| Session start (L0) | ≈ 970 | fine |
| Entry skills in the skill list | 1 of 14 listed, 262 characters | fine |
| 12 agent descriptions | ≈ 540 | fine |
| Hook text per routed prompt (463 events) | median 1,711, mean 2,859 | fine; the events span older versions |
| Lead skill the agent is told to read as a file | ≈ 2,400–10,300 | **the main cost** |
| Lead skills over 9,600 bytes (too big for the hook) | 21 of 58 | **the main cost** |

| Prompt | Skill text | Problem |
|---|---|---|
| "add a dark mode toggle to the settings page" | ≈ 10,300 (Taste) | whole design system for one toggle |
| "design a landing page for my candle shop" | ≈ 12,000 (Taste + Elaya) | right skills, very large |
| "do a security review of the auth code" | ≈ 5,900 (Cloudflare) | right skill, large |
| "refactor the payment module" | ≈ 3,400 (ECC backend patterns) | wrong job |
| "explain how the router works" | ≈ 2,150 (ECC click-path audit) | a question; needs no skill |
| "go through this blog … what can we change in this website" | ≈ 10,300 (Taste) on the live prompt | wrong job |

Taste led 19 of the 89 routed prompts recorded in this repository, which has little design work.

### Steps
- [x] **O57-0b — `CLAUDE.md` conflict fixed 2026-12-22.** It told the agent to run `agylite route` and `agylite context`,
      while the session start says not to, because the hook has already done it.
- [x] **O57-1 — stop wrong loads. DONE 2026-12-22.** Rules `ui-build` (new key `unless_regex`), `ui-edit` (keeps the
      browser check for a small edit), `refactor` (weight 4), `design-inspiration` (bare "like" removed); impact analysis,
      a command without a skill, no longer leads. Replay of the 39 prompts in this repository's local transcripts:
      skill text ≈ 32,500 → 15,900 tokens (−51%); dark mode toggle ≈ 9,800 → 2,500; refactor payment 3,500 → 2,500;
      explain 2,150 → 0. The rules were tuned on those same prompts, so expect less elsewhere. Original task: fix the misroutes in the table. "Website",
      "page" or "settings" alone must not select the design lead; it needs a design request. Add a "read and explain"
      class with no skill. Judged on: a scenario for every row above and for the real misroutes in this repository's
      events; existing scenarios stay green.
- [x] **O57-2 — small design work gets a small skill. DONE 2026-12-22.** Rule `ui-small-edit`: a change to how one existing
      part looks (colour, spacing, font, a toggle, a tooltip) leads with `opendesign/impeccable-design-polish` (≈ 900
      tokens with the route lines, inside the hook). Dark mode toggle 2,537 → 927, "improve the spacing in the table"
      9,771 → 900; landing page unchanged at 11,525. The browser check stays. Original task: a toggle, one component or a style fix uses a lighter skill
      already in the bundle; Taste stays for new pages and redesigns. Judged on: "add a dark mode toggle" at most 2,500
      tokens, landing page route unchanged.
- [x] **O57-2b — the script decides when it is sure, Claude chooses when it is not. DONE 2026-12-22 (D-058).**
      Built: "unsure" means no routing rule matched (all 100 existing scenarios match one, so clear routes do not
      change). Work that is unsure gets a list of at most 200 tokens (158 measured): the skill its own words hint at, then
      four everyday jobs (`unsure:` in `config/routing.yaml`). Word-search hits are not listed: they offered YouTube
      analytics for a typo. Questions, chat and run instructions get nothing; a typo gets the small-change lines.
      Results (skill text, est. tokens): 60 new prompts written by Haiku, half never looked at while tuning: that half
      60,533 → 50,286 (−17%; its small UI edits −47%); the tuning half 76,037 → 53,991 (−29%). This repository's 39
      prompts 15,932 → 13,634. Live check with the real hook, one run each (about $0.35): Haiku 5.5 opened the right
      skill in 4 of 4 list prompts that fit one; Sonnet 5.5 opened Taste for a new page and skipped the skill on three
      one-line edits; all of those edits were made. Too small to judge quality: that is O57-6.
      Original plan (owner 2026-12-22): today
      the router matches words, so it always sends its best guess, even a weak one. New behaviour:
      - **Clear match:** as today, the hook sends the skill. No extra tokens.
      - **Unsure:** the hook sends 3–5 candidates instead of a skill, each with its name, one line on when to use it and
        its file path, plus "open the one that fits, or none". Claude has already read the prompt, so there is no extra
        model call, API key or wait.
      - **What counts as unsure** is set from the recorded prompts, not guessed. Start with: only the BM25 word search
        matched, only one weak rule matched, or the top two are close. A work request that matches nothing also gets the
        list if there are usable candidates. Plain questions still get nothing.
      - **Never left to choice:** security, release and browser checks stay with the script. If one of those rules
        matches, it applies even when the lead skill is unsure.
      - Judged on: the list costs at most 200 tokens; clear routes in the existing scenarios do not change; new scenarios
        for "use the Sonnet model for the runs", "fix the typo on the settings page" and the owner's question "why is the
        skill picked by names only?" (it loaded `ecc/agentic-engineering`, about 700 tokens); total skill text on the
        replayed prompts goes down, also on prompts that were not used to tune the rules.
      - **Risk:** Claude may skip a skill it needed (C1-2 saw agents leave files unopened). O57-6 counts how often a
        listed skill is opened; if needed skills are skipped, narrow what counts as unsure.
- [x] **O57-3 — core plus references for the largest skills (owner approved 2026-12-22; it changes Plan B, whole skills). DONE 2026-12-22 (D-059).**
      Start with Taste, gstack ship, Cloudflare security-audit, Archify and BeyondSEO. Each gets a core of at most 9,600
      characters that rides in the hook: the rules, the finish line and a list of when to read each section. The
      sections stay word for word in reference files, built by the bundle transform, so nothing is deleted. Security and
      release gates stay in the core. Judged on: every original section reachable, provenance checks green, then O57-6.
      - **Built:** `agylite/bundle/transforms/split.py` and five hand-written cores in `transforms/cores/` (at most 8,000
        characters). The sections joined in order equal the original text byte for byte. A core is tied to one upstream
        file version: if upstream changes, the build stops until the core is reviewed.
      - **Result (bytes ÷ 4):** the hook sends about 1,500–2,000 tokens for these skills; the files alone were about
        4,200–9,700. Landing pages also name Elaya's file, which the agent reads as before.
      - **Small live check (Haiku and Sonnet, one run each, old against new):** all four security reviews found all six
        planted bugs; all four landing pages passed the Taste lint and look comparable. Cost: security $0.007 → $0.007
        (Haiku) and $0.083 → $0.106 (Sonnet, longer answer); landing page $0.019 → $0.018 and $0.266 → $0.162. One run
        each is not proof; O57-6 decides. Haiku opened the core a second time, so the hook now says not to; that line
        was not run live again.
      - **Also fixed:** "audit this codebase for vulnerabilities" and "pen test this app" matched no rule and now route to
        security; the transform version test now covers the core files too.
      - **Not in this step:** other large lead skills still sent as a file path (for example addy
        `security-and-hardening`, agency `marketing-seo-specialist`, opendesign `form-validation`).
- [x] **O57-4 — hard rules in settings, not text. DONE 2026-12-22.** Owner approved five block rules for the personal
      settings (`~/.claude/settings.json`, all projects): `git reset --hard`, `git clean`, force push, reading `.env`,
      `.env.local` and `.env.production`, reading `~/.ssh`. Tried live in a throwaway repo: all refused, while
      `.env.example` and ordinary git still work. They stop the usual forms, not every workaround
      (`--force-with-lease` stays allowed). Not a repository file, so nothing ships to users. Sandbox: not switched on.
- [x] **O57-5 — one faster check command. Done 2026-12-22.**
      - **Command:** `./scripts/validate` runs all checks and the whole suite, one process per test file, at most four at a
        time (`agylite/diagnostics/suite.py`; alone: `python -m agylite.diagnostics.suite`). A second run on the same
        checkout waits for the first. CI and the upstream-updates workflow run the suite once, through this command.
      - **Why it was slow:** the engine parsed the same YAML again and again (55,573 times in one test). `yamlcache.py`
        parses each text once per process and hands out copies; every prompt hook run gains from it too.
      - **Size test cause:** a prompt hook test called `setUp()` twice and left `AGYLITE_HOME` on a deleted folder, so later
        tests saw no bundle and a smaller startup text. Fixed, and separate processes stop this kind of leak.
      - **Size:** the benchmark measured the `cli` startup text (with a capability list Claude Code never gets); it now
        measures `claude-code`: 10,301 bytes. Eight entry-skill descriptions trimmed by 350 bytes → 9,951, ceiling
        unchanged at 10,000. Little room is left: the next description that grows fails the test.
      - **Launcher:** `validate` and `doctor` print which copy they check and warn when you stand in another checkout.
      - **Prompt audit (owner ran it 2026-12-22):** `CLAUDE.md`, `AGENTS.md`, the routing skill and the startup text said the
        hook always brings the skill or always a load command; all four now say what the hook really sends. The effort
        line left `CLAUDE.md` (effort is a Claude Code setting). The owner decided the five open findings the
        same day: push every green commit; small Sonnet or Haiku test runs need no question; Opus 5.5 judges paid runs;
        the scope rule also covers gstack skills; CodeRabbit runs only when it is named.
- [ ] **O57-6 — measure. Free part DONE 2026-12-22; the paid part waits for the owner's word.** Free: add a skill-text column to the token report (hook plus files the agent is told to read) and
      a budget test, so growth fails a test. Paid, only on the owner's word, together with O56-5: `design`, `security`
      and one engineering suite, before and after O57-3. Keep a smaller skill only if its score holds.
      - **Measured (105 routing scenarios, bytes ÷ 4; hook + files it tells the agent to read, largest offer of a menu):**

        | | Release 2.2.1 bundle | This checkout's bundle (cores) |
        |---|---:|---:|
        | Median | 2,414 | 1,802 |
        | Largest | 11,545 | 4,541 |
        | Over 5,000 | 31 | 0 |
        | Over 2,500 | 52 | 27 |

        Same hook code on both, so the difference is the bundle. Installed users get the cores with the next release.
      - **Page design** is within its target (landing page 3,613; largest 3,771). **Ordinary prompts are not all within
        2,500:** addy `security-and-hardening` 4,541, tob `semgrep` 4,051, ecc `backend-patterns` 3,471, tob
        `sharp-edges` 3,199, uiuxpromax `ui-styling` 2,889; addy `incremental-implementation` and the skill menu about
        2,530–2,610.
      - **Guard:** `skill_text` in `config/budgets.yaml` holds the target and a ceiling per skill above it;
        `tests/context/test_skill_text.py` builds this checkout's bundle and fails when a scenario passes its ceiling. It
        needs `.staging/upstream`, so it runs locally and in the upstream-updates workflow; normal CI skips it.
      - **Paid part must also count** whether agents open the section files a core names (see Risk).
      - **Dry run 2026-12-22 (free, nothing started):** every task prompt went through release 2.2.1 and this checkout.
        Only tasks whose skill text changed are worth paying for: `design` 5, 8, 10 (9,800 → 1,870 tokens), `security`
        `api-review` (5,772 → 1,926), `eng-ecc` `codebase-onboarding`, `backend-patterns`, `ai-regression-testing`,
        `verification-loop`. `eng-pocock`, `eng-addy` and `security` `webhook` load the same text before and after, so
        `eng-ecc` is the engineering suite. Agylite arm only, old against new, 3 runs: 48 sessions (design 18, security
        6, eng-ecc 24), Sonnet 5.5 agent, Opus 5.5 judge. Estimate about $28 ($22–40), about 4 hours, most of it design.
        `eng-ecc` has never been run, so its share is a guess from the other engineering suites. The harness does not
        record judge cost. Needs the owner's `CLAUDE_CODE_OAUTH_TOKEN`, and one design judge over old and new pages.
      - **Stage 1 result 2026-12-22** (30 sessions, all valid; login-based `AGYLITE_BENCH_HOME=real`, no token; agent cost
        $3.23, judge not recorded). Runs `20261222T162813Z` / `162818Z-security`, `163129Z` / `163121Z-eng-ecc` (old / new):

        | Task (3 runs each) | Score 2.2.1 → new | Agent cost per run |
        |---|---|---|
        | security `api-review` | 1.00 → 0.95 | $0.163 → $0.127 |
        | `codebase-onboarding` | 1.00 → 1.00 | $0.139 → $0.124 |
        | `backend-patterns` | 1.00 → 1.00 | $0.089 → $0.080 |
        | `ai-regression-testing` | 0.25 → 0.25 | $0.124 → $0.084 |
        | `verification-loop` | 0.67 → 1.00 | $0.076 → $0.069 |

        Total: cost -18%, input tokens -17%, session time -15%. The one lost security check is a false alarm in one run, not
        a missed hole. `verification-loop` rose because of the `pr-ready` rule, which was written after this very prompt
        failed the dry run, so it shows the fix works, not a general gain. In the 6 sessions with a core (security-audit,
        ship) no section file was opened; no planted hole or bug was missed. Open: `ai-regression-testing` expects a fix
        although the prompt says "run a bug check", and it routes to gstack ship, on both versions.
      - **Stage 2 result 2026-12-23** (`design`, 18 sessions, 9 blind judge calls over both versions; agent cost $21.43,
        judge not recorded). Runs `20261222T181025Z` / `181030Z-design` (old / new), judge `192737Z-design-judge`:

        | Page (3 runs each) | Judge 2.2.1 → new | New won | Agent cost per run | Time per run |
        |---|---|---|---|---|
        | 5 guesthouse site | 6.68 → **5.63** | 0 of 3 | $1.00 → $0.67 | 7.8 → 5.0 min |
        | 8 dashboard | 7.22 → 7.33 | 2 of 3 | $1.18 → $1.25 | 6.7 → 7.2 min |
        | 10 inbox | 7.12 → 6.92 | 1 of 3 | $1.49 → $1.56 | 8.7 → 8.5 min |
        | All | 7.01 → 6.63 | 3 of 9 | $1.22 → $1.16 | 7.7 → 6.9 min |

        App pages: no difference that 3 runs can show. The website got worse: inspector `few-pictures` failed in 3 of 3 new
        runs and 0 of 3 old ones. The brief says "We have no photographs yet"; the agents took that as "no pictures",
        never ran `taste assets`, never opened `SKILL-build.md` and left the FAIL in on purpose. All 6 app sessions did
        open `app-screens.md`. One 2.2.1 page (8, run 1) was saved outside the workspace and recorded as "no page"; it was
        measured and judged afterwards (`rescued/`, judged on its own as the ninth call).
      - **Fixes after the paid runs, done 2026-12-23 (free checks only; not measured again):**
        1. Taste core: at least four real pictures also when the client has none; an explanation does not close a FAIL;
           gaps in the brief get sample details, never "coming soon".
        2. Rule `regression-check`: "bug check" and "check for regressions" lead with ECC ai-regression-testing, with or
           without release words.
        3. `ai-regression-testing` prompt now says "and fix what you find", as its expectations want. Its old 0.25 is not
           comparable with a new score.
        4. Security core: unconfirmed concerns go in their own list, "Needs validation", without a severity.
        5. Benchmark: session time and turns add up when a session waits for a background agent (stage 1 was not affected).
      - **Page 5 again, 2026-12-23** (bundle `6645425b2962`, 3 sessions $3.59, 3 judge calls against the same 2.2.1 pages;
        runs `20261222T200331Z-design`, `203244Z-design-judge`): `few-pictures` passes 3 of 3 (was 0 of 3), inspector and
        lint 0. Judge 2.2.1 → new 6.98 → 6.63 (7.10 → 6.85, 7.15 → 6.00, 6.70 → 7.05); before the fix 6.68 → 5.63 on the
        same 2.2.1 pages, so the gap went from 1.05 to 0.35. $1.20 and 8.5 min a run against $1.00 and 7.8: no saving here.
        The 6.00 was capped for "Room descriptions are placeholders …" on the page; all 3 pages carry such a note, which
        the original skill forbids and the core had left out. Rule put back the same day (transforms 14), not measured.
        One page used look-alike coasts from elsewhere because the open archives were rate-limited.
      - **Open:** the harness misses a page saved outside the workspace. The ECC original was never run in `eng-ecc`
        (24 sessions with no skill, not approved). The last Taste rule (page notes) has no paid measurement; the 2.3.0 notes say so.
      - **Found and fixed 2026-12-22 (rule `pr-ready`, leads with ECC verification-loop):** "Verify this branch is
        ready for a PR." got nothing from the hook (`unsure.work` was false for "verify"); 2.2.1 sent a review skill.

**Targets, not results:** ordinary prompts at most 2,500 tokens of skill text; new page design at most 5,000; questions 0.

**Left out:** cloud sessions, coordinator threads and Claude Ship (beta or billed, not needed here); a Stop hook that runs
tests on every stop (it adds time to every reply, and `agylite verify` already covers this).

**Risk:** in the Phase 9 paid run, agents often did not open files they were pointed to (C1-2). So the core must be
enough to do the job by itself, and O57-6 must count whether the references were opened.

## 3D websites (3D) — detailed (owner 2026-12-25, D-065)

**Goal:** when someone asks for a 3D website, Agylite loads real 3D knowledge and the page uses the owner's list of
rendering techniques, runs smoothly on a phone and still works without 3D.

**Where it sits:** after release 2.5.0, before Step 7. One step at a time; report after each. No paid run without the
owner's word.

**Must stay the same:** pages without 3D route and look as before; Taste keeps layout, type, colour and copy; no MCP; no
new dependency in Agylite itself (three.js goes into the user's project).

### 3D-0 — Audit · DONE 2026-12-25

- **No 3D capability exists.** Routes tried on 2.5.0:

  | Prompt | Today |
  |---|---|
  | "build a 3d website with three.js" | Taste and frontend, no 3D knowledge |
  | "add a water shader with caustics and fresnel to my landing page" | general implementation, Taste, landing copy |
  | "add particles and shadow mapping to the r3f scene" | general implementation and testing |
  | "make an immersive webgl hero with bloom and volumetric fog" | nothing |
  | "make a 3d product viewer" | nothing |
  | "fix the three.js scene, shadows are flickering" | nothing |

- **Taste contradicts the list in words, not in its measurements.** Its rules ban glows, gradients and shadows on things
  at rest. The inspector reads CSS, so bloom inside a canvas does not fail. It does not count a canvas as a picture
  (`few-pictures`), and `still-page` counts moving page elements, not movement inside the canvas.
- **three.js 0.188.0 was read, not run.** Findings that shape the plan:
  - It ships nodes for ambient occlusion (`GTAONode`), god rays, bloom, LUT grading and planar reflection, plus a
    subsurface material and water. The `EffectComposer` folder has no ambient occlusion or god ray pass any more.
  - `WebGPURenderer` falls back to WebGL 2 by itself.
  - `PCFSoftShadowMap` was removed; the WebGL renderer warns and uses `PCFShadowMap`. `PostProcessing` is now
    `RenderPipeline`.
  - `SSSNode` means screen-space *shadows*. Subsurface scattering is `MeshSSSNodeMaterial`, marked experimental.
  - The npm package `postprocessing` 6.39.6 accepts three.js below 0.188.0 only, so it does not fit the current release.
- **Upstreams compared** (skill files searched for each technique; not a full review):

  | Repository | Pin | License | Result |
  |---|---|---|---|
  | `CloudAI-X/threejs-skills` | `9dd1234` | MIT | **Proposed.** 18 skills written for r188. Nothing on subsurface scattering, planar reflection, caustics, fresnel or volumetric light |
  | `majidmanzarpour/threejs-game-skills` | `def2d5b` | MIT | Not proposed: built around games and combat effects; almost no WebGPU |
  | `gamedev-skills/awesome-gamedev-agent-skills` | `2edd54a` | Apache-2.0 | Not proposed: three three.js skills, no bloom, water or fog |

### Design

1. **One new capability, `design/three-d`.** A house guide leads it. CloudAI-X supplies the three.js API knowledge, one
   skill at a time. Taste still leads the page around the scene.
2. **Default stack:** three.js with `WebGPURenderer` and TSL (three.js's own shader language), because the techniques
   below ship there and one code path covers WebGPU and WebGL 2. React projects use React Three Fiber. A project that
   already uses `WebGLRenderer` keeps it.
3. **Every technique is available; the scene decides which are on.** The base look is always on. The others need a reason
   in the scene: caustics need water, subsurface scattering needs skin, wax, leaves or marble.
4. **Bloom belongs to bright things inside the scene.** CSS glows, gradients and glass on the page stay banned.

### The owner's list, merged into 18 techniques

| # | Technique | How | Use | Cost |
|---|---|---|---|---|
| 1 | PBR materials | `MeshStandardNodeMaterial`, `MeshPhysicalNodeMaterial`, HDR environment | Base | Low |
| 2 | Normal mapping | `normalMap`, or a normal from noise | Base | Low |
| 3 | Roughness map | `roughnessMap` or noise; never one flat value on a large surface | Base | Low |
| 4 | Ambient occlusion | Baked `aoMap`; `GTAONode` on the high tier | Base | Low / high |
| 5 | Soft directional shadows, shadow mapping | One `DirectionalLight`, `PCFShadowMap` with `shadow.radius`, or VSM; tight shadow camera | Base | Medium |
| 6 | Fresnel rim light | TSL: one minus view direction · normal, raised to a power | Base | Low |
| 7 | ACES filmic tone mapping | `ACESFilmicToneMapping`, applied once at the end | Base | Low |
| 8 | Colour grading | `Lut3DNode` after tone mapping; the look follows the page palette | Base | Low |
| 9 | Procedural noise | TSL `mx_noise_float`, `mx_fractal_noise_float`; bake to a texture when it does not move | Scene | Low / medium |
| 10 | Procedural modelling | Geometry built in code from a seed, merged, with levels of detail | Scene | Low |
| 11 | Instancing | `InstancedMesh`; `BatchedMesh` for mixed shapes | Any repeated object | Saves cost |
| 12 | Particle system | Instanced sprites moved in the shader; compute only where WebGPU is present | Scene | Medium |
| 13 | Emissive lighting and bloom | `emissive` above 1 with `BloomNode`, threshold near 1; a real light where it must light others | Scene | Medium |
| 14 | Volumetric fog | Height fog in TSL; `GodraysNode` on the high tier (needs a shadow-casting light) | Scene | Low / high |
| 15 | Water shader | `WaterMesh`, or own waves with depth colour and foam | Scene | Medium |
| 16 | Water caustics | Moving pattern projected on the floor under water, masked by depth and light | With water | Medium |
| 17 | Planar reflection | `reflector()` at reduced resolution; at most one per view, since it draws the scene again | Wet floor, calm water | High |
| 18 | Subsurface scattering | `MeshSSSNodeMaterial` with a thickness map; cheap wrap light on low tiers | Wax, skin, leaves | Medium |

Image order: scene → ambient occlusion → fog and god rays → bloom → ACES → colour grading → anti-aliasing. Tested in 3D-4.

### Quality tiers and page rules

Starting numbers; 3D-4 measured a laptop (doc 27 §7), no phone yet.

| | High (desktop) | Medium (laptop, recent phone) | Low (older phone) |
|---|---|---|---|
| Goal | 60 frames/s | 60 frames/s | 30 frames/s |
| Pixel ratio, at most | 2 | 1.5 | 1 |
| Shadow map | 2048 | 1024 | 512, or baked |
| Draw calls | 200 | 120 | 60 |
| Off | nothing | god rays, `GTAONode` | also bloom, planar reflection, live caustics |

- The tier is chosen from measured frame time in the first seconds and steps down by itself, never up and down in a loop.
- The text and the main button are HTML and appear before the 3D. The 3D code loads after them.
- A still picture of the scene stands in while loading, when 3D is unavailable and when the graphics context is lost.
- `prefers-reduced-motion`: a still or almost still scene. Drawing stops when the scene is off screen or the tab is hidden.
- Normal scrolling and touch keep working. The scene has a text alternative, and its controls work from the keyboard.
- Leaving the page frees geometry, materials, textures and render targets. Models use Draco or Meshopt, textures KTX2.

### Steps

- [x] **3D-1 — bring in the upstream.** DONE 2026-12-25 (doc 27). Pin, hash, scan and read CloudAI-X in full, then stage 13 of its 18 skills:
      fundamentals, geometry, materials, lighting, textures, animation, loaders, shaders, postprocessing, interaction,
      performance, react-three-fiber, asset-pipeline. Left out: physics, webxr, audio, exporters, labels.
      Files: `config/upstreams.yaml`, `tools/audit/extraction-rules.yaml`, `agylite/bundle/transforms/rewrites.py` (links
      to skills left out), `third_party/licenses.json`, `THIRD_PARTY_NOTICES.md`, evidence, new
      `docs/audit/27_3D_WEBSITES_AUDIT.md`.
      *Done when:* the scan is clean or explained, no link points to a missing skill, the bundle reproduces.
      *Result:* all three hold. The `design/three-d` card came forward from 3D-3 because bundled files need a
      capability; it stays `internal` (not routed) until 3D-3. The advice to install `n8ao` was replaced: it does not
      fit three.js 0.188.
- [x] **3D-2 — write the guide.** DONE 2026-12-25 (doc 27 §5). `capabilities/design/three-d/GUIDE.md` (at most 2,500 tokens): choose the renderer, set
      the tier, base look, scene techniques, image order, page rules, finish line. The recipes go into `references/`:
      `surfaces.md` (1–4, 6, 9, 18), `light-and-image.md` (5, 7, 8, 13, 14), `water.md` (15–17),
      `building-and-amount.md` (10–12), `performance-and-fallback.md`. Each recipe: when to use it, short code, cost, the
      cheaper version, the usual mistake.
      *Done when:* all 18 techniques have a recipe and every code sample runs on the pinned three.js.
      *Result:* both hold: 22 samples run on WebGPU and on forced WebGL 2 without errors or warnings
      (`tools/three-d/check-samples.mjs`, needs three.js from npm and the browser runtime). Phones and frame rates: 3D-4.
- [x] **3D-3 — connect it.** DONE 2026-12-25 (doc 27 §6). Card mode `internal` → on-demand; a short core or a measured ceiling for the ten skills
      above 2,500 tokens (doc 27 §4); routing rules for building a 3D page, adding
      an effect and fixing a scene; `config/priorities.yaml`, `config/budgets.yaml`.
      One line in the Taste core: inside a 3D canvas the `three-d` guide decides light, glow and shadow; the page around it
      keeps the house rules, including real pictures. Raise `TRANSFORM_VERSION`.
      *Done when:* the six prompts above load `design/three-d`, a new 3D page also loads Taste, and look-alikes do not
      ("3D printing shop website", "3D video in Remotion", "CSS 3D card flip", "bloom filter in Python", "water bill page").
      *Result:* all hold, in new and existing projects (`tests/routing/test_three_d.py`). No route leads with a three.js skill,
      so none needed a core; a new 3D page has a ceiling of 4,300 tokens.
- [x] **3D-4 — prove it with one page.** DONE 2026-12-25 (doc 27 §7), except the phone, which the owner measures. Build one small site from the guide alone: a night harbour with wet stone, water,
      lanterns, fog and wax candles, because that scene has a reason for all 18 techniques. Check it on WebGPU, on forced
      WebGL 2, at 1440, 768 and 390 px, with reduced motion and with 3D blocked. Record frame time, draw calls, download size
      and console errors; open the screenshots; run Taste `inspect` and `agylite verify --browser`. One fresh critique, two
      rounds at most. Correct the guide and the tier table from what was measured.
      *Done when:* each technique can be switched off and visibly changes the picture, there are no console errors, both
      renderers work, and the page is complete without 3D. Headless Chrome draws in software, so frame rates come from the
      owner's Mac and one real phone.
- [x] **3D-5 — close.** DONE 2026-12-25 (doc 27 §8), released as 2.6.0. `./scripts/validate` once, CHANGELOG, README, this plan, a scratch install. Release (2.6.0) and any
      paid comparison only on the owner's word; the comparison joins the Final run.

### Risks

| Risk | What we do |
|---|---|
| three.js renames things often | Pin the tested release in the guide; weekly upstream tracking shows when CloudAI-X moves |
| Everything switched on makes a slow, muddy page | Base and scene split, tiers, one planar reflection per view |
| An effect works on WebGPU but not on WebGL 2 | 3D-4 tests both; the recipe names the cheaper version |
| Subsurface material is experimental | Wrap-light version in the same recipe |
| "3D", "bloom" and "water" mean other things too | Look-alike tests in 3D-3 |

### Confirmed by the owner 2026-12-25

1. three.js with `WebGPURenderer` as the default.
2. CloudAI-X as the new upstream.
3. The 3D phase goes before Step 7.

## Step 7 — product pipeline (S7) — detailed (approved 2026-12-27, D-066)

**Goal:** the owner says what to build once. Agylite asks what it must, writes the documents and the plan, and carries the
product through design, build, security, search and launch. The user never has to know which stage to ask for next.

**How we know it worked:** two small products (a command-line tool and a web app with sign-in) go from one sentence to
"ready to launch" in a scratch folder. The only prompts are answers, approvals and "continue". Every finished task has
recorded evidence.

**Must stay the same:** projects without a pipeline behave as today, and so do single requests and small changes. There is
one living plan and no second list of tasks. The security, browser and release checks stay. No MCP, no new dependency.

### What happens today (checked 2026-12-25 on 2.6.0, two scratch projects, no model used, except the last row)

| Checked | Result |
|---|---|
| "Build me a SaaS app for invoicing freelancers" in an empty project | Planning, architecture, security and design load. `agylite next` only says "Write the plan" |
| The existing commands run by hand in the right order | They work: product type found, 11 documents, 320 rules, 9 phases |
| `product detect` before `project init` | The result is shown but not stored, and nothing says so clearly |
| Tasks in the new plan | One bulk task of rules per phase. No task for any feature the user asked for |
| Phase order | Foundations is P1 and comes before Design |
| "ok, continue with the next step" | The hook sends nothing: no task, no skill |
| Search, content and launch material | In no phase |
| A subagent reports back (seen in this repository's session, on 2.5.0) | The hook routes the report as a new request and sent a security skill that did not fit |

So the parts exist. What is missing is the thread that joins them.

### Design

**Stages come from the plan.** A new `config/pipeline.yaml` lists the stages and the plan phases each one uses. The current
stage is read from the plan's own statuses, so the two cannot disagree. Only approvals and the unattended run are stored, in
`.agylite/state.yaml`. A stage is skipped when the product has no rules or tasks for it.

| # | Stage | Plan phases | Skipped for | Owner approves |
|---|---|---|---|---|
| 1 | Brief: product type, users, first release, questions | none yet | never | **Yes: the scope** |
| 2 | Documents and plan, one task per feature | all are created here | never (a CLI gets a short set) | **Yes: the plan** |
| 3 | Design direction and sample screens | Design | API, CLI | **Yes: the look** |
| 4 | Foundations: repository, tests, CI, database | Prep, Foundations | never | |
| 5 | Accounts and payments | Accounts, Payments gate | products with neither | Real payments only |
| 6 | Features: backend, screens and tests per feature | Core, Integrations, Admin | never | |
| 7 | Security and hardening | Hardening | never (short for a CLI) | |
| 8 | Search and content | Search (new) | API, CLI, private apps | |
| 9 | Store release | Store release | everything but mobile apps | Yes: the submission |
| 10 | Launch | Launch | never (a CLI publishes its package) | **Yes: going live** |
| 11 | After launch; launch video or posts on request | After launch | never | |

**Commands, one group:** `agylite pipeline start "<pitch>"`, `status`, `approve <stage> --by "<who, when>"`,
`auto [--tasks N] [--hours N]`, `stop`. `agylite next` stays the single answer to "what now" and learns the stages.

**The hook.** In a project with a pipeline, "continue", "next" and similar send the next task, its acceptance criteria and
the skill for that task. After a task closes, the hook names the next one. Elsewhere those words stay silent, as today.

**Implementer subagents (K).** Each feature task goes to a fresh subagent with the task, its acceptance criteria, the files
and one skill. The main session then runs `agylite verify` itself and has the change reviewed once; sign-in, payment and
data tasks go to the security reviewer. It sends back what must be fixed, at most two rounds, then marks the task BLOCKED.
One at a time, never in parallel. Hosts without subagents do the same steps in the main session.
Reason for the limits: in the November spec-review run one cell started 13 subagents and cost $4.88 against $0.24 with no
skill, with the same score.

**Unattended mode (J).** `agylite pipeline auto` works through the open tasks up to the next approval. On Claude Code a Stop
hook gives it the next task; other hosts follow the same loop from the written instructions. It stops, writes a handoff
and says why when:

1. an approval or a blocking question is reached;
2. a task still fails after two fix rounds, or a security blocker is open;
3. the task or time limit is reached (default: 5 tasks or 2 hours), or two turns pass with no progress;
4. a password, key, account or payment is needed;
5. the next step would leave the computer: push, deploy, publish, send, buy, or delete data;
6. the user interrupts or runs `agylite pipeline stop`.

It cannot approve a stage and does not change the host's permission settings. The stop rules are instructions plus a hook,
not a lock: the host's own permission prompts remain the real barrier, and the guide says so.

### Steps

Each step ends with its tests green and a short report. Steps S7-1 to S7-5 cost nothing.

- [x] **S7-0 — see what a real session does.** Two short Sonnet sessions on 2.6.0 with the two pitches, to confirm the
      table above with a model in the loop. New `docs/audit/28_PRODUCT_PIPELINE_AUDIT.md`. Also try the Stop hook limits
      that the Claude Code documentation gives (read through a summary on 2026-12-25): at most 8 forced continuations in a
      row, counted again from zero after a tool call; no Stop event when the user interrupts or an API error ends the turn.
      *Done when:* each gap is confirmed or struck out, with the transcript line that shows it.
- [x] **S7-1 — stages.** `config/pipeline.yaml`, `agylite/project/pipeline.py`, `agylite pipeline status`; stages from product
      and plan; Design before Foundations; the new Search phase; a validate check for the file.
      *Done when:* a test per product type (nine) shows the right stages, and existing plans are not reordered.
- [x] **S7-2 — start and approvals.** `pipeline start` joins the existing pieces in order (project, product, questions,
      documents, production rules); the guide turns each requested feature into a task with acceptance criteria; `approve`.
      *Done when:* one command takes an empty folder to the first question, and no build task can start before the plan is
      approved.
- [x] **S7-3 — the hook names the next task.** "Continue" sends the task and its skill; `agylite next` and the session start
      show the stage. Look-alike tests: "continue" with no pipeline, a bug report in the middle, a plain question.
      *Done when:* those tests pass and the text stays under the hook's size limit.
- [x] **S7-4 — implementer subagents (K).** `agents/implementer.md`, the loop in the engineering guide, the two-round limit
      kept in the plan so that a new session cannot reset it. The prompt hook ignores subagent reports.
      *Done when:* tests cover pass, fail twice then BLOCKED, a host without subagents, and a report that is not routed.
- [x] **S7-5 — unattended mode (J).** `auto` and `stop`, the Stop hook, the six stop conditions, the handoff.
      *Done when:* there is a test per stop condition; the hook does nothing when no run is active; it works together with
      the Unlazy Stop hook; a crashed run leaves no loop behind.
- [x] **S7-6 — prove it.** Build the two products from one sentence each, on Sonnet, one attended and one unattended. Record
      prompts needed, tasks finished, fix rounds, time and cost in doc 28. This also closes PP5.
      *Done when:* both reach "ready to launch", or what stopped them is fixed and tried once more.
- [x] **S7-7 — close.** `./scripts/validate`, scratch install and upgrade, README, `TRY_AGYLITE.md`,
      `docs/architecture/PRODUCT_PIPELINE.md`, CHANGELOG. Release 2.7.0 on the owner's word.

### Risks

| Risk | What we do |
|---|---|
| Too much process for a small idea | Stages without work are skipped; single requests never start a pipeline |
| The unattended run loops or burns the usage limit | Task and time limits; it stops after two turns without progress |
| A stage is approved without the owner | `approve` needs who and when; the unattended run may not call it |
| Subagents cost more than they give | One per task, two rounds at most; S7-6 records the cost |
| The plan grows too long to read | The hook sends one task, never the whole plan |
| Two Stop hooks disagree (ours and Unlazy's) | S7-5 tests them together |

### Decisions (the owner took all six recommendations, 2026-12-27)

1. **Approvals:** four stops, for scope, plan, look and going live. (Other choice: only plan and going live.)
2. **Implementer subagents:** on for feature tasks in a pipeline, off everywhere else. (Other choice: only when asked.)
3. **Commits in an unattended run:** a local commit per finished task on its own branch, never a push. (Other choice: no
   commits.)
4. **Limits of an unattended run:** 5 tasks or 2 hours, whichever comes first.
5. **Test spending inside Step 7 (S7-0 and S7-6):** Sonnet only, $20 at most in total. At $20 the work stops and asks.
6. **Left out of Step 7:** parallel subagents, automatic deployment, and measuring Cursor, Codex or Antigravity (that is
   G3).

## Paid runs after Step 7 — round 1 (owner 2026-12-25)

Sonnet 5.5 does the work, Opus 5.6 judges (owner 2026-12-27; before: Opus 5.5), three runs per task. Every suite compares no skill, the original skills and
Agylite. One suite at a time, with a report and a yes before the next.

| Order | Suite | Sessions | Estimate | Range | Based on |
|---|---|---|---|---|---|
| 1 | ECC (`eng-ecc`, 6 tasks) | 54 | $8 | $5–12 | 12 Agylite sessions cost $1.08 on 2026-12-22; the other two arms have never run |
| 2 | 3D websites (new suite: one full page, one fix) | 18 | $20 | $14–28 | A guess from the design pages; the suite is not written yet |
| 3 | Design (`design`, 3 pages) | 27 | $20 | $16–28 | The same 27 sessions cost $15.02 in November, plus an Opus judge |
| | **Total** | **99** | **$48** | **$35–68** | Judge cost is not recorded by the harness, so that part is a guess |

- [x] **R1-0 — prepare (free).** DONE 2026-12-27: suite `web-3d` (tasks `lake-page` and `slow-orchard`). Write the 3D suite: a new page with water, fog and bloom, and a slow scene to repair.
      Score: it renders without errors in WebGPU and in WebGL 2, frame time, a fallback without 3D, reduced motion, and a blind
      judge. Record judge cost in the harness. Dry-run all three. Build the candidate bundle once and keep it for the round.
- [x] **R1-1 — ECC.** DONE 2026-12-27, run `20261227T102200Z-eng-ecc`, 54 of 54 sessions, no errors, Agylite 2.7.0.
      **Verdict: inconclusive** (the original skill's gain is within the run-to-run noise); Agylite is behind the original.

      | Task (3 runs each) | No skill | Original | Agylite |
      |---|---|---|---|
      | `codebase-onboarding` | 1.00 | 0.80 | 0.93 |
      | `agentic-engineering` | 0.25 | 1.00 | **0.25** |
      | `backend-patterns` | 0.83 | 1.00 | 1.00 |
      | `click-path-audit` | 0.83 | 1.00 | **0.75** |
      | `ai-regression-testing` | 0.67 | 0.75 | 0.75 |
      | `verification-loop` | 0.75 | 1.00 | 1.00 |
      | All | 0.722 | 0.925 | 0.781 |
      | Agent cost (judge not recorded) | $1.26 | $1.64 | $1.94 |

      Judge: Sonnet 5.5 for the first 11 sessions, Opus 5.6 for the other 43 (owner's correction during the run). Rounds 2
      and 3, judged by Opus only, show the same order: 0.729 / 0.908 / 0.775.
      - **E1, `agentic-engineering`:** in all three runs Agylite changed the code before it added an eval case and never ran
        the evals first. The prompt routes to `engineering/implementation`; `engineering/ai-systems` comes second. Proposed
        fix: a change to an AI step in a project with an evals folder leads with the eval-first skill.
      - **E2, `click-path-audit`:** the bug was found and fixed each time, but the full list of what each store action sets and
        resets was never written. The prompt routes to `engineering/debugging`. Proposed fix: a UI "nothing happens" or
        "audit the buttons" request gets the click-path steps.
      - **E3, `ai-regression-testing`:** Agylite and the original both read the code before running the tests, in all runs. No
        gap between them.
- [x] **R1-1b — DONE 2026-12-27: close E1 and E2 before the 3D suite** (owner 2026-12-27; replaces "no fixes between suites" for this one).
      Two routing rules in `config/routing.yaml`: `ai-behaviour` (leads with `agentic-engineering`) and `dead-control` (leads
      with `click-path-audit`), tested on other wordings and on look-alikes in `tests/routing/test_step6_product.py`. Then
      re-measure the Agylite arm only: 18 sessions, `--arms agylite --reuse-from 20261227T102200Z-eng-ecc`. Target: average
      0.85–0.90 and level with the original.
      **Result:** 18 sessions (`20261227T111225Z-eng-ecc`): 0.906, against 0.925 for the original. E1 closed (0.25 → 0.92).
      E2 was still 0.75 three times: the skill was followed, but its state map never reached the answer. A routing rule can now
      carry `finish`, one line naming what the answer must contain, sent only with that rule's own skill. Inside "Done means"
      it was ignored (`20261227T112148Z`: 2 valid sessions, the third hit the usage limit); on a line of its own it worked
      3 of 3 (`20261227T115440Z`, 1.00).
      Per task now: onboarding 0.93, agentic 0.92, backend 1.00, click-path 1.00, ai-regression 0.83, verification 1.00;
      **average 0.947** against 0.925. This joins two runs, and the fixes were made after seeing these same six tasks, so it
      shows the gaps are closed, not that Agylite beats the original on new tasks. Other wordings are only checked for free
      (routing tests).
- [x] **R1-2 — 3D websites. DONE 2026-12-27, 18 of 18 sessions.** One trial session per arm first; correct the estimate before the full suite.
      **Trial DONE 2026-12-27** (`20261227T115717Z-web-3d`, `lake-page`, one run each; no skill / original / Agylite): browser
      checks 11, 11 and 12 of 12 (the first two keep moving under reduced motion), blind judge 6.5 / 6.23 / 7.0, agent cost
      $0.86 / $0.85 / $1.58, agent time 6 / 6 / 11 min, judge $0.54. One run each, so no conclusion. Seen on Agylite's page:
      "from $85" above a date that costs $80, a reflection brighter than the lantern, few details below the first screen.
      The judge's rubric is Taste's, which Agylite also teaches, so the browser checks are the neutral part.
      Corrected estimate for the other 15 sessions: $12–18 (6 page sessions about $8 with the judge; the 9 repair sessions
      have not been tried, $4–10), about 2 hours. The owner said yes the same day.

      **Full suite, verdict inconclusive** (the original scored below no skill, so there is no gain to retain):

      | 3 runs each | No skill | Original | Agylite |
      |---|---|---|---|
      | `lake-page`, checks (of 12) | 11, 11, 10 | 11, 11, 11 | 12, 12, 12 |
      | `lake-page`, blind judge | 6.5, 6.5, 6.5 | 6.3, 6.41, 6.1 | 7.1, 7.52, 6.6 |
      | `slow-orchard`, checks (of 10) | 10, 9, 10 | 6, 7, 9 | 10, 10, 10 |
      | Agent cost, 6 sessions | $3.30 | $3.01 | $6.48 |
      | Agent time, 6 sessions | 23 min | 24 min | 76 min |

      The last 15 sessions cost $9.49, plus $1.64 for the judge (which scored all three page rounds again).
      Limits: all three no-skill pages sit exactly on the rubric's 6.5 cap for eyebrow labels and hairlines, which are Taste
      rules that Agylite teaches, so the judge's lead is partly the rubric. The judge called a no-skill scene the best 3D
      scene of round 3.
      - **W1, time:** Agylite took 3 times as long. Two of its three repairs took 12 min because the agent waited for headless
        screenshots or measurements of the unrepaired scene; one waited over 9 min for a picture that never came. Proposed
        fix: the 3D guide says to time-box the "before" picture (about 30 s) and go on without it.
      - **W2, scene quality:** reflections (too bright, blurred or dotted) and the boat hull are its weak point in all three
        pages. Proposed fix: a short check in the 3D guide, look at the reflection and the hull up close before finishing.
      - **W3, facts:** one page said "from $85" above a date that costs $80. Proposed fix: compare repeated prices and dates
        once before finishing.
      - **W1–W3 written into the 3D guide 2026-12-27** (owner's yes). Cause of W1: headless Chrome with software rendering and
        `--virtual-time-budget` never finishes on a slow scene (no picture after 30 s; the plain command took 3 s). The guide
        now has that command, a 30-second limit, a close look at lamp, reflection and model, and a check that repeated prices
        agree.
      - **Repair re-tested 2026-12-27** (`20261227T150231Z-web-3d`, 3 Agylite sessions on `slow-orchard`, $0.94): 2.6, 1.9 and
        2.2 min, before 12.2, 1.8 and 12.7 min, so W1 is confirmed. Checks 9, 8 and 10 of 10 (session 2 scored 9 once, on a
        computer that was not quite quiet; 8 twice on a quiet one). W2 and W3 concern the lake page: not re-tested.
        The isolation warning on session 2 is harmless: it listed the names in the run's own folder, read no other skill.
      - **W4, pixel ratio (in the guide 2026-12-27):** session 1 left `setPixelRatio(window.devicePixelRatio)` uncapped, though the guide says 2.
        Fix: "Measure" in `performance-and-fallback.md`, which all
        three sessions read, now ends a speed repair with this check.
      - **W5, heavy shapes (in the guide 2026-12-27):** session 2 kept 40×30 spheres for 2,700 crowns and needs 20.3 ms per frame; the sessions that
        reduced them need 12 ms. Fix: the same place asks for few segments. Free check on a copy
        of session 2's page, only the segments changed: 19 to 9 ms, 8 to 10 of 10 checks, twice each. No new paid sessions.
- [ ] **R1-3 — design.** Checks the shortened Taste skill. The November result (7.66 against 6.61 and 6.52) used a Sonnet
      judge, so the two scores cannot be compared directly.
- [ ] **R1-4 — report.** Ledger rows and a list of gaps with proposed fixes. No fixes between suites.

Runs work with the normal Claude login and then use the plan's limits. A token (`claude setup-token`) gives a cleaner
comparison, because each session gets its own empty home folder.

**Not in round 1, for the final run:** `diagram-archify`, `spec-review` with the one-pass guide, a suite for the Step 6
backend and AI skills (not written yet), O56-5, and any older suite whose skills or routing changed since its last run.
Recommended scope: only those, not every suite again.

## Change history

| Date | Phase | Change |
|---|---|---|
| 2026-10-03 | P0 | Plan created; 28 phases defined (D-004); P0 completed; P1 set as next. Licensing made non-blocking (D-002). |
| 2026-10-03 | P0 | D-005: selective real extraction (actual files copied/adapted into the bundle; no reference-only capabilities). |
| 2026-10-03 | M1 | D-006: dependency closure (selected content pulls in everything it needs). D-007: 8 review milestones. M1 started. |
| 2026-10-03 | P1 | P1 completed: upstream audit, license inventory, security audit, pins (D-008). P2 started. |
| 2026-10-03 | P2 | P2 completed: domain model, extraction rules + per-file matrix, closure 0 open, duplication & runtime matrices. P3 started. |
| 2026-10-03 | P3 | P3 ready for verification: cross-cutting audits, target architecture, D-009…D-022, file-level plan; M1 awaiting user review (Q-1 blocks P6). |
| 2026-10-03 | M1 | Gate passed (D-025). Q-1 → build at install (D-023); Q-3 → NOT VERIFIED where host absent (D-024). M2/P4 started. |
| 2026-10-03 | P4 | P4 completed: `vikhyath` package + CLI (pyproject, Python ≥3.10, PyYAML declared), doctor 52/0 (50 legacy + 2 env), validate 27/0, measured `benchmark --baseline` (121,523 B ≈ 30,380 est. tokens), wrappers kept (§69), 32/32 tests, CI installs the package. Evidence: docs/evidence/P4/run.md. P5 started. |
| 2026-10-03 | P5 | P5 completed: shared rule engine `vikhyath/bundle/rules.py` (matrix regenerated byte-identical), §36 provenance records + validator (2,644 planned records, all valid, hashes = audited blob SHAs), `third_party/licenses.json` + generated `THIRD_PARTY_NOTICES.md` (12 MIT, 2 Apache-2.0), 45/45 tests. P6 started. |
| 2026-10-03 | P6 | P6 completed: `vikhyath bundle fetch/build/verify/list`, gstack template renderer (strong anchors), targeted rewrites with drift detection, hard MCP-config check, closure on transformed output, atomic activation with `previous`, `scripts/install`. Known-good bundle `c98667e034f7`: 2,594 files, 0 errors, Unlazy + UI/UX Pro Max self-tests pass from the bundle; **fresh networked install reproduces the identical bundle id** (153 MB sparse download, 1m54s). D-026 (single-link files), D-027 (render gaps/debts → P13–P17). 60 tests. Evidence: docs/evidence/P6/run.md. P7 started. |
| 2026-10-03 | P7 | Plan audit (user request): header, P3 heading, P4–P6 result sections, chronological history; FILE_LEVEL_PLAN "As built" notes for P5/P6 and D-027 duty in P13–P17; summary/doc 08 counts corrected. |
| 2026-10-03 | P7 | P7 completed: 62 capability cards + rendered L1 CARD.md, `vikhyath/registry` (schema, loader, generator), `registry.yaml` generated into every bundle (rebuilt `c98667e034f7`, valid), `vikhyath registry` CLI; retired `config/capabilities.yaml`, `integrations/*.yaml`, `domain-model.yaml`; priorities → role-named hierarchy + domain defaults (D-028). 79 tests, doctor 45/0, validate 20/0. Evidence: docs/evidence/P7/run.md. **M2 completed; awaiting user review before M3.** |
| 2026-10-04 | M3 | User started M3 ("lets do and finish M3 now"); M2 accepted. P8 started. |
| 2026-10-04 | P8 | P8 completed: routing config v2 + deterministic router + `vikhyath route` (D-029); 19 spec scenarios pass with expected and forbidden sets; p95 0.333 ms; 96 tests, doctor 45/0, validate 20/0. Evidence: docs/evidence/P8/run.md. P9 started. |
| 2026-10-04 | P9 | P9 completed: budgets config, L0–L3 assembly, section loading, per-bundle context index, per-session cache, project identity, `vikhyath bootstrap`/`context` (D-030). All 12 measured scenarios within L1/L2 budgets; second load all hits with 0 bytes read. 114 tests. Evidence: docs/evidence/P9/run.md. P10 started. |
| 2026-10-04 | P10 | P10 completed: compact project state, plan index, reconciliation into the one plan, §55 impact, §25 transitions, §53 questions, decision memory, 9 doc templates, CLI (D-031). Google Maps scenario lands in the booking phase with no new file; state read ≪ docs. 130 tests. Evidence: docs/evidence/P10/run.md. P11 started. |
| 2026-10-04 | P11 | P11 completed: path guard, per-project locks, atomic writes wired into context and project state (D-032). Doc 14 tests pass: 0 cross-project opens over six interleaved turns, no lost updates, no partial files, per-project cache keys. 141 tests. Evidence: docs/evidence/P11/run.md. P18 started. |
| 2026-10-04 | P18 | P18 completed: event envelope, redaction, per-project JSONL log, lifecycle emission, CEL-subset Beacon rule engine with correlation (77 rules, 535/535 embedded tests), `vikhyath events` (D-033). 160 tests. Evidence: docs/evidence/P18/run.md. **M3 completed; awaiting user review before M4.** |
| 2026-10-05 | A-1 | Amendment A-1 (user specification update; "You can continue"): audit first (doc 22), then implemented. Appllama `dd5caae` pinned as 15th upstream, APPLLAMA_STATUS = MERGED (3 files + LICENSE into design/frontend + design/motion; appllama-usage, MCP, simulator loop, duplicates excluded) — D-034. Local test-first verification: `config/verification.yaml`, `vikhyath/verify/policy.py`, `testing/browser-exception` DISABLED_BY_POLICY, `testing/local-verification`, `testing/evidence`, 15 browser/visual upstream files excluded, router `browser: disabled\|exception-requested`, state verification block + per-project exception log, `BROWSER_EXCEPTION_REQUESTED`, validate policy checks — D-035, D-036 (D-020 superseded). Every phase re-evaluated ("Amendment A-1 — phase reconciliation"). 165 tests, validate 23/0, doctor 45/0; known-good bundle `cb0635dbf824` (2,583 files, 0 errors). Evidence: docs/evidence/D034-D036/run.md. |
| 2026-10-10 | M4 | User started M4 ("yes start m4"); M3 and A-1 accepted. Branch `feat/v2-os-transformation` fast-forwarded to `main` (A-1). P12 started. |
| 2026-10-10 | P12 | P12 completed: Graphify runtime wrapper + `vikhyath runtime`/`codebase`, affected files + related tests within the 12-file code surface, §74 structural fallback, router `impact` step (schema v3), doctor runtime check, codebase entry skill; `graphify/serve.py` preserved (D-037). 184 tests, doctor 47/0, validate 23/0; known-good bundle `68fcabbc8e1b`. Evidence: docs/evidence/P12/run.md. P13 next. |
| 2026-10-10 | P13 | P13 completed: lifecycle config + route lifecycle, domain adaptation transform clears all D-027 debts, Unlazy gates + central Stop hook, thin entry skills/agents, workflows/ retired (D-038). 194 tests; bundle `2d1356913230`. Evidence: docs/evidence/P13/run.md. P14 next. |
| 2026-10-10 | P14 | P14 completed: UI/UX Pro Max runtime + `vikhyath design search|system|check`, design-token limits, design entry skill, design files covered by the policy transform (D-039). 199 tests; bundle `495f026f381e`. Evidence: docs/evidence/P14/run.md. P15 next. |
| 2026-10-10 | P15 | P15 completed: `vikhyath verify`/`test` — project command detection, impact-based selection, run + rerun + diagnosis, evidence JSON + state + events, exception records only (D-040). 209 tests. Evidence: docs/evidence/P15/run.md. **M4 completed; awaiting user review before M5.** |
| 2026-10-10 | M5 | User started M5 ("start with the next milestone, which is 5"); M4 accepted. |
| 2026-10-10 | P16 | P16 completed: shared venv helper, BeyondSEO runtime + `vikhyath seo run|evidence|authorize`, evidence labels over capture quality, live-site authorization gate (D-041). Upstream suite core-only 340 passed / 9 browser-only failures. Evidence: docs/evidence/P16/run.md. |
| 2026-10-10 | P17 | P17 completed: Brag media runtime (`vikhyath media plan|music-cues`), brag-slim default, scenario H media-only. 218 tests. Evidence: docs/evidence/P17/run.md. **M5 completed; awaiting user review before M6.** |
| 2026-10-11 | M6 | User started M6 ("m6 we go bro"); M5 accepted (live SEO crawl blocked by this machine's DNS; success path checked offline). |
| 2026-10-11 | P19–P22 | Host adapters completed: one entry-skill set, generated manifests, SessionStart-only Claude hook, launcher, Cursor/Antigravity user-level install, §34 status with recorded host runs (D-042). 228 tests. Evidence: docs/evidence/P19-P22/run.md. **M6 completed; awaiting user review before M7.** |
| 2026-10-11 | P23 (plan) | User approved the **Agent Office** dashboard design (pixel office, one agent per capability, live states) from mockup v2; FILE_LEVEL_PLAN P23 rewritten with files, state machine, API and constraints (D-043); mockup saved as `docs/design/agent-office-mockup.html`; "Resume here" section added. |
| 2026-10-11 | Name | User chose the product name **Agylite** (D-044); rename scheduled in P26. |
| 2026-10-11 | P23 | P23 completed: Agent Office dashboard (live states from events, loopback-only, read-only, idle exit, demo replay). 236 tests. Evidence: docs/evidence/P23/run.md. P24 next. |
| 2026-10-11 | P24 | P24 completed: `vikhyath update|rollback|gc` with dangling-reference check, atomic switch, per-bundle evidence (D-045). 242 tests. Evidence: docs/evidence/P24/run.md. P25 next. |
| 2026-10-11 | P25 | P25 completed: OLD vs NEW benchmark (83% fewer est. tokens over 22 spec tasks; 31.8k → 0.9k per turn; routing 22/22), host/supply-chain doctor checks with redaction, absolute-import closure (D-046). 245 tests; bundle `a6c52114bc4d`. Evidence: docs/evidence/P25/run.md. P26 next. |
| 2026-10-11 | P26 | P26 completed: Agylite rename with compatibility aliases (D-044), 17 architecture docs, migration guide, README/CLAUDE/AGENTS/CONTRIBUTING/CHANGELOG rewritten, VERSION 2.0.0. 245 tests. P27 next. |
| 2026-10-11 | P27 | P27 completed: end-to-end offline integration test, checklist closed, final report (246 tests). **M7 completed; v2 transformation complete on the branch; awaiting user review and release go-ahead.** |
| 2026-10-11 | Release | Merged to `main`, tagged and pushed `v2.0.0` (user go-ahead). |
| 2026-10-11 | P28 | P28 added on request and completed: automatic upstream tracking — daily check, weekly/monthly apply of new commits only through every check, CI pull request, optional Mac job (D-047). 251 tests. |
| 2026-10-11 | Trial | First hands-on trial (docs/TRY_AGYLITE.md) passed; its gaps fixed in v2.1.2: product routing by interface/exposure, phase roll-up + `last_task`, session-tagged and task events, enforced BLOCKING questions, empty template P1, `.agylite/` not a code change. 257 tests. |
| 2026-10-11 | Trial 2 | Second hands-on trial on v2.1.2 passed with no failures (route high, question gate, T-1.1, phase roll-up, session-tagged events, test-first). Polish in v2.1.3: same-status changes are no-ops; readable `events list`. 259 tests. |
| 2026-10-22 | Parity Phases 0–4 | MP1 critical fixes (F1–F15, incl. auto-route on every prompt), MP2 quality benchmark (Tier 0 + Tier 1 harness, parity ledger; Tier 1 baselines eng-ponytail and eng-addy INCONCLUSIVE at n = 1, the rest not run), Plan B (whole skills, `skill load`, skill catalog) and MP3 (Pocock upstream, Ponytail lite ruleset in L0, ponytail-review first, Unlazy on every multi-step change, sources_priority everywhere). 357 tests; Tier 0 PASS. Merged to `main` on the owner's request. Next: MP4. Details: IMPLEMENTATION_LOG.md. |
| 2026-11-02 | Owner plan Step 6 | Backend and AI-systems coverage check; the gaps (system design, microservices, load balancing, scaling, queues, background jobs, WebSockets, RAG, vector DB, RLM; "file tooling" to be clarified) added as Step 6, after the new-upstream steps and the category view. |
| 2026-11-10 | Step 4b audit | Astryx, Caldo and EGM staged, pinned, scanned and audited (D-052, `docs/audit/24_ASTRYX_CALDO_EGM_AUDIT.md`); nothing bundled. Step 4b added after Step 4; Step 6's audit doc renumbered to 25. |
| 2026-11-10 | Step 4b plan | Detailed Step 4b section written (owner: everything explained so later sessions can use and learn from it): agents and subagents (9 EGM reviewers, synthesizer merge, resolve gate, re-check loop with decision log, drift check, host subagent flag), capabilities, the four-upstream design split, files, tests, paid-suite plan, risks. Order: Step 3 → Step 4 + 4b in one rebuild → Step 5. |
| 2026-11-10 | Step 3 part 1 | Measurement fixes C1-1, C3-2, C3-1, C3-7, C1-9 done (launcher pin + engine check, skill-source deny rules + trace scan, inspector report.json, skill-not-used and asked-instead-of-acting counts); replay on 288 Phase 9 traces flags exactly the 15 known archify leaks. Open: temporary HOME needs an owner token. Next: part 2, the hook size. |
| 2026-11-10 | Step 3 part 1 decision | Owner chose a temporary HOME per session for full isolation (owner runs `claude setup-token` once; harness change before the re-measurement). Part 1 closed; resume at part 2 (hook size). |
| 2026-11-15 | Skill quality Phase 6 | Upgrade closed: every check green, scratch bundle 983bee4b2e54 reproduces (ID unchanged, live bundle untouched), CHANGELOG "Unreleased", Step 5 dry run repeated (180 sessions, estimate unchanged ≈ $143). Open: version bump, YouTube hook/title routing. Next: Step 5 on owner approval. |
| 2026-11-15 | After Phase 6 | Owner: Step 5 estimate approved, run not started (owner's word needed); no version bump yet; YouTube own-video routing fixed (`research-video` unless, 2 scenarios); hook size checked on the 20 Step 5 prompts with the candidate bundle: the finish line changes delivery for 0, closest 9,522 / 9,600. |
| 2026-11-15 | Step 5 prep | Static-page briefs route as design only (rule `static-page-brief`, new rule key `only_domains`); the hook carries the landing-conversion finish line next to a rule-scoped partner skill. 4 scenarios, 1 test; bundle ID unchanged. Step 5 still not started (owner's word needed). |
| 2026-11-15 | Plan | Gap check (30 product requests routed, bundle searched): Steps 5b (release), 5c (questions and chat are not work) and 7 (product pipeline for new projects) added; Step 6 widened with infrastructure/deploy, database design, email, i18n and the misroutes found. |
| 2026-11-15 | Research | Six open-source frameworks read and compared with Agylite (`docs/research/open-source-frameworks-vs-agylite.md`): 15 gaps, proposals A–L, waiting for the owner's approval. |
| 2026-11-15 | Plan | Owner approved all research proposals A–L. Gap programme added: G1 (5c + A–D) before the Step 5 paid run, G2 (E, F) after the release, G and H inside Step 6, J and K inside Step 7, G3 (I, L) before the second release. ▶ Next: G1. |
| 2026-11-15 | G1 | Built: Step 5c (questions and chat are not work), `agylite next`, small-change path, `agylite handoff`, announce line. All checks green; bundle ID unchanged; Step 5 dry run still 180 sessions; hook +57 characters, closest prompt 9,579 / 9,600. ▶ Next: Step 5 on the owner's word. |
| 2026-11-27 | Plan | Owner request: plans for new products must carry the security, privacy, reliability, cost and launch rules of their product type. "Security profiles" widened into **Production profiles (PP0–PP6)**, D-054. PP0 done: owner's playbook stored (`docs/research/production/security-privacy-playbook.md`); 103-item checklist and web research compared (`docs/research/production/production-readiness-gaps.md`: 31 items the playbook lacked, type-specific gaps for e-commerce, marketplaces, mobile, static sites, APIs and AI, dated legal facts). Step 6 legal/cost/app-store/runbook gaps moved into the catalogue; Step 7 takes stages and skips from the stored product type. ▶ Next: PP1 after Step 5b, or earlier on the owner's word. |
| 2026-12-02 | Release | Step 5b: v2.2.0 published (tag, bundle 983bee4b2e54, scratch install doctor 63/0, validate 24/24). S5-5 fixed (task-notification prompts not routed), S5-3/S5-4 recorded. Paid runs from now on: agent Sonnet 5.5, judge Opus 5.5 (owner). ▶ Next: PP1 requirement catalogue. |
| 2026-12-02 | PP1 | Requirement catalogue: `config/production/{profiles,requirements}.yaml` (479 rules, 49 modules, matrix for 9 types), `agylite/production/catalogue.py` (load, validate, select, pages), 49 generated module pages in `config/production/rules/` (written by `agylite registry cards`), validate check `production-catalogue`, `tests/test_production_catalogue.py` (18 tests: real file, A §3–6/§11 and B 1–103 coverage, OWASP Top 10/API/LLM refs, broken fixtures, selection). ▶ Next: PP2. |
| 2026-12-02 | Release | SP single plugin (D-055) done and published as v2.2.1 (bundle ff771c6004f8): the plugin sets up its own engine; gstack /qa and browse install inside `~/.agylite/runtimes/gstack`; one install command; doctor warns about a separate gstack install. ▶ Next: PP1 requirement catalogue. |
| 2026-12-02 | PP2 | Product detector and intake: `agylite/production/detect.py` (request words + repository markers → type, also, facets, markets, confidence, evidence, unknown; offline), state `product` + `agylite product detect/set/show` + session line, intake (`product` BLOCKING question with best guess, 6 type questions, the catalogue's 12 decision rules as questions answered through `agylite decide add`), `tests/test_production_detect.py` (22 tests, 43 pitches). ▶ Next: PP3. |
| 2026-12-02 | PP3 | Plan and documents from the profile: `agylite production plan [--write|--refresh]` writes the gap register (`docs/PRODUCTION_READINESS.md`), SECURITY.md rules by section, PRD/TRD non-functional rows and `docs/LEGAL_AND_POLICIES.md`, each inside `agylite:production` markers, and one `[production]` task row per production phase in the living plan; refresh keeps Status, Where and Note and marks rows that no longer apply N/A. `agylite production rules`. CORE-20 and ABUSE-06 corrected. 12 tests with golden files for four products. ▶ Next: PP4. |
| 2026-12-02 | PP4 | Capability `engineering/production-readiness` (guide + 49 rule pages in `references/`), routing (`production-readiness`, `new-product-production`; 15 scenarios), hook product line, `agylite production status` launch gate, gate step in `agylite-production`, release and security-test finish lines; risk-acceptance lines now survive `--refresh`. ▶ Next: PP6. |
| 2026-12-02 | PP6 | Close: `docs/architecture/PRODUCTION_PROFILES.md` + architecture link, README and TRY_AGYLITE paragraphs, CHANGELOG "Unreleased"; scratch bundle still ff771c6004f8 (0 errors); all free checks green; no paid run. ▶ Next: Hallmark audit, then G2. |
| 2026-12-22 | O56 (plan) | Opus 5.6 phase added from the owner's guide (D-056): rules live in `CLAUDE.md` (O56-0 done); O56-1 to O56-5 planned before the Hallmark audit. ▶ Next: O56-1. |
| 2026-12-22 | O57 (plan) | Context diet phase added (D-057): audit done (O57-0), `CLAUDE.md` route conflict fixed; main cost is large lead skills (up to ≈ 10,300 tokens) and misroutes. O57-3 waits for the owner. ▶ Next: O56-1, then O57-1. |
| 2026-12-22 | O56-1, O57-1 | Host text, pastes, "don't do anything" and "explain …" no longer load a skill; five routing fixes; replayed skill text −51% on 39 local prompts. O57-3 approved by the owner. Reaches installed copies with the next release. ▶ Next: O57-2. |
| 2026-12-22 | O57-2b (plan) | New step (D-058): the script sends the skill when the match is clear; when unsure it sends 3–5 candidates and Claude opens one or none. Security, release and browser checks stay with the script. ▶ Next: O57-2, then O57-2b. |
| 2026-12-22 | O57-2, O57-2b | Small visual edits lead with a ≈ 900-token polish skill; when no rule matches, the agent chooses from a list of at most 200 tokens or uses none. Unseen test prompts −17% skill text. Found: `bin/agylite validate` checks the installed engine; use `scripts/validate`. ▶ Next: O57-3. |
| 2026-12-22 | O57-3 | Taste, gstack ship, Cloudflare security-audit, Archify and BeyondSEO ship as a core (≈ 1,500–2,000 tokens in the hook) plus word-for-word section files (D-059). Small live check on Haiku and Sonnet: same planted bugs found, landing pages comparable. Two security phrasings now route. Reaches installed copies with the next release. ▶ Next: O57-4 (show the deny list to the owner first). |
| 2026-12-22 | O57-4, O57-5 | Five block rules in the owner's personal Claude settings. `./scripts/validate` is the one check command: the suite went from 130 s to about 25 s (YAML parsed once per process, one process per test file, four at a time) and CI runs it once. The size test passes alone; its cause was a leaked `AGYLITE_HOME`. ▶ Next: `/doctor prompt-audit` (owner types it), then O57-6. |
| 2026-12-22 | O57-5 done | Prompt audit applied: one wording for what the prompt hook sends in `CLAUDE.md`, `AGENTS.md`, the routing skill and the startup text; the effort line removed from `CLAUDE.md`. ▶ Next: O57-6. |
| 2026-12-22 | O57-6 | Free part: the token report shows skill text per prompt (hook + named files); `skill_text` budget and a test that fails on growth. Median 2,414 → 1,802 tokens, largest 11,545 → 4,541; 27 of 105 scenarios still over 2,500. The five open prompt-audit findings are decided. No paid run. |
| 2026-12-22 | O56-2, O56-3, O56-4 done | Testing cap in the startup text; one fresh review (two rounds at most) for work people see; a vague follow-up names its changes first; four prompt templates; "ready for a PR" requests get the verification loop. ▶ Next: the paid runs (O57-6 with O56-5), `security` and `eng-ecc` first. |
| 2026-12-22 | O57-6 stage 1 | 30 paid sessions, 2.2.1 against the new version: scores held on 3 of 5 tasks, one up (`verification-loop`), one down by a single false alarm (`api-review`); cost -18%, tokens -17%, time -15%. ▶ Next: stage 2 (`design`, 18 sessions, about $23) on the owner's word, after the judge change. |
| 2026-12-23 | O57-6 stage 2, fixes | 18 paid design sessions: app pages held, the website lost a point (no pictures, 3 of 3). Fixed in the Taste core, with the regression-check rule, the security list, the test prompt and the timing bug. ▶ Next: page 5 again (3 sessions) on the owner's word, before a release. |
| 2026-12-23 | Release 2.3.0 published | On main with tag `v2.3.0` (fe2fc42); CI green. Plugin-only install into an empty HOME: v2.3.0, bundle fd4526d2248f, doctor 63/0, no `~/.claude/skills`; validate 25/25 through the engine. Open: `agylite validate` started through the plugin's launcher fails one size test (`test_p25`, startup text 10,055 bytes against 10,000), because the launcher adds its own path to that text (9,916 without it). Nothing else is affected. ▶ Next: make that test ignore `AGYLITE_CLI`, or trim the text, for 2.3.1. |
| 2026-12-23 | Release 2.3.1 | The startup text names the engine's short path (home as `~`) and drops empty phase and plan lines: 9,975 bytes with the launcher's path, limit 10,000. The size test now includes that path. Tested before the push: fresh install and upgrade from 2.3.0, both doctor 63/0 and validate 25/25 through the launcher. |
| 2026-12-23 | Hallmark audit | Pinned `04977e1` (2.0.0, MIT), hashed, scanned and compared with the design skills. Recommendation: do not bundle; possible free follow-up: inspect pages at 1920 px. ▶ Next: the owner's decision (doc 25 §4) |
| 2026-12-23 | Hallmark closed | Not added (D-060). 12 landing pages inspected at 1920 px: one small real fault, one false alarm, so no new rule. ▶ Next: G2 on the owner's word |
| 2026-12-23 | G2 E, `agylite diagnose` | Reads one session from the event log and lists what went wrong with a next step; joins the host's session id with Agylite's `s-…` ids by time, so old logs work. 14 tests; run over all 612 sessions logged on the owner's computer without a crash. ▶ Next: the project pitfalls file |
| 2026-12-23 | G2 E, `agylite pitfalls` | Mistakes to avoid in a project, one line each (200 characters); session start shows the newest, up to 600 characters. Only the agent or the user records one. The startup text names the command and was trimmed to fit: 9,989 of 10,000 bytes. ▶ Next: G2 F on the owner's word |
| 2026-12-23 | G2 F, hidden-instruction check | `research read` and `agylite plan` text checked with Beacon's rules; warns, quotes, never blocks. False alarms: 5 of 1,332 bundled and project documents, all writing about prompts or injection. Real pages: Python docs and Docusaurus silent, Wikipedia's prompt-injection article warned. G2 is done, unreleased. ▶ Next: category view on the owner's word |
| 2026-12-23 | Category view | `agylite skills list [area]`: 83 capabilities in 9 areas, 276 installed skills, each with its default lead (the router's own choice). 25 have no skill: 18 use guide files, 7 are done by a command. It shows what exists, so a topic with no capability (for example load balancing) does not appear: Step 6's list covers those. ▶ Next: Step 6 on the owner's word |
| 2026-12-23 | Release 2.4.0 | `diagnose`, `pitfalls`, `skills list`, the hidden-instruction check, Step 6 group 1 and the gstack header fix (bundle 796f10170c60). Tested before the push: fresh install and upgrade from 2.3.1, both doctor 63/0 and validate 25/25. Rollback: tag `v2.3.1`. Owner 2026-12-23: finish all of Step 6 without stopping between groups. ▶ Next: Step 6 group 2 (AI systems) |
| 2026-12-23 | Step 6 groups 2 and 3 | Four upstreams, eight capabilities, 26 owner routes with look-alike tests, transform version 17. All misroutes listed for Step 6 are fixed. Open: no skill for analytics, privacy pages, cloud cost or runbooks; "file tooling" was never explained, so skipped. ▶ Next: G and H |
| 2026-12-23 | Step 6 G and H, Step 6 done | `.agylite/skills/` with `routes.yaml` (plain phrases only), checked by `agylite validate`; `agylite conventions learn` counts how the code is written and the hook sends it once per session with a code change (D-063). Not measured with a model yet: that is part of the Final run. ▶ Next: Step 7, design with the owner first; a release of Step 6 needs the owner's word |
| 2026-12-24 | Release 2.5.0 | Step 6 groups 2 and 3, project skills and conventions, five new guides (analytics, privacy, cloud cost, incidents, files), eight large skills split into cores, `agylite skills approve`, README counts with a guard test (D-064; bundle 3be0a632c6b2). Tested before the push: fresh install and upgrade from 2.4.0, both doctor 63/0 and validate 25/25. Small build test of the five guides: doc 26 §10; cloud-cost showed no gain, and its last change was not tried. Rollback: tag `v2.4.0`. ▶ Next: Step 7, design with the owner first; the Final run (paid) needs the owner's word and a token |
| 2026-12-25 | 3D (plan) | Owner request: 3D websites with 18 rendering techniques (noise, PBR maps, soft shadows, subsurface scattering, planar reflection, water and caustics, fog, bloom, ACES, grading, instancing, particles). 3D-0 audit done: no 3D capability today, three of six test prompts load nothing. 3D-1 to 3D-5 planned, D-065 proposed. Nothing built. ▶ Next: 3D-1 on the owner's word, then Step 7 |
| 2026-12-25 | 3D-1 | D-065 accepted. CloudAI-X/threejs-skills pinned at `9dd1234` (MIT, 32nd upstream); 13 of 18 skills bundled for `design/three-d` (98th capability, not routed yet), transforms 19, doc 27. ▶ Next: 3D-2 (the guide) on the owner's word |
| 2026-12-25 | 3D-2 | `design/three-d` guide and five recipe files for the 18 techniques; every sample runs on three.js 0.188.0 with WebGPU and WebGL 2 (new `tools/three-d/check-samples.mjs`); still not routed. Findings in doc 27 §5. ▶ Next: 3D-3 (routes). |
| 2026-12-25 | 3D-3 | Rules `three-d` and `three-d-page`; Taste + the 3D guide load together on a new 3D page (`skill_overlaps`, listed before Elaya's pair); one line in the Taste core; bundle transforms v20; `skill_path_problems` accepts house guides. Doc 27 §6. ▶ Next: 3D-4 (proof page). |
| 2026-12-25 | 3D-4 | Proof page `tools/three-d/harbour` (night harbour, 21 switches for the 18 techniques) and its check `tools/three-d/check-page.mjs`. All switches change the picture on WebGPU and WebGL 2; no console messages; complete without 3D. It found errors in our own guide (resizing a live shadow map, passes left in memory, god rays, reflections), now corrected. Doc 27 §7. ▶ Next: 3D-5. |
| 2026-12-25 | 3D-5 | Closed: README names 3D websites; scratch install from main in its own home folder: bundle 948ed56f4029 built and intact, doctor 63/0, 3D requests load the guide there; validate 25/25, 689 tests. The first install attempt stopped on a brief network failure while fetching Graphify; running it again finished it. Doc 27 §8. ▶ Next: release 2.6.0 when the owner says so, then Step 7. |
| 2026-12-25 | Release 2.6.0 | The 3D websites phase, and a fix for installing on an unsteady connection: `agylite bundle fetch` tries each download up to three times, then shows git's own message (bundle 948ed56f4029). Tested before the push: fresh install and upgrade from 2.5.0, both doctor green, bundle intact, 3D guide sent by the hook; validate 25/25. Rollback: tag `v2.5.0`. ▶ Next: Step 7, design with the owner first; the owner measures one phone; the Final run (paid) needs the owner's word and a token |
| 2026-12-25 | Plan | Step 7 designed after a free check of 2.6.0 in two scratch projects (stages, approvals, implementer subagents, unattended mode; S7-0 to S7-7), proposed as D-066. Owner: the paid ECC, 3D and design runs come after Step 7 (round 1, about $48). "What is left, in order" added. Nothing built. ▶ Next: the owner approves Step 7 |
| 2026-12-27 | S7 | Owner approved Step 7 with all six recommendations (D-066). S7-0 to S7-5 built: stages, start and approvals, the hook that names the next task, the implementer agent, the unattended mode with a Stop hook. Doc 28 records what 2.6.0 did and what the test builds changed. |
| 2026-12-27 | S7-6, S7-7 | Both products reached "ready to launch" from one sentence (CLI 8 messages, $0.96; web app 9 messages, 15 tasks, $4.91; about $9 of $20 in all). Fixed on the way: a rules task cannot close with unanswered rules, the owner is told about the subagents, one security review of the whole product in hardening. Limits in doc 28 §3. PP5 closed. ▶ Next: the owner's yes to release 2.7.0, then paid round 1 |
| 2026-12-27 | Release 2.7.0 | Step 7, and an installer fix found by the upgrade test: `rsync --checksum`, because a version bump keeps a file's size (bundle 948ed56f4029, unchanged). Tested before the push: fresh install and upgrade from 2.6.0, both doctor 63/0; validate 26/26. ▶ Next: paid round 1 (section "Paid runs after Step 7"), on the owner's word |
| 2026-12-27 | R1-1 (ECC) | 54 paid sessions: 0.722 no skill, 0.925 original, 0.781 Agylite, inconclusive; agent cost $4.83, judge not recorded. Gaps E1 and E2 are routing, fixed after the round (R1-4). ▶ Next: write the 3D suite (free), then the owner's yes for it |
| 2026-12-27 | R1-0, R1-1b | E1 and E2 closed by two routing rules and a rule-level `finish` line: Agylite 0.947 against 0.925 (two runs joined, same tasks as the fixes). Suite `web-3d` written with a browser instrument; judge cost is now recorded |
| 2026-12-27 | R1-2 trial | 3 sessions, $3.84 with the judge: checks 11 / 11 / 12 of 12, judge 6.5 / 6.23 / 7.0. Verdict rule fixed for an original that scores below no skill. |
| 2026-12-27 | R1-2 (3D websites) | 18 of 18 sessions, inconclusive: checks 0.928 no skill, 0.825 original, 1.0 Agylite; judge 6.5 / 6.27 / 7.07; Agylite twice the cost and 3 times the time. Gaps W1–W3. ▶ Next: the owner's choice, fix W1–W3 or the design suite |
| 2026-12-27 | R1-2 (repair re-test) | 3 Agylite sessions, $0.94: about 2 min each (two took 12 before); checks 9, 8, 10 of 10 after free re-measurements. W1 confirmed; W4 and W5 added to the 3D guide |
| 2026-12-30 | Owner's UI rules (D-067) | Hierarchy, 8px grid, four font sizes, layered glass and ambient light hold for every UI: in the Taste core, the design hook line, `agylite design rules` and as FAILs in `agylite design check`. TRANSFORM_VERSION 21, so a new bundle id. Released in 2.8.0. The design suite (R1-3) was started on the old rules: rerun its finished Agylite sessions on the new bundle before comparing. |
| 2026-12-30 | Release 2.8.0 | The owner's UI rules (D-067) and the routing and 3D fixes since 2.7.0 (bundle 745455838723). Tested before the push: fresh install and upgrade from 2.7.0, both doctor 63/0; 745 tests; validate 26/26. Rollback: tag v2.7.0. ▶ Next: paid round 1, design suite (R1-3), on the owner's word |
