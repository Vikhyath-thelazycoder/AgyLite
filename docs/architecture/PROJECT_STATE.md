# Project state

Each project owns compact state in `<project>/.agylite/` (a pre-rename `.vikhyath/` is used while it is the only one):

| File | Content |
|---|---|
| `state.yaml` | identity, stage (new/existing), stack, plan pointer, answered questions, verification block (policy + last result) |
| `plan-index.yaml` | phases and tasks parsed from the one human plan (`docs/IMPLEMENTATION_PLAN.md` by default) |
| `decisions.yaml` | structured decisions by kind (architecture, security, design, product, data, infrastructure, testing, seo, media, process) |
| `pitfalls.yaml` | mistakes made in this project (`PF-001`…), 200 characters each; session start shows the newest, up to 600 characters |
| `conventions.md` | how the code is written: lines measured by `agylite conventions learn` between two markers, and your own rules outside them; sent once per session with a code change, up to 900 characters |
| `skills/<name>/SKILL.md`, `skills/routes.yaml` | the project's own skills and the requests they belong to (below) |
| `verification.yaml` | verification history and recorded browser exceptions |
| `evidence/<time>.json` | machine-readable verification evidence |
| `seo-authorizations.yaml` | per-task, expiring authorizations for live-site edits |

Commands: `agylite project init [--new|--existing] [--docs]`, `agylite state`, `agylite plan index|show|locate|add-task|set-status|reconcile`,
`agylite decide add|list|show`, `agylite pitfalls add|list|remove`,
`agylite conventions learn|show`, `agylite project questions|answer`.

## Project skills and routes

A project can add its own skills. Each is a folder in `.agylite/skills/` with a `SKILL.md` whose header has the folder's
`name` and a `description`, at most 10,000 bytes. `.agylite/skills/routes.yaml` says which requests load it:

```yaml
routes:
  - skill: invoice-rules          # a folder here, or an installed skill such as ecc/backend-patterns
    any: [invoice, credit note]   # any of these words or phrases in the request
    unless: [landing page]        # optional
```

A match adds one line to Agylite's own route: read this skill first, and it wins a disagreement. Security, browser and
release checks stay. Routes take plain phrases, not patterns. `agylite validate --no-unittest`, run in the project, checks
the folder and warns about text that looks written to steer an agent. If `.agylite/` is ignored by git, the skills and
conventions stay on this machine.

A cloned repository can bring such a folder, so its skills are not used until you allow them: read the folder, then run
`agylite skills approve` in the project. It lists the files and any suspicious text, and asks. The approval is a hash of the
whole folder, kept in `~/.agylite/projects/<id>/`, never in the repository; any change to the folder, also one that arrives
with `git pull`, asks again. It does not cover scripts elsewhere in the repository that a skill tells the agent to run, nor
`.agylite/conventions.md`, which is sent without approval: read that file too.

## Lifecycle

`config/lifecycle.yaml`: UNDERSTAND → PLAN → IMPLEMENT → TEST → VERIFY → RECONCILE, reordered per change type
(bug fix: failing regression test first; refactor: green before and after; security: negative tests). Completion
states follow spec §25; VERIFIED and COMPLETED require evidence. `agylite plan reconcile "<request>"` adds a change to
the right phase of the existing plan instead of creating a new document.
