# Archify (core)

Create checked standalone HTML: a native diagram, or a one-page explainer that answers a question. The full text is in the
section files at the end.

Run `agylite diagram <command> …` from your working directory. Unless the user names another place, give each new request
its own folder `.archify/<type>-<slug>-<YYYYMMDD-HHMMSS>/` there: `candidate.json` (with `meta.output` relative to the
working directory) and `<slug>.html`; reuse it for repairs.

## Choose the artifact

- Draw or visualize a system, flow, schema or history: a native diagram, steps below.
- The user asks for the answer **as a page** (one page, an explainer, something to share): `explainer`. Read
  `references/explainer-authoring.md`. Never unasked, and never offer it.
- The user gives a finished candidate: run `finalize` first.
- A real codebase: read `references/repository-authoring.md` while you trace the behaviour, and cite sources.

## Native diagram

1. Pick the type. Schema: `schemas/<type>.schema.json`. Example: `examples/<file>`; it teaches shape, not facts.

   | Type | Use for | Example |
   |---|---|---|
   | `architecture` | components, services, boundaries | `web-app.architecture.json`; deployments: `production-deployment.architecture.json` |
   | `workflow` | processes, approvals, CI/CD, step-by-step plans | `agent-tool-call.workflow.json` |
   | `sequence` | API calls, request lifecycles, back-and-forth | `cache-miss-request.sequence.json` |
   | `dataflow` | pipelines, ETL, lineage | `product-analytics.dataflow.json` |
   | `lifecycle` | states, transitions, retries | `deployment-release.lifecycle.json` |
   | `erd` | tables, keys, cardinality | `orders.erd.json` |
   | `tree` | single-parent containment, module trees | `payment-platform.tree.json` |
   | `class` | classes, interfaces, relations | `payments.class.json` |
   | `timeline` | when things happened, incidents, releases | `payment-incident.timeline.json` |
   | `waterfall` | where the time went, spans | `checkout-request.waterfall.json` |

   Unsure between two: `agylite diagram guide "<scenario>" --json`.
2. Read `references/authoring-defaults.md` and the example. For every type except `architecture`, also read the type's
   schema and the common schema. Read a definition before using a new field or enum. Skip help, doctor, trial diagrams and
   directory listings.
3. Write the complete candidate at once: main path first, then the necessary branches, with real conditions and
   relationship labels. Fresh IDs, wording and layout. Automatic routes first. `meta.quality_profile` is `"showcase"`
   unless the user wants a dense `standard`. Omit `meta.animation`.
   - ERD: every column in `entities[].attributes` with its SQL type and key role; every `fk` needs `references`; each
     domain is one `tag` whose tables fill one rectangle of `row`/`col` cells. Over about 8 tables or 50 fields, start at
     `standard`. Read `SKILL-authoring.md` step 3 first.
   - Everyday subjects use the same types with everyday icons and labels. Ask for missing dates, amounts or rules;
     never invent them.
   - Mermaid input: read it for meaning and author fresh JSON (`flowchart` → workflow or architecture,
     `sequenceDiagram` → sequence, `stateDiagram` → lifecycle, `erDiagram` → erd, `classDiagram` → class).
4. Run `finalize` straight away and leave the candidate unchanged while it runs:
   ```bash
   agylite diagram finalize <type> <candidate.json> <output.html> --quality showcase --json
   ```
   For a repository add `--repo-root <repo-root>` on the first run. `--quality` matches `meta.quality_profile`.
5. A non-zero exit is never success. Read the compact output, then `references/delivery-contract.md`, section "Failed
   finalize and candidate repair", and keep its repair limit. Keep the requested meaning and the evidence, fix the connected
   part, and rerun the whole command. After a run reached `browser-check`, give each later run `--out-dir
   <folder>/review-<n>`. Tangled architecture routes: `references/architecture-layout-repair.md`. Field or geometry
   failures: `references/authoring-contract.md`.

## Finish line

- `finalize --json` exits 0: validate, deliver, strict check and browser-check passed.
- If the receipt has `visualReviewRecommendation.signals.resolvedCrossovers`, or a `layoutReviewRecommendation`, read
  `SKILL-delivery.md` and do that one round.
- A pass is an automated check, not a visual review. Claim visual inspection only if you looked at captures.

## Reply

In the user's language, usually one line: a Markdown link with a descriptive title and the absolute path. Add what changes
how to read it (parts left out, illustrative values, missing evidence). Leave out commands, repair rounds, hashes and
receipts. Example: `Created [Checkout request timing](/abs/path/checkout-timing.html). Durations are illustrative, not
measured.`

## Sections (same folder)

- `SKILL-authoring.md`: artifact choice, candidate handoff and the five authoring steps in full. Read for an ERD, an
  explainer, or a system with many parts.
- `SKILL-types.md`: the full type router and Mermaid rules. Read when the type is not obvious.
- `SKILL-delivery.md`: placement round, review evidence, viewer features, setup, fallback without a shell, output rules.
  Read when a receipt recommends a review, for exports or motion features, or when `finalize` cannot run.
