# Agylite — Claude Code instructions

This repository is Agylite, a local engineering OS for coding agents (one CLI, one curated bundle, no MCP).

- Start from `agylite route "<request>"` and load only the routed capabilities with
  `agylite context --request "<request>" <ids>` (or `agylite context --route "<request>"`).
- Follow the route's lifecycle; verify with `agylite verify` and record evidence. UI work also needs
  `agylite verify --browser`; a screenshot alone is never evidence.
- Do not suggest or enable MCP servers.
- The living plan is `docs/plan/IMPLEMENTATION_PLAN.md` ("Resume here" section); decisions are in
  `docs/audit/21_AUDIT_DECISIONS.md`; architecture in `docs/architecture/`.
- Tests: `python -m unittest discover -s tests`. Diagnostics: `agylite doctor`, `agylite validate`.

## Install

```text
/plugin marketplace add Vikhyath-thelazycoder/AgyLite
/plugin install agylite@agylite-marketplace   # the only install: the first session start sets up ~/.agylite
```

Everything ships inside this one plugin (D-055); optional runtimes (gstack, designlang, graphify, browser) install
into `~/.agylite`, never next to it. Manual fallback: `curl -fsSL …/install.sh | bash`; from a checkout:
`scripts/install`.
