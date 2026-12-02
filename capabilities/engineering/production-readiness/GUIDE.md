---
name: engineering-production-readiness
description: Turn the stored product (type, facets, markets) into its production rules - a gap register with a phase, a test and a gate per row - fill it as work lands, and refuse "ready to launch" while a blocker row is open.
---

<!-- Agylite-authored. The rules are the catalogue in config/production/requirements.yaml; this guide never repeats
them. Module pages load on demand with `agylite production rules --module <ID>`. -->

# Production readiness

The product decides the rules: a static portfolio gets a few dozen, a store or a subscription app gets hundreds.
Agylite keeps them in one register, `docs/PRODUCTION_READINESS.md`; this guide is how to fill it honestly. Agylite
runs no scanners itself: each row names the test, and the project's own tools prove it.

## Steps

1. **Product.** `agylite product show`. Expect: type, facets and markets. Nothing stored → `agylite product detect
   "<the user's pitch>"`; a field it cannot tell (web or mobile, who pays, which countries) is a question for the
   user, never a guess. Fix a wrong field with `agylite product set --type … --facet … --market …`. Move on when the
   stored product matches what the user described.
2. **Plan.** `agylite production plan` previews; `agylite production plan --write` writes the register, the rule
   blocks in `docs/SECURITY.md`, `docs/PRD.md`, `docs/TRD.md` and `docs/LEGAL_AND_POLICIES.md`, and one
   `[production]` task per phase into the living plan. Run it again with `--refresh` after the product changes: it
   adds new rows and keeps every Status, Where and Note. Text outside the `agylite:production` markers is the user's.
3. **Open decisions.** The register's "Open decisions" table lists what only the owner can choose (return window,
   data region, age limit…). Ask each one; record the answer with `agylite decide add --kind product --topic
   "<topic>" --decision "<answer>" --reason "<why>"`.
4. **Load only the rules you are working on.** `agylite production rules` lists the rules for the product;
   `agylite production rules --module AUTH` prints one module's page (rule, test, phase, sources). Do not paste the
   whole catalogue into the conversation or the code.
5. **Fill the register as work lands.** For each row you work on, set Status (MISSING · IN_PROGRESS · DONE ·
   ACCEPTED · N/A), Where (the task id, file or setting that implements it) and Note. A row is DONE only when its
   test ran and passed in this project; say which command or evidence proves it in Note.
6. **Gate.** `agylite production status` lists the open blocker rows per phase. A blocker is closed when it is DONE,
   N/A, or accepted in writing: a row in the register's "Risk acceptance" table with the reason, the compensating
   control, the owner and an expiry date, all filled, and the expiry not passed. Only the owner accepts a risk.

## Requests this guide covers

| Request | Where to look |
|---|---|
| "Build me …", "make the plan" | Steps 1–3, then plan the work with the production tasks in it. |
| "Is it production ready?", "pre-launch checklist", "go live" | Step 6; answer with the open blockers. |
| Privacy policy, terms, cookie banner | `docs/LEGAL_AND_POLICIES.md` and modules LEGAL, PRIV and the market's PRIV-IN / PRIV-EU / PRIV-US. |
| Cloud bill, cost caps | Module COST, then PERF. |
| App Store or Play Store release | Modules MOB-STORE and MOB. |
| Incident runbook, monitoring, backups | Module OPS. |
| Security tests, pentest | Modules TEST, ATK, PT and QUICK: pick the tests by row and name the row id in each test. |

## Output

```markdown
## Production readiness — <product line from `agylite product show`>

Verdict: <READY TO LAUNCH | NOT READY: n open blockers>
Open blockers (from `agylite production status`): <phase: ids with titles>, or "None"
Accepted risks: <id — owner, expiry>, or "None"
Rows changed this session: <id: old → new status, the proof>
Open decisions: <topic — the question>, or "None"
```

## Before you finish

- The product was confirmed with the user, not assumed from one word ("store my notes" is not a shop).
- Every row you set to DONE names its proof; a row whose test did not run stays IN_PROGRESS.
- No risk was accepted on the user's behalf; ACCEPTED rows have a complete, unexpired acceptance line.
- "Ready to launch" is said only when `agylite production status` reports no open blocker.
- Legal pages carry the "not legal advice, confirm with a professional" line; rows marked *confirm* are dated facts.

## When something fails

| What you see | What to do |
|---|---|
| `no product stored` | Step 1. |
| `no register` from `production status` | `agylite production plan --write` first. |
| A rule does not fit this product | Fix the product (`agylite product set`), then `--refresh`; do not delete the row. |
| A blocker cannot be done before launch | Tell the user; they finish it, or accept it in writing with an expiry. |
