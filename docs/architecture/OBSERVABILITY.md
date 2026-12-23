# Observability

- **Event log:** `~/.agylite/projects/<id>/events/<day>.jsonl`, one JSON object per line (doc 15 envelope: id, time,
  event, severity, project, session, host, capabilities, bytes, est. tokens, duration, details). Every value passes
  through the redactor before it is written (private keys, bearer tokens, URL credentials, JWTs, cloud and vendor
  keys, secret-named fields).
- **Event types:** session/project, routing (DOMAIN_SELECTED, CAPABILITIES_SELECTED), CONTEXT_LOADED, tasks and phases,
  verification, dashboard, upstream update/rollback, BROWSER_EXCEPTION_REQUESTED, ISOLATION_VIOLATION_BLOCKED,
  RISK_DETECTED.
- **Risk detection:** `agylite events observe` evaluates host tool events against the bundled Beacon rules (77 rules,
  CEL subset with session correlation; every rule's own tests pass). Alerts are logged, not blocking.
- **Session diagnosis:** `agylite diagnose [--session ID]` reads one session's events and lists failed or unfinished
  verifications, a check that failed three times in a row, open tasks, repeated prompts, failed engine commands, risk
  alerts and blocked access, each with its time and a next step. The host's prompts and Agylite's own `s-…` ids are
  joined by time; when two sessions ran at once it says their commands may be mixed. It reads only local files.
- **Hidden instructions:** `agylite/events/injection.py` checks pages from `agylite research read` and text entering or
  leaving the plan through `agylite plan` against Beacon's prompt-injection rules, one paragraph at a time. It warns
  and quotes, and never blocks, because a page or task may discuss the subject. It is a pattern check: a reworded
  attack can pass. Not covered: the other `research` commands, pages the host reads with its own tools, and plan files
  opened directly.
- **Diagnostics:** `agylite doctor` (structure, manifests, no-MCP, registry, runtimes, host environment, supply chain —
  output redacted), `agylite validate`, `agylite benchmark --compare`.

```bash
agylite events list [--type CONTEXT_LOADED] [--tail 50]
agylite events rules --test
```
