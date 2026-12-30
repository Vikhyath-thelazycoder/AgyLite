# Changelog

All notable changes to Agylite (formerly Vikhyath AI Engineering OS) are documented in this file.

## [Unreleased]

## [2.8.0] - 2026-12-30

### Added
- Five UI rules for everything Agylite designs: clear hierarchy, spacing on the 8px grid, four font sizes in the whole
  app, layered glass panels and ambient light behind the page. They win over Taste's own bans on glass and glows.
  `agylite design rules` shows them with the CSS.

### Changed
- `agylite design check` now **fails** on a fifth font size, spacing off the 8px grid, no glass or no ambient light. An
  existing app that should keep its look sets its exceptions in DESIGN.md (`design_check_overrides`).

### Fixed
- A change to what an existing agent, chatbot or model step does now starts with ECC's eval-first skill: add the eval case,
  run the evals, make the change, run them again. Before, such a request got the general feature skill.
- "This button does nothing" and "audit the buttons" now start with ECC's click-path audit, which maps what each action sets
  and resets before the fix, and shows that map in the answer. Before, they got general debugging or a list to choose from.
- "The 3D scene at the top of our page is slow" and similar requests now reach the 3D guide.
- The 3D guide no longer lets a browser check of a slow scene hold up the work: it gives a screenshot command that finishes
  and a 30-second limit. It also asks for a close look at the lamp, its reflection and the model, and for repeated prices and
  dates to agree.
- A speed repair of a 3D scene now ends with two checks: the pixel ratio is capped, and repeated shapes have few segments.

## [2.7.0] - 2026-12-27

### Added
- Product pipeline: describe a new product once in an empty folder, and Agylite asks what it needs to know, writes the
  documents and the plan, and works through the build one task at a time. You approve the scope, the plan, the look
  (if there are screens) and going live, plus real payments and the store submission if there are any; "continue" does the
  next task. `agylite pipeline start|status|approve|task|fix|auto|stop`.
- Unattended runs (`agylite pipeline auto`): up to 5 tasks or 2 hours. In a git repository the agent commits each task on a
  local branch and is told never to push; the host's permission prompts still apply. The run stops at the next approval and
  leaves a handoff. On Claude Code this adds a Stop hook, which does nothing outside such a run.
- An `implementer` agent that does one feature task from a work order.
- In such a product, the security reviewer checks sign-in and payment tasks and reads all of the code once before launch.
  Going live is refused while a production blocker is open.

### Changed
- In a project with a pipeline, the plan's Design phase comes before Foundations and there is a phase for search and
  content. Plans that already exist keep their order.
- The architecture and security reviewer agents have shorter descriptions, so the text loaded in every session does not
  grow.

### Fixed
- A `|` inside a plan table cell no longer breaks that row.
- The installer compares file contents when it upgrades, so a changed file with the same size and time is no longer missed.

## [2.6.0] - 2026-12-25

### Added
- A guide for 3D websites with recipes for 18 rendering techniques, quality tiers and fallbacks, tested on three.js 0.188.0
  with WebGPU and WebGL 2, and thirteen three.js skills (from CloudAI-X/threejs-skills, MIT) for the API. Requests to
  build, change or fix a 3D scene now load the guide, and a new 3D page also loads Taste. A sample page using every
  technique (`tools/three-d/harbour`) corrected the guide.

### Fixed
- Installing on an unsteady connection: each download is tried up to three times, and if it still fails the installer
  shows git's own message and says to run it again, instead of a Python traceback.

## [2.5.0] - 2026-12-24

### Added
- AI systems: requests about answering from your own documents, evals, agents, model cost and very long input each load
  their own skill or guide.
- Databases: table design and vector search for Postgres (from timescale/pg-aiguide, Apache-2.0), and tuning for
  Postgres and MySQL.
- Running it: Docker, Kubernetes, deployment, build pipelines and error monitoring each lead with their own skill.
- Product parts: email (from resend/resend-skills, MIT), app store release (from The-Last-Mile, MIT), and new guides for
  sign-in, more than one language, and working offline.
- Project skills: a project can keep its own skills in `.agylite/skills/` and say in `routes.yaml` which requests load
  them. `agylite validate`, run in the project, checks the folder.
- `agylite conventions learn`: measures how the code is written (file names, indentation, quotes, tests, tools, commit
  messages) and sends it once per session with a code change. Your own rules in the same file stay and come first.
- New guides for product analytics, privacy pages and account deletion, cloud cost, incident runbooks and reviews, and
  features that upload, import, convert or export files.
- `agylite skills approve`: a project's own skills are used only after you approve them on this computer, because a cloned
  repository can bring its own. A change in the folder asks again.

### Changed
- Eight large skills (store release, Kubernetes, MySQL, Postgres tables, pgvector, deployment, pipelines, observability)
  load as a short core of about 1,050 to 1,700 tokens instead of 2,800 to 5,250. The full text sits next to it in section files.

### Fixed
- "A tool that renames photos" is no longer treated as a refactor, a bot that answers from your docs no longer as
  documentation work, a database schema no longer as visual design, and error monitoring no longer as a bug.
- "Deploy my website" loads the deployment skill, not a page design skill.
- The README names the right number of capabilities, areas, upstream projects and
  licenses, and a test keeps those numbers true.

## [2.4.0] - 2026-12-23

### Added
- `agylite diagnose [--session ID]`: what went wrong in a session, from the local event log. It lists failed and
  unfinished verifications, checks that keep failing, open tasks, repeated prompts and blocked access, each with a next
  step.
- `agylite pitfalls add "…"` (also `list`, `remove`): mistakes made in a project, one short line each. Every later
  session in that project starts with the newest ones. Nothing is recorded automatically.
- `agylite skills list [area]`: the installed skills by area (engineering, design, testing, …), with the one that leads
  each job and the jobs that have no skill.
- Backend skills: system design, microservices, load balancing, scaling, message queues and background jobs each lead
  with their own skill (from proyecto26/system-design-skills, MIT). Live chat, live updates and presence load a new
  guide, `engineering/realtime`.
- Hidden-instruction check: `agylite research read` and the plan commands (`add-task`, `reconcile`, `show`) warn when
  text looks written to steer an AI agent, quote it, and go on. Text in invisible characters is made visible, and
  `--direct` drops text a page hides with a style.

### Fixed
- `gstack/cso` and `gstack/plan-ceo-review` load by name again: the bundle build had left their headers unreadable. The
  build now fails when any skill's header cannot be read.

## [2.3.1] - 2026-12-23

### Fixed
- `agylite validate` no longer fails its startup-text size check when it is started through the plugin's launcher. The
  startup text now names the engine's own short path and leaves out empty phase and plan lines.

## [2.3.0] - 2026-12-23

### Added
- Production profiles (D-054): describe the product and Agylite stores its type, facets and markets
  (`agylite product detect|set|show`), asks only what it cannot tell, and writes every rule that product needs from a
  479-rule catalogue (security, privacy, reliability, cost, launch; India, EU, UK and US laws) into
  `docs/PRODUCTION_READINESS.md`, `SECURITY.md`, the PRD/TRD, `docs/LEGAL_AND_POLICIES.md` and the plan, each rule
  with its phase and its test (`agylite production plan --write`, `--refresh` keeps statuses and notes).
- `agylite production rules [--module X]` prints the rules for the product or one module's page.
- `agylite production status`: the launch gate. It lists open blocker rules per phase and exits 1 while any is open;
  a blocker closes only when done, not applicable, or accepted in writing (reason, control, owner, expiry).
- Capability `engineering/production-readiness`: readiness, launch, privacy policy, cookie banner, cloud cost, App
  Store and incident-runbook requests route to it, and new products with users or payments get it in their plan.
- `agylite benchmark --quality --tier 1` takes `--no-judge`, and `--judge-runs OLD,NEW` scores the pages of two finished
  runs side by side with one blind judge.

### Changed
- Fewer wrong skill loads (D-057): questions, "explain …" and "don't do anything" load no skill; text added by the host
  (browser or IDE instructions) is ignored and the user's own words decide over pasted text. A small edit inside an
  existing page no longer loads the full design skill but keeps its browser check; "refactor the payment module" leads
  with implementation; "like" next to a link is no longer read as design inspiration.
- Small visual edits (colour, spacing, font, a toggle, a tooltip) load a short polish skill of about 900 tokens instead
  of the full design skill or none; new pages and redesigns are unchanged.
- When no routing rule matches (D-058), the prompt hook no longer guesses: work gets a list of at most 200 tokens and the
  agent opens the skill that fits or none; questions and chat get nothing. Security, release and browser checks are
  never left to choice.
- Five large skills (landing pages and redesigns, shipping, security audit, architecture diagrams, SEO audit) arrive as a
  core of about 1,500–2,000 tokens instead of a file of up to about 9,700 (D-059). The full original text stays next
  to it in section files the agent opens when needed.
- "Audit this codebase for vulnerabilities" and "pen test this app" now route to security.
- `./scripts/validate` runs the whole test suite in parallel (about 25 s instead of 130 s) and CI runs it once. The
  engine parses each YAML file once per process, so the prompt hook also does less work.
- `agylite benchmark --compare` shows the skill text each prompt costs: the hook plus the files it tells the agent to read.
- `agylite validate` and `agylite doctor` print which copy they check, and warn when you stand in another checkout.
- Shorter descriptions for eight entry skills; each still names the same tasks.
- The startup text says how often to test: the affected tests, then the full suite once at the end; more only for
  security, data or release work.
- Pages, documents and media get one fresh review before "done", two rounds at most, on hosts with a subagent tool. A
  follow-up that names no change ("make it better") starts with a list of the changes to make.
- "Verify this branch is ready for a PR" loads the release verification skill; "review my changes" loads code review.
- Reports from subagents and background-task notices no longer load a skill in the newer forms Claude Code writes them.
- Four prompt templates in `docs/PROMPT_TEMPLATES.md`: a bug, a speed problem, a feature, something people will see.
- The release skill and the release finish line refuse "ready" while a production blocker is open; security tests
  are picked by register row.
- Bug and regression checks ("check for regressions before we release") load the regression testing skill.
- Website design: a page gets at least four real pictures of the place or subject even when the client sends none, and
  the page never says that photos are missing or that text is a placeholder.
- Security audits list concerns they could not confirm under "Needs validation", without a severity, apart from the
  confirmed findings.

### Fixed
- The benchmark counts the whole session time when an agent waits for a background helper.

### Measured against 2.2.1
- Sonnet 5.5 as the agent, three runs per task. Five engineering tasks: cost down 18%, time down 15%; scores held on
  three, one rose (its routing rule was written for that very prompt), and one fell because of a single false alarm.
- App screens scored about the same with a blind Opus 5.5 judge (dashboard 7.22 to 7.33, inbox 7.12 to 6.92).
- Known limit: the test website scored slightly lower, 6.98 to 6.63, and cost more ($1.20 a run against $1.00). The
  last design rule (no notes about missing photos) was added after that run and has not been measured.

## [2.2.1] - 2026-12-02

### Changed
- Single plugin (D-055): the Agylite plugin is the only install. The first session start sets up the engine in
  `~/.agylite` from the plugin's own files (the `install.sh` line is now a manual fallback).
- gstack's `/qa` and `browse` install inside `~/.agylite/runtimes/gstack` (gstack's own setup, rendered for that
  folder), so no gstack skills appear next to Agylite's. Run `agylite runtime install gstack` once for browser QA;
  `agylite doctor` warns while a separate `~/.claude/skills/gstack` install remains.

### Fixed
- The README said browser verification was off; it is on for UI work (D-049).

## [2.2.0] - 2026-12-02

Everything built since 2.1.6: the MP1 critical fixes, whole-skill loading, the prompt hook, eleven new upstreams,
design, research, YouTube and diagram domains, browser verification, the update-review workflow, and the skill and
workflow quality upgrade (`docs/plan/SKILL_QUALITY_PLAN.md`). Measured in the Step 5 paid suites
(`docs/plan/IMPLEMENTATION_PLAN.md`). Rollback: `agylite bundle` lists bundles; activate the previous one, or install
2.1.6 from its tag.

### Added (2.2.0 overview)
- New upstreams: pocock, designlang, agentreach, ytagent, archify, elaya, cfsecurity (Cloudflare security-audit),
  tob (Trail of Bits), astryx, caldo, egm — one owner per job (D-051, D-052).
- Every prompt is routed by a `UserPromptSubmit` hook (D-048) that carries the whole primary skill within a size cap;
  `agylite skill load`, `agylite skills search/get`.
- Domains: design (Taste v2.1 runtime, designlang `agylite design extract`, DESIGN.md approval gate, lint + inspect
  as the finish line), research, YouTube, Archify diagrams (`agylite diagram`).
- Browser verification for UI work (`agylite verify --browser`, D-049); Unlazy completion gate and Stop hook;
  Ponytail lite always on; spec review with EGM's eight lenses and a merged review.
- Update workflow: review → benchmark → owner approval (`agylite-update-review`).
- Quality benchmarks (`agylite benchmark --quality`) with resumable suites.

### Fixed (2.2.0 overview)
- Routing: URLs masked, over-broad keywords made phrases, BM25 fallback stays in its domain, unmatched requests say
  so, lead + partner only, explicit source priority (F1–F5).
- Taste content removed upstream is no longer served; update checks record current pins; doctor pin age by policy.
- The prompt hook ignores `<task-notification>` prompts from finished background tasks.

The skill and workflow quality upgrade in detail:

### Added
- A written standard for entry skills and agents in `CONTRIBUTING.md`, and a free check for it
  (`python -m agylite.diagnostics.skill_quality`, also part of `agylite validate`): required sections, size limit,
  internal references, commands that exist in the CLI, no contradiction with the verification policy. It covers
  entry skills, agents and guides, and it fails the build.
- The prompt hook's "Done means" line carries the lead capability's finish line when a skill rides along (the card
  is not sent next to a skill, so the line was lost before).
- Routing rule `agent-instructions`: work on skills, `SKILL.md` files, agent or system prompts routes to
  `engineering/ai-systems` and `engineering/documentation`, not to design.
- Routing rule `investigate`: "look into", "investigate", "find out why" on an existing project routes to
  `engineering/debugging` and `codebase/repository-understanding`.

- `agylite next`: the project's next step and why (an open blocking question, the last handoff, an active task, the
  first planned task). The lifecycle's last step runs it, so an answer ends with what comes next.
- `agylite handoff write --done … --left … --next …` (also `show`, `clear`): where the work stops. The next session
  start shows it first.
- A small-change path: a typo, a comment, a wording change or a version bump gets understand → implement → verify, no
  completion gate, and three lines from the prompt hook instead of a skill.
- The prompt hook stays silent for questions about the plan and for questions or approvals that no routing rule
  matches. A task phrased as a question ("can you fix the login bug?") is still routed.
- With a skill, the prompt hook asks the agent to say which skill it is using and to keep one todo per step.

### Changed
- The 14 entry skills and the 3 Agylite agents are rewritten to the standard: when to use and when not, steps,
  output, quality bar, when to stop and ask, what to do on failure. Long material moved to `references/` files that
  are read on demand.
- 7 of Agylite's own guides are extended (a report section, concrete finish conditions).

### Fixed
- Entry skills no longer contradict the verification policy or name commands and flags that do not exist.
- 14 capability finish lines: 5 were split in two by an unquoted comma (for example "no invented prices · stats or
  testimonials"), 3 were stale, 6 could not be checked.
- "look into / for / up / through" no longer makes a request a design change.
- A request about the creator's own video ("a hook and title for my youtube video") routes to the YouTube skills,
  not to video research.
- A brief for a static page ("static HTML/CSS/JS", "one index.html") routes as design work only. Words about the
  product ("worries about data security", "p95 latency", "a launch post") no longer add the security, performance,
  research or media capabilities, or the code-change finish line.
- On landing pages, where Elaya rides next to Taste, the hook's "Done means" line also carries the
  landing-conversion finish line (one offer, no competing CTAs, a risk reversal, nothing invented).

## [2.1.6] - 2026-10-11

### Added
- The engine follows the plugin: when Claude Code has updated the plugin, the next session start refreshes
  `~/.agylite` to the same version in the background (never a downgrade; one at a time; `AGYLITE_NO_AUTO_UPDATE=1`
  turns it off). With marketplace auto-update on, updates need no commands at all.

### Fixed
- The launcher no longer hands off to another Agylite plugin launcher found on PATH; the launcher test is hermetic.

## [2.1.5] - 2026-10-11

### Added
- `agylite used`: what a session used — routed capabilities, the upstream projects whose content was loaded (with file
  counts), the engines that ran (Graphify, UI/UX Pro Max, BeyondSEO, Brag, Unlazy) and the core steps (route, plan,
  verify). Context loads record their upstreams; engine commands log `RUNTIME_USED`. The lifecycle's RECONCILE step
  and every entry skill end the answer with this report.

## [2.1.4] - 2026-10-11

### Added
- One-line installer: `curl -fsSL https://raw.githubusercontent.com/Vikhyath-thelazycoder/AgyLite/main/install.sh | bash`
  (clones Agylite, runs the central install, adds `agylite` to PATH).
- New README and banner; repository renamed to `Vikhyath-thelazycoder/AgyLite` in every install command and manifest.

### Fixed
- Plugin without the engine: session start now prints how to finish setup instead of a Python traceback; other
  commands exit 1 with the same message. The plugin-source fallback runs only with Python ≥ 3.10 and a built bundle.
- `scripts/install` finds a Python ≥ 3.10 by itself (python3.15 … python3.10) when `python3` is older, as on stock macOS,
  and checks for rsync.

## [2.1.3] - 2026-10-11

From the second hands-on trial (passed with no failures).

### Fixed
- Setting a task or phase to the status it already has (e.g. a phase that already rolled up) changes nothing: no plan
  history row, no event, and the last verified task is kept (`plan set-status` says "already … (unchanged)").
- `agylite events list` says what each state update was (task added, question answered, decision, status change);
  answering a requirements question is logged as its own state update.

## [2.1.2] - 2026-10-11

Fixes from the first hands-on trial (`docs/TRY_AGYLITE.md`).

### Fixed
- Routing: a new product no longer always pulls in design and security — design joins only with an interface, security
  only with users, accounts, payments or network exposure; a request that just describes the product ("a small
  Python CLI todo app …") is recognised; "build X with unit tests" is a feature, not a testing change; the bare tag
  "done" no longer selects release verification.
- Plan: a task's status rolls up into its phase (first task started → phase IN_PROGRESS; all tasks done → phase
  VERIFIED/COMPLETED with the evidence; a reopened task reopens the phase); state follows the current phase and keeps
  the last task-level verification (`verification.last_task`); `agylite verify` ties a run to the single active task.
- Events: CLI events carry the session id of the host's last bootstrap; new `TASK_READY_FOR_VERIFICATION` and
  `TASK_VERIFIED` events (no longer reported as verification runs); the dashboard shows task and phase changes.
- BLOCKING requirement questions are recorded and must be answered (`agylite project answer`) before a task starts.
- New projects start with an empty P1 instead of a template CI/authentication task.
- `.agylite/` state files are never counted as changed code by `agylite verify`/`codebase affected`.

## [2.1.1] - 2026-10-11

### Changed
- First checked upstream update: ECC (672 commits), Beacon (211), Graphify (195), Ponytail (62), gstack (43), Open Design,
  Taste, UI/UX Pro Max, Brag, Addy, Agency. Bundle 2,648 files.

### Fixed
- Batch updates build with earlier updated upstreams' new trees; inventories no longer download every file; license
  metadata always fetched; stale capability cards no longer block an update; Beacon tool-result text matches upstream;
  three new gstack placeholders replaced; bundled-file counts in tests derived from the extraction summary.

## [2.1.0] - 2026-10-11

### Added
- Automatic upstream tracking: `agylite update --check`, `--latest [--due] [--track]`, `--promote`,
  `--schedule install|remove`; per-upstream policy in `config/upstreams.yaml`; incremental blobless mirrors (only new
  commits are fetched); GitHub Action with a daily check and a weekly/monthly pull request of checked updates.

## [2.0.0] - 2026-10-11

Renamed to **Agylite** and rebuilt as a working local OS (milestones M0–M7, decisions D-001…D-046).

### Added
- `agylite` core and CLI with a curated, pinned, provenance-tracked bundle of 15 upstreams (~2,580 files), built locally.
- 63-capability registry; deterministic router (22/22 spec scenarios, p95 0.34 ms); budgeted L0–L3 context engine with
  a session cache; per-project state, one living plan, decisions and lifecycle; structural multi-project isolation.
- Codebase intelligence (Graphify runtime, `codebase affected` with related tests, structural fallback); Unlazy gates;
  design engine and design-token checks; local test-first verification (`verify`, evidence JSON); BeyondSEO runtime with
  evidence labels and a live-site authorization gate; Brag media workflow.
- Redacted event log and Beacon risk rules; Agent Office dashboard; explicit `update`/`rollback`/`gc`.
- Host adapters for Claude Code, Codex, Cursor and Antigravity from one entry-skill set; measured benchmarks.

### Changed
- Verification is local and test-first; browser, Chrome DevTools and screenshot verification are disabled.
- `workflows/` replaced by `config/lifecycle.yaml`; entry skills and agents rewritten (frontmatter on agents).
- Names: plugin `agylite@agylite-marketplace`, CLI `agylite` (`vikhyath` kept as an alias), home `~/.agylite`,
  project state `.agylite/` (pre-rename locations still used when present).

### Removed
- "Zero vendoring" and "runtime tested" claims; repo-first routing ("route to ECC").

## [1.0.1] - 2026-09-02

### Added
- Root-level portable `plugin.json` adhering to the Agent Plugins 1.0.0 specification (`https://agent-plugins.org/schemas/1.0.0/plugin.schema.json`)
- Codex marketplace metadata in `.agents/plugins/marketplace.json` exposing root plugin source (`./`)
- Claude Code marketplace metadata in `.claude-plugin/marketplace.json` exposing root plugin source (`./`)
- GitHub Actions CI workflow in `.github/workflows/ci.yml` running unit tests, diagnostics, validation, and architecture audits on PRs and pushes
- Support for `--online` verification flag in `./scripts/validate` for remote GitHub commit SHA verification
- Expanded unit test suite (20 unit tests across manifests, routing, security, integration schemas, and community health files)
- Open-source governance files: `CONTRIBUTING.md`, `SECURITY.md`, `CODE_OF_CONDUCT.md`
- GitHub issue templates for bug reports, feature requests, and capability proposals
- Pull request template with strict NO-MCP and NO-vendor checklists
- Comprehensive 18-section public README with exact native host commands, troubleshooting, and verification workflows

### Changed
- Updated `.claude-plugin/plugin.json` to minimal valid schema, removing non-standard relative skills path
- Updated installation documentation across README, CLAUDE.md, and integration files to current marketplace-based flows for Codex and Claude Code
- Enforced strict 40-character hexadecimal commit SHA format checking for all 9 capability registries
- Removed unverified/stale tag entries from `config/capabilities.yaml` and `integrations/ecc.yaml`
- Clarified benchmark claims to distinguish between verified measurements and architecture-level estimates
- Clarified routing model terminology from dynamic execution claims to intelligent capability instruction and routing

## [1.0.0] - 2026-09-02

### Added
- Initial release of Vikhyath AI Engineering OS
- Capability registry with 9 external capabilities (ECC, Graphify, Unlazy, Addy, Agency, gstack, OpenDesign, Ponytail, Karpathy)
- Progressive activation routing system
- Codex plugin manifest (`.codex-plugin/plugin.json`)
- Claude Code plugin manifest (`.claude-plugin/plugin.json`)
- Antigravity skill adapter (`.agents/skills/vikhyath-os/`)
- 5 core skills: routing, engineering, production, security, review
- 3 agent definitions: engineering-architect, security-reviewer, production-reviewer
- 5 workflow definitions: feature, bugfix, refactor, security-review, release
- 9 integration metadata files with pinned commit SHAs
- Routing configuration with task classification rules
- Priority and conflict resolution configuration (8-level hierarchy)
- Diagnostics, validation, and benchmark scripts
- MIT license
