# Production profiles

A user describes a product ("an online store for my handmade candles, India only, COD and UPI") and asks for the plan.
Agylite works out what kind of product it is, picks every security, privacy, reliability, cost and launch rule that
kind of product needs, writes them into the project's plan and documents with a phase and a test each, and refuses
to call the product ready to launch while a blocker rule is open. Everything is deterministic and offline: no model
call decides which rules apply, and Agylite runs no scanners itself.

```
pitch + repository ──► detect ──► product (state.yaml) ──► select ──► rules ──► plan --write ──► docs + plan rows
                       (PP2)      type · also · facets ·    (PP1)    catalogue    (PP3)          register: Status,
                                  markets · unknown                                              Where, Note
                                                                                     │
                                                         production status ◄─────────┘  gate (PP4): blockers open?
```

## Product: type, facets, markets

`config/production/profiles.yaml` defines the vocabulary.

| Field | Values |
|---|---|
| `type` (one base type) | `static-site`, `content-site`, `web-app`, `ecommerce`, `marketplace`, `mobile-app`, `api-service`, `cli-or-library`, `browser-extension` |
| `also` | other types it is too (a web app with Android and iOS apps) |
| `facets` | `accounts`, `payments-one-time`, `subscriptions`, `admin`, `ugc`, `uploads`, `ai`, `rag`, `oauth-integrations`, `realtime`, `email-sending`, `children`, `regulated`, `video-publishing`, `b2b`, `location`, `offline`, `public-api` |
| `markets` | `IN`, `EU`, `UK`, `US`, `global` (counts as every market) |

`agylite/production/detect.py` `classify(request, root)` reads the request words and repository markers (payment
SDKs in `package.json`, `pubspec.yaml`, `android/`, `*.xcodeproj`, a `manifest.json` with `manifest_version`, OpenAPI
files…). The longest phrase wins, so "app store" is not a shop; `not_words` drop traps such as "store my notes".
What it cannot tell goes in `unknown`; for a new project (or a stored product with open fields) the intake asks it
as a BLOCKING question with the best guess first, and the catalogue's decision rules become questions answered with
`agylite decide add`.

Commands: `agylite product detect "<pitch>"` (never overwrites a product the user set), `agylite product set --type …
--facet … --market …`, `agylite product show`. The product is stored in `.agylite/state.yaml` under `product` and
shown on one line at session start.

## Catalogue

`config/production/requirements.yaml` is the one source of truth: 479 rules in 49 modules. Each rule has an `id`
(`<MODULE>-<nn>`), `title`, `rule`, `test` (how it is proved), `phase`, `blocker`, optional `types` / `facets` /
`markets`, `refs` (ASVS, MASVS, OWASP Top 10, API and LLM ids), `sources`, and for dated or legal facts `confirm` with
a `checked` date.

The module matrix in `profiles.yaml` says, per type, whether a module applies always (●), with one of its facets (○),
only for rules naming the type (◐), for one of its markets (M), or not at all (–, with the reason and the event that
makes it worth checking again). `catalogue.select(product)` returns the rules and the not-applicable modules.

Agent-facing pages are generated, one per module, into
`capabilities/engineering/production-readiness/references/<MODULE>.md` by `agylite registry cards`. `agylite
validate` (check `production-catalogue`) fails on duplicate ids, missing tests, phases or sources, unknown
vocabulary, a matrix cell with no rule, or a stale page, and warns when a `checked` date is older than 183 days.

Phases (`profiles.yaml` `phases`): design, prep, foundations, accounts, payments, core, integrations, admin,
hardening, store release (mobile only), launch, after launch. A static site gets no accounts or payments phase.

## Generation

`agylite production plan` previews; `--write` (or `--refresh`, the same) writes, in `agylite/production/plan.py`:

| Where | What |
|---|---|
| `docs/PRODUCTION_READINESS.md` | gap register (`ID · Requirement · Status · Where · Phase · Blocker · Test · Note`), not-applicable modules, the gate table per phase, open decisions, the risk-acceptance table |
| `docs/SECURITY.md` | threats for this type and the rules by section |
| `docs/PRD.md`, `docs/TRD.md` | non-functional rows: markets and laws, privacy, accessibility, performance, availability and recovery, cost caps |
| `docs/LEGAL_AND_POLICIES.md` | pages to publish per type and market, what each must contain, "not legal advice, confirm" |
| `docs/IMPLEMENTATION_PLAN.md` | one `[production] <phase> rules:` task per production phase, in the user's phase of that name or a new `Production: <phase>` phase |

Each document's text lives between `<!-- agylite:production:start -->` and `end`; text outside the markers is never
touched. A refresh keeps every row's Status, Where and Note and every risk-acceptance line. A rule that stops
applying is marked `N/A` ("not applicable (product changed on <date>)"), never deleted, and returns to `MISSING` if
it applies again. `agylite project init --docs` writes the blocks when a product is stored.

## Gate

`agylite production status` reads the register and lists the open blocker rows per phase; it exits 1 while any is
open. A blocker is closed when its Status is `DONE` (its test passed) or `N/A`, or when the risk-acceptance table has
a line for it with reason, compensating control, owner and an unexpired ISO expiry date. A Status of `ACCEPTED`
without that line does not close it.

The gate is used by:

- the `engineering/production-readiness` capability (`GUIDE.md`): read the product, run the plan, fill the register
  as work lands, never mark a row DONE without its test;
- the `agylite-production` entry skill: an open blocker means NOT READY;
- the finish lines of `engineering/release` and `testing/security` (security tests are picked by row from the TEST,
  ATK, PT and QUICK modules and name their row id).

`agylite verify` is unchanged: rows name the project's own tools (Gitleaks, Semgrep, Trivy, ZAP, MobSF…).

## Routing

Rule `production-readiness` in `config/routing.yaml` sends readiness and launch requests ("is it production ready",
"pre-launch checklist", "go live", "make the plan", "plan my store"), and policy, cloud-cost, store-release and
incident requests, to the capability. Rule `new-product-production` adds it to new products with users, money or
accounts; a plain website or CLI stays lean. The prompt hook sends one product line and the next command, never the
catalogue. Scenarios: `tests/routing/scenarios.yaml` (`pp4-*`).

## Tests

`tests/test_production_catalogue.py` (catalogue checks and source coverage), `tests/test_production_detect.py` (43
pitches, repository markers, intake), `tests/test_production_plan.py` (golden summaries for four products in
`tests/fixtures/production/`, regenerate with `UPDATE_GOLDEN=1`; refresh stability; the gate; the hook line).

Sources: the owner's playbook (`docs/research/production/security-privacy-playbook.md`) and the gap research
(`docs/research/production/production-readiness-gaps.md`). Decision D-054.
