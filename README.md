<p align="center">
  <img src="docs/assets/banner.svg" alt="Agylite — the light engineering OS for coding agents" width="100%">
</p>

<p align="center">
  <b>Route every request to the few skills it needs. Keep one living plan. Call it done only when the tests pass.</b>
</p>

<p align="center">
  <a href="https://github.com/Vikhyath-thelazycoder/AgyLite/releases"><img alt="Version" src="https://img.shields.io/badge/version-2.8.0-5b8cff"></a>
  <a href="https://github.com/Vikhyath-thelazycoder/AgyLite/actions/workflows/ci.yml"><img alt="CI" src="https://github.com/Vikhyath-thelazycoder/AgyLite/actions/workflows/ci.yml/badge.svg"></a>
  <a href="LICENSE"><img alt="License: MIT" src="https://img.shields.io/badge/license-MIT-7cf2c4"></a>
  <img alt="Python 3.10+" src="https://img.shields.io/badge/python-3.10%2B-3776ab">
  <img alt="No MCP" src="https://img.shields.io/badge/MCP-none-lightgrey">
  <img alt="Hosts" src="https://img.shields.io/badge/hosts-Claude%20Code%20%C2%B7%20Codex%20%C2%B7%20Cursor%20%C2%B7%20Antigravity-6fd0dc">
</p>

<p align="center">
  <a href="#quick-start">Quick start</a> ·
  <a href="#why-agylite">Why</a> ·
  <a href="#how-it-works">How it works</a> ·
  <a href="#whats-inside">What's inside</a> ·
  <a href="#commands">Commands</a> ·
  <a href="#faq">FAQ</a> ·
  <a href="docs/architecture/TARGET_ARCHITECTURE.md">Docs</a>
</p>

---

Agylite is a local engineering OS for coding agents. It bundles the best parts of 32 open-source agent projects (ECC,
gstack, Graphify, UI/UX Pro Max, Open Design, Karpathy Skills and more) into **one plugin and one CLI**. Each request
loads only the few capabilities it needs, the agent follows one planned lifecycle, and work counts as done only when
local tests, types and builds pass and the evidence is recorded.

## Quick start

**1. Install the plugin** (in Claude Code). This is the only install.

```text
/plugin marketplace add Vikhyath-thelazycoder/AgyLite
/plugin install agylite@agylite-marketplace
```

**2. Start a session.** The first session start sets Agylite up by itself in the background: it downloads the pinned
upstream projects once (a few minutes), builds the capability bundle in `~/.agylite`, and says so. From the next
session on it works offline. It needs macOS or Linux, `git` and Python 3.10 or newer (on macOS:
`brew install python@3.12`). You never clone the upstream projects yourself, and nothing else is installed next to
Agylite: optional runtimes such as gstack's browser QA (`agylite runtime install gstack`) also live in `~/.agylite`.

If the background setup fails, or you want `agylite` on your PATH in a terminal, run the installer once:

```bash
curl -fsSL https://raw.githubusercontent.com/Vikhyath-thelazycoder/AgyLite/main/install.sh | bash
```

**Optional: turn on auto-update.** In Claude Code run `/plugin`, open **Marketplaces → agylite-marketplace** and enable
auto-update (or add `"autoUpdate": true` to its entry under `extraKnownMarketplaces` in `~/.claude/settings.json`).
Claude Code then updates the plugin by itself, and the plugin brings the engine in `~/.agylite` up to the same version
in the background at the next session start.

**3. Work as usual.** Ask for something like *"Build a small Python CLI todo app with tests"*:
the agent routes the request, writes a plan task, implements it test-first and verifies it before calling it done.
Run `agylite doctor` at any time to check the install.

<details>
<summary>Other hosts</summary>

| Host | Add Agylite |
|---|---|
| Codex | `codex plugin marketplace add Vikhyath-thelazycoder/AgyLite` then `codex plugin add agylite@agylite-marketplace` |
| Cursor | `agylite adapters install --host cursor` |
| Antigravity | `agylite adapters install --host antigravity` |

`agylite adapters status` shows each host as `FILES_PRESENT`, `INSTALLED` or `RUNTIME_VERIFIED` (only after the host
has actually run Agylite).
</details>

## Why Agylite

Installing agent plugins one by one loads every plugin's descriptions on every turn and leaves the model to guess which
one applies. Agylite routes deterministically and loads sections on demand.

| | Upstream plugins installed directly | **Agylite** |
|---|---:|---:|
| Per-turn context | ~32,000 tokens with four plugins installed | **~900 tokens** (plus at most about 2,400 per prompt for the route and the skill that fits it) |
| Per-task guidance | the whole skill files a task triggers | **about half** (51.6 % less in the published run) |
| Choosing what applies | the model picks among all descriptions | **rules: 26/26 scenarios correct, p95 0.46 ms** |
| "Done" means | the agent says so | **tests, types and build passed, evidence on file** |

Measured with `agylite benchmark --compare`; tokens are bytes ÷ 4 estimates. The published run had four plugins
installed, and 703,956 of its 1,027,007 OLD tokens were their per-turn descriptions; on a machine without them, the
26-scenario suite is 42 % smaller with Agylite. In 7 of the 26 scenarios Agylite loads more than the upstream skill
would (small tasks pay its fixed per-task overhead).

The skill that fits a request arrives with the prompt. A very large skill arrives as a short summary of its steps, and the
agent opens the detailed files only when a step needs them. Whether that keeps the upstream skills' quality
is measured by `agylite benchmark --quality` (see [docs/benchmarks/QUALITY.md](docs/benchmarks/QUALITY.md)).
[Full results](docs/benchmarks/RESULTS.md).

## How it works

```mermaid
flowchart LR
    R["Your request"] --> RT["Route<br/>deterministic rules"]
    RT --> C["Context<br/>only the routed sections"]
    C --> U["Understand<br/>questions · impact"]
    U --> P["Plan<br/>one living plan"]
    P --> I["Implement<br/>test-first"]
    I --> V["Verify<br/>local tests, evidence"]
    V --> RC["Reconcile<br/>task → VERIFIED"]
```

- **Route.** `agylite route` matches the request against rules and capability tags. *"Fix the payment webhook
  security"* gets security, impact analysis and security tests; *"make a launch video"* gets the video workflow and
  nothing else.
- **Context.** `agylite context` loads short capability cards first and the relevant skill sections only when needed,
  within a token budget.
- **Plan.** Every project has one plan (`docs/IMPLEMENTATION_PLAN.md`). Blocking requirement questions must be
  answered before a task starts, and task status rolls up into its phase.
- **Whole products.** In an empty folder, say what you want to build, for example *"Build a web app where freelancers sign
  in and send invoices"*. Agylite asks its questions, writes the documents and the plan, and gives the agent one task at a
  time. You approve the scope, the plan, the look (if there are screens) and going live, plus real payments and the store
  submission if there are any, and say "continue" in between. After the plan is approved you can also say "work on your
  own" for up to 5 tasks or 2 hours; the agent is told not to push or deploy, and your permission prompts still apply
  ([how it works](docs/architecture/PRODUCT_PIPELINE.md)). A landing page or portfolio is treated as one design job.
- **Production rules.** Describe the product (*"an online store for my candles, India only, COD and UPI"*) and
  Agylite stores its type, facets and markets (`agylite product detect`), then `agylite production plan --write`
  puts every security, privacy, reliability, cost and launch rule that product needs into a register
  (`docs/PRODUCTION_READINESS.md`), `SECURITY.md`, the PRD/TRD, a legal-pages checklist and the plan, each rule with
  its phase and its test. A static portfolio gets a few dozen rules; a store or a subscription app gets hundreds.
  `agylite production status` refuses "ready to launch" while a blocker rule is open
  ([how it works](docs/architecture/PRODUCTION_PROFILES.md)).
- **Verify.** `agylite verify` runs the tests, type checks, lint and build that the change reaches, and records
  machine-readable evidence. UI work also needs `agylite verify --browser`; a screenshot alone never counts.
- **Watch it.** `agylite dashboard --open` shows the Agent Office: one agent per capability, lighting up as it works.
- **See what was used.** Every answer ends with `agylite used`: the routed capabilities, the upstream projects whose
  guidance was loaded (ECC, gstack, UI/UX Pro Max, …) and the engines that ran.

## What's inside

98 capabilities in 9 domains, each with recorded provenance (upstream, commit, path, hash, license):

| Domain | Capabilities | Highlights |
|---|---:|---|
| Engineering | 35 | planning, implementation, debugging, security, databases, sign-in, files, analytics, privacy, cloud cost, incidents, release |
| Testing | 10 | test strategy, local and browser verification, regression, security and accessibility testing, evidence |
| Codebase | 3 | repository understanding, code search, impact analysis (Graphify code graph) |
| Design | 14 | design direction, design systems, typography, motion, 3D websites (three.js), accessibility, UI/UX Pro Max engine |
| SEO | 16 | technical and on-page audits, AI-search readiness, research, reporting (BeyondSEO runtime) |
| Media | 4 | launch videos, demos, presentations, showcases (Brag) |
| YouTube | 6 | scripts, titles and thumbnails, repurposing, channel analytics |
| Research | 5 | web, social, video and code research, one combined report |
| Observability | 5 | events, sessions, token metrics, risk detection (Beacon rules), updates |

A project can add its own skills in `.agylite/skills/`; they are used only after you run `agylite skills approve`
([how](docs/architecture/PROJECT_STATE.md#project-skills-and-routes)).

## Commands

```bash
agylite route "Fix the payment webhook security." --brief   # what this request needs
agylite context engineering/security testing/security        # load just that guidance
agylite codebase affected                                    # files and tests the current change reaches
agylite verify                                               # run the impacted checks, record evidence
agylite dashboard --open                                     # the Agent Office
agylite used                                                 # what this session used: capabilities, upstreams, engines
agylite diagnose                                             # what went wrong in a session, and what to do next
agylite skills list                                          # everything Agylite can do, by area; add an area for detail
agylite next                                                 # the project's next step and why
agylite pipeline status                                      # a whole product: its stage, its tasks, what comes next
agylite handoff write --done "…" --left "…" --next "…"       # pause: the next session start shows it
agylite pitfalls add "…"                                     # a mistake later sessions must not repeat
agylite conventions learn                                    # record how this code is written; sent with later changes
```

<details>
<summary>All commands</summary>

| Area | Commands |
|---|---|
| Routing and context | `route`, `context`, `bootstrap`, `skills list\|search\|get\|approve`, `skill load` |
| Project | `project init\|status\|questions\|answer`, `state`, `plan index\|show\|add-task\|set-status\|reconcile`, `decide`, `pitfalls add\|list\|remove`, `conventions learn\|show` |
| Whole products | `pipeline start\|status\|approve\|task\|fix\|auto\|stop` |
| Production | `product detect\|set\|show`, `production plan\|rules\|status` |
| Codebase | `codebase affected\|update\|query\|path\|explain` |
| Engineering | `gates` (acceptance gates) |
| Testing | `verify`, `test`, `verify exception --reason` |
| Design | `design search\|system\|check` |
| SEO | `seo run\|evidence\|authorize` |
| Media | `media plan\|music-cues` |
| Operations | `used`, `diagnose`, `dashboard`, `events`, `runtime status\|install`, `update`, `rollback`, `gc`, `bundle`, `registry`, `adapters`, `doctor`, `validate`, `benchmark` |
</details>

## Staying current

Upstreams are pinned, never pulled blindly. `agylite update --check` lists new upstream commits, `agylite update
--latest` applies them through every check and switches only when all pass, and `agylite rollback` undoes it. A GitHub
Action checks daily and opens a weekly pull request with checked updates.

## Principles

- **Light.** A few short entry skills on every turn; everything else is routed and loaded in budgeted sections.
- **Deterministic.** Routing is rules, not a model call.
- **Local and test-first.** Done means recorded evidence from tests, types, lint and build.
- **Nothing always-on.** No daemons and no MCP servers; engines start per command in isolated environments.
- **Traceable.** Every bundled file records where it came from and under which license.

## Built on

Agylite stands on the work of these projects. Their content keeps its original license; see
[THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

| Project | Used for | License |
|---|---|---|
| [ECC](https://github.com/affaan-m/ECC) | engineering workflows, review, security | MIT |
| [Addy Osmani's agent skills](https://github.com/addyosmani/agent-skills) | production engineering practices | MIT |
| [gstack](https://github.com/garrytan/gstack) | review and release workflows | MIT |
| [Karpathy Skills](https://github.com/multica-ai/andrej-karpathy-skills) | coding principles | MIT |
| [Unlazy](https://github.com/Leonxlnx/unlazy) | completion gates | MIT |
| [Ponytail](https://github.com/DietrichGebert/ponytail) | simplicity reviews | MIT |
| [Graphify](https://github.com/Graphify-Labs/graphify) | code graph and impact analysis | Apache-2.0 |
| [UI/UX Pro Max](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill) | design search engine and rules | MIT |
| [Open Design](https://github.com/nexu-io/open-design) | design systems and direction | Apache-2.0 |
| [Taste](https://github.com/Leonxlnx/taste-skill) | visual quality | MIT |
| [Appllama](https://github.com/Appllama/appllama-skills) | native mobile rules | MIT |
| [Agency Agents](https://github.com/msitarzewski/agency-agents) | specialist perspectives | MIT |
| [BeyondSEO](https://github.com/beyondtahir/beyondseo) | SEO crawler and audits | MIT |
| [Brag](https://github.com/latent-spaces/brag) | launch videos and showcases | MIT |
| [Agent Beacon](https://github.com/Asymptote-Labs/agent-beacon) | risk-detection rules | MIT |
| [Matt Pocock's skills](https://github.com/mattpocock/skills) | diagnosing bugs, planning | MIT |
| [Trail of Bits skills](https://github.com/trailofbits/skills) | security reviews | CC-BY-SA-4.0 |
| [Cloudflare security audit](https://github.com/cloudflare/security-audit-skill) | security audits | MIT |
| [system-design-skills](https://github.com/proyecto26/system-design-skills) | scaling, queues, load balancing | MIT |
| [pg-aiguide](https://github.com/timescale/pg-aiguide) | Postgres tables and vector search | Apache-2.0 |
| [evals-skills](https://github.com/ai-evals-course/evals-skills) | evals for AI features | Apache-2.0 |
| [Resend skills](https://github.com/resend/resend-skills) | email an app sends | MIT |
| [The Last Mile](https://github.com/namedtoaster/The-Last-Mile) | App Store and Google Play release | MIT |
| [Elaya](https://github.com/elayadesign/ai-design-skills) | landing page design | MIT |
| [Astryx](https://github.com/meta/astryx) | React design system | MIT |
| [designlang](https://github.com/Manavarya09/design-extract) | reading a site's design | MIT |
| [three.js skills](https://github.com/CloudAI-X/threejs-skills) | 3D scenes with three.js | MIT |
| [Archify](https://github.com/tt-a1i/archify) | diagrams | MIT |
| [Caldo](https://github.com/caldoai/skills) | refactoring a whole codebase | MIT |
| [Elephant Goldfish Model](https://github.com/google/elephant-goldfish-model) | document and spec reviews | Apache-2.0 |
| [Agent Reach](https://github.com/Panniantong/Agent-Reach) | research tools | MIT |
| [YouTube agent skill](https://github.com/Jakeschincariol/youtube-agent-skill) | YouTube scripts and analytics | MIT |

## FAQ

<details>
<summary><b>Do I need to install ECC, UI/UX Pro Max or the other projects separately?</b></summary>

No. The installer fetches the parts Agylite uses at pinned commits and builds them into one local bundle. If you
already have some of them installed as separate plugins, `agylite doctor` shows how many tokens they add per turn, so
you can decide whether to remove them.
</details>

<details>
<summary><b>Is the plugin alone enough?</b></summary>

Yes. The plugin sets up its engine in `~/.agylite` at the first session start, from its own files. If that cannot run
(no `git` or Python 3.10+), the session start says what to install instead of failing.
</details>

<details>
<summary><b>Does my code leave my machine?</b></summary>

No. Routing, context, planning, verification and the dashboard run locally. The network is used to fetch upstreams
during install or update, and by SEO commands you run against a live site.
</details>

<details>
<summary><b>Does it use MCP servers or browser automation?</b></summary>

No MCP servers. UI and website work is verified with local tests **and** `agylite verify --browser` (a pinned
headless browser; a screenshot alone never counts) ([policy](docs/architecture/VERIFICATION_POLICY.md)).
</details>

<details>
<summary><b>How do I update or uninstall?</b></summary>

With auto-update on, nothing: the plugin updates itself and refreshes the engine at session start. Otherwise run
`/plugin update agylite@agylite-marketplace`; the engine follows at the next session start (or run the installer
again). `agylite update --review` shows what newer upstream commits change; `agylite update --approve <repo>` switches to one you approve. To uninstall: `/plugin uninstall agylite@agylite-marketplace`, then
`rm -rf ~/.agylite` and remove the `# Agylite` PATH line from your shell profile.
</details>

## Documentation

- [Architecture](docs/architecture/TARGET_ARCHITECTURE.md) and the component docs in [`docs/architecture/`](docs/architecture/)
- [Try it on a real build](docs/TRY_AGYLITE.md): a hands-on trial an agent runs and reports on
- [Prompt templates](docs/PROMPT_TEMPLATES.md): copy one for a bug, a slow page, a feature or something people will see
- [Benchmarks](docs/benchmarks/RESULTS.md) · [Changelog](CHANGELOG.md) · [Migrating from v1](docs/migration/V1_TO_V2.md)

## Contributing

```bash
git clone https://github.com/Vikhyath-thelazycoder/AgyLite.git && cd AgyLite
python3 -m venv .venv && .venv/bin/pip install -e .
.venv/bin/agylite doctor && .venv/bin/agylite validate   # validate runs the test suite too
```

See [CONTRIBUTING.md](CONTRIBUTING.md) and the [Code of Conduct](CODE_OF_CONDUCT.md). Security issues:
[SECURITY.md](SECURITY.md).

## License

Agylite is [MIT](LICENSE) licensed. Bundled upstream files keep their own licenses (26 MIT, 5 Apache-2.0, and 1 CC-BY-SA-4.0,
the Trail of Bits skills); see [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
