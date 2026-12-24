"""Targeted rewrites for ADAPT files whose instructions point at excluded mechanisms.

Every rewrite must match; a non-matching pattern means the upstream text changed (rewrite drift)
and the build fails instead of shipping un-adapted instructions.
"""
import re


class RewriteDrift(ValueError):
    pass


BUNDLE = "$AGYLITE_BUNDLE"  # expanded to the active bundle path by the context engine (P9)


def _section(heading):
    """A whole `## heading` section up to (not including) the next `## ` heading."""
    return re.compile(r"^## " + re.escape(heading) + r"\n.*?(?=^## )", re.M | re.S)


APPLLAMA_VERIFY = """## Verification (Agylite local test-first, D-035)

Verify with deterministic local checks, never with simulator screenshots or screen recordings in the model's
context (config/verification.yaml):

- **Navigation semantics** → router tests (`expo-router/testing-library` `renderRouter`, `toHavePathname`): after
  every one-way door, `router.back()` must not re-enter the old route; deep links resolve with a real stack.
- **Native controls, states, a11y** → React Native Testing Library: loading/empty/error states render, roles and
  labels are present, tap targets ≥ 44 pt (style assertions), rapid double taps submit once.
- **Theme and tokens** → unit tests over the theme module: one accent, one grey family, radii from the stated
  scale, both light and dark token sets complete.
- **Motion** → worklet/unit tests where testable (thresholds use distance OR velocity; Reduce Motion selects the
  cross-fade variant); frame-rate claims need a measured number from a profiler run, recorded as evidence.
- **Static** → `tsc --noEmit`, lint (incl. a11y lint rules), `expo export`/build succeeds.

Anything that only a human can judge on a device (feel, optical alignment) is reported as NOT_TESTED with the
reason, never as passed.

"""

APPLLAMA_DONE = """## Definition of done, per screen

- [ ] Navigation answered: what this screen *is* (push / modal / sheet / overlay / replace), what back does from it
      on iOS and Android, and — behind a one-way door — a router test proving back cannot re-enter the old state
- [ ] Semantic colors: light + dark token sets complete (unit test)
- [ ] Safe areas via `react-native-safe-area-context` insets (no hard-coded notch numbers; lint/grep check)
- [ ] Long-content, empty, loading and error states designed and rendered in component tests
- [ ] Motion: purpose named per animation; Reduce Motion variant tested; frame-rate claims measured, not eyeballed
- [ ] All tap targets ≥ 44 pt; contrast passes in both themes (a11y assertions)
- [ ] List surfaces virtualized; no controlled-input jank on typing surfaces
- [ ] Typecheck, lint and build pass; results recorded as verification evidence

"""

# MP3 §1.3 — Matt Pocock's skills: only the mechanics change. In Agylite the tracker is the project's living plan
# (`agylite plan`), a "Skill tool" call is `agylite skill load pocock/<name>` (Plan B: the whole skill, IMPLEMENTATION_PLAN
# §2.1, which overrides MP3's `context --file`), and `disable-model-invocation` is dropped (the router decides).
POCOCK_TRACKER = ("In Agylite the tracker is the project's living plan. Write the spec to `docs/specs/<slug>.md` and add "
                  "work with `agylite plan add-task <phase> \"<title>\" --depends <task-id> --acceptance \"<criterion>\"` "
                  "(one task per ticket; `--depends` for each blocking edge). If the user names an external tracker "
                  "(GitHub, Linear), ask before publishing anything there.")
POCOCK_NOT_BUNDLED = {}   # skills named by a bundled skill but not bundled themselves (none since MP5 bundled research)


def _pocock_load(name):
    return POCOCK_NOT_BUNDLED.get(name, f"agylite skill load pocock/{name}")


def _pocock_call(m):
    """`Call/calls/calling the Skill tool with "x"` → `Run/runs/running `agylite skill load pocock/x``."""
    verb = {"": "un", "s": "uns", "ing": "unning"}[m.group(2) or ""]
    return f"{'R' if m.group(1) == 'C' else 'r'}{verb} `{_pocock_load(m.group(3))}`"


def _pocock_twice(m):
    verb = {"": "un", "s": "uns", "ing": "unning"}[m.group(2) or ""]
    return (f"{'R' if m.group(1) == 'C' else 'r'}{verb} `{_pocock_load(m.group(3))}` and "
            f"`{_pocock_load(m.group(4))}`")


POCOCK_SKILL_CALL = (re.compile(r"\b([Cc])all(s|ing)? the Skill tool with [\"`]([\w-]+)[\"`]"), _pocock_call)
POCOCK_SKILL_TWICE = (re.compile(r"\b([Cc])all(s|ing)? the Skill tool twice, for \"([\w-]+)\" and \"([\w-]+)\""),
                      _pocock_twice)
POCOCK_NO_AUTO = (re.compile(r"^disable-model-invocation: true\n", re.M), "")
POCOCK_SETUP = (re.compile(r"The issue tracker (?:and triage label vocabulary )?should have been provided to you\. "
                           r"If not, tell the user to run `/setup-matt-pocock-skills`\."), POCOCK_TRACKER)
POCOCK_TICKETS_PUBLISH = (
    re.compile(r"^### 5\. Publish the tickets to the configured tracker\n.*?(?=^Work the \*\*frontier\*\*)", re.M | re.S),
    "### 5. Publish the tickets to the plan\n\n"
    "Publish the approved tickets as tasks in the project's living plan, in dependency order (blockers first), so each "
    "ticket's blocking edges can reference real task ids: one `agylite plan add-task <phase> \"<NN>: <ticket title>\" "
    "--depends <task-id> --acceptance \"<criterion>\"` per ticket, one `--depends` per blocking edge (none when it can "
    "start immediately). Write each ticket's body with the per-ticket template below into `docs/specs/<slug>.md`, one "
    "`## <NN>: <title>` section per ticket: one ticket per task, never a single combined task. If the user names an "
    "external tracker (GitHub, Linear), ask before publishing anything there.\n\n")
WAYFINDER_MAP = (
    re.compile(r"The map is a single issue on this repo's issue tracker, labelled `wayfinder:map`, the canonical "
               r"artifact\. Its tickets are child issues of the map\."),
    "In Agylite the map is a section `## Wayfinder map: <destination>` in the project's living plan, the canonical "
    "artifact. Its tickets are plan tasks (`agylite plan add-task <phase> \"[<type>] <title>\" --depends <task-id>`), "
    "the Agylite form of the map's child issues.")
WAYFINDER_TRACKER = (
    re.compile(r"The issue tracker should have been provided to you\. If not, tell the user to run "
               r"`/setup-matt-pocock-skills`\. Consult the tracker doc's \"Wayfinding operations\" section for how "
               r"_this_ repo expresses them\. If no tracker has been provided, default to the local-markdown tracker\."),
    "In Agylite they live in the project's living plan: the map is the `## Wayfinder map: <destination>` section, "
    "each ticket is a plan task, blocking is the task's Depends column (one `--depends` per blocking edge), closing "
    "a ticket is `agylite plan set-status <task> VERIFIED --evidence <file>`, and the frontier is the PLANNED tasks "
    "whose blockers are all done (`agylite plan show <phase>`). If the user names an external tracker (GitHub, "
    "Linear), ask before publishing anything there.")
WAYFINDER_LABEL = (
    re.compile(r"Each ticket carries a `wayfinder:<type>` label, one of"),
    "Each ticket's title starts with its type in brackets, the Agylite form of the `wayfinder:<type>` label (e.g. "
    "`[grilling] Decide the auth model`), one of")
WAYFINDER_NOTES = (re.compile(r"call the Skill tool for whichever skills the `## Notes` block names"),
                   "load whichever skills the `## Notes` block names (`agylite skill load <upstream>/<name>`)")


# MP5 §2.2 — youtube-agent-skill: the creator's voice file is host-neutral (~/.agylite/youtube/voice.md), the stdlib
# tools run through `agylite youtube <tool>`, `/yt-x` slash commands are `agylite skill load ytagent/yt-x`, and
# transcripts and channel lists come from the research domain. The skills' method and gates stay verbatim.
YT_VOICE = (re.compile(r"Read `~/\.claude/youtube/voice\.md` if it exists\."),
            "Read `~/.agylite/youtube/voice.md` if it exists (`agylite youtube voice init` creates it from the template). "
            "If it is still the unfilled template, ask for it, or proceed and mark the output **generic voice**.")
YT_TOOL = (re.compile(r"python3 (hookscore|title|deadair|chapters|retention|swipe)\.py"), r"agylite youtube \1")
YT_REL = (re.compile(r"`\.\./yt-(?:script|package)/(hookscore|title)\.py`"), r"`agylite youtube \1`")
YT_BARE = (re.compile(r"`(hookscore|title|chapters)\.py`"), r"`agylite youtube \1`")
YT_SLASH = (re.compile(r"`/(yt-[a-z]+)`"), r"`agylite skill load ytagent/\1`")
YT_WHISPER = (re.compile(r"No transcript yet\? Ask for one, or produce one first - `whisper`, `faster-whisper`, or the "
                         r"caption\ntrack YouTube generates on an unlisted upload all work\."),
              "No transcript yet? Ask for one, or take the caption track YouTube generates (also on an unlisted\n"
              "upload): `agylite research video <url> --subs`. Agylite does not transcribe audio.")
YT_COLLECT = (re.compile(r"Collect them however the user prefers - `yt-dlp --flat-playlist -J`\nagainst a channel URL is "
                         r"the fastest, the public page works, a manual list works\."),
              "Collect them however the user prefers - `agylite research channel <channel-url> --n 30 --swipe\n"
              "collected.json` (once per channel; it appends) is the fastest, the public page works, a manual list works.")

# MP5 §3.2 — Archify: commands run through `agylite diagram` (the bundled bin/archify.mjs from the working directory),
# explainer pages only on request (never proactive or always-on, never a mode offer), and Agylite owns updates (the
# wrapper disables Archify's update check). The authoring method, schemas, quality profiles and repair contract stay.
ARCHIFY = [
    (re.compile(r"node bin/archify\.mjs"), "agylite diagram"),
    (re.compile(r" Replace `bin/archify\.mjs` in every command with the installed package's absolute path, or its path "
                r"relative to your working directory; CLI input and output paths resolve from that directory\."),
     " Run Archify as `agylite diagram <command> …` (Agylite runs the bundled `bin/archify.mjs` from your working "
     "directory); CLI input and output paths resolve from that directory."),
    (re.compile(r", or proactively when the user's rules opt in with an \[archify explainer: \.\.\.\] line\. Not for"),
     ". Not for"),
    (re.compile(r" A page made on request ends its reply with the one-line mode offer under Output\."), ""),
    (re.compile(r"^- A rules line in context changes this\. `\[archify explainer: proactive\]`.*\n", re.M),
     "- Explainer pages are made only when the user asks for one: never unasked, and never offer a mode.\n"),
    (re.compile(r"^- In every mode a page needs", re.M), "- A page needs"),
    (re.compile(r"\n`finalize` includes a bounded update check in its delivery receipt; see Update awareness\.\n"), ""),
    (re.compile(r"^`finalize` and standalone `deliver` include `update` in their receipts\..*\n", re.M),
     "Agylite manages Archify updates; ignore update notices in receipts.\n"),
    (re.compile(r" Keep the required update notice under Update awareness\."), ""),
    (re.compile(r"\n\nAfter an explainer made on request, when no `\[archify explainer: \.\.\.\]` line is in context, "
                r"end the reply with one optional line offering the proactive mode.*\Z", re.S), "\n"),
]

# Step 4 (doc 23 §2): Elaya's landing-page-design keeps Part A's conversion strategy (A1, A3, A4, A5, A8 and the Strategy
# checklist). Dropped: A2 (fixed section order Taste forbids), A6 (Taste's build flow), A7 (BeyondSEO owns SEO) and
# all of Part B (Taste, UI UX Pro Max and Open Design own the visual system; B declared "this file wins").
ELAYA = [
    (re.compile(r'^description: ".*"$', re.M),
     'description: "Conversion strategy for landing, marketing, signup, waitlist and pricing pages: intake (offer, '
     'audience, objections, traffic source, proof), page type by traffic and intent, conversion rules, copywriting '
     'formulas and pitfalls. Loads with Taste, which owns page structure, build order and the visual system."'),
    (re.compile(r"^This skill has two halves\..*$", re.M),
     "In Agylite this file is the conversion strategy only. Taste owns page structure, build order and the visual "
     "system, and BeyondSEO owns indexing and SEO; where they disagree on look or layout, follow Taste."),
    (re.compile(r"^## Scope\n.*?(?=^---\n)", re.M | re.S),
     "## Scope\n\nApply to landing, marketing, signup, waitlist and pricing pages: what the page says, to whom, and the "
     "one action it drives. When the user's explicit prompt conflicts with a rule, the user wins.\n\n"),
    (re.compile(r"^## A2\. Page structure\n.*?(?=^## A3\.)", re.M | re.S), ""),
    (re.compile(r"\nNote: the copy rules in B1 still apply\.[^\n]*\n"), "\n"),
    (re.compile(r"^## A6\. Build order\n.*?(?=^## A8\.)", re.M | re.S), ""),
    (re.compile(r"^# PART B — Visual system\n.*?(?=^# Output format)", re.M | re.S), ""),
    (re.compile(r"^6\. \*\*SEO / AEO\*\*.*\n7\. \*\*Layout recommendation\*\*", re.M), "6. **Layout recommendation**"),
    (re.compile(r"^Then build section by section per A6\.$", re.M),
     "Then build with Taste, which owns structure, build order and the visual system."),
    (re.compile(r"\n\*\*Visual\*\*\n.*?(?=\n---\n\n## Credits)", re.S),
     "- [ ] No invented prices, stats, or testimonials; missing facts use marked placeholders\n"),
]

# Step 4b (doc 24 §4): EGM keeps its plugin layout under files/egm/, so `agents/`, `resources/` and `docs/` resolve from
# the EGM root, two folders above a skill (the `Skill folder` line Agylite prints with every whole skill). In Claude
# Code the reviewer subagent types are Agylite's agents/egm-*.md, i.e. `agylite:egm-<name>`.
EGM_ROOT_LINE = (re.compile(r"In Claude Code or Cowork, read `\$\{CLAUDE_PLUGIN_ROOT\}/docs/claude\.md` first\."),
                 "In Agylite the EGM root is two folders above this skill's folder (the `Skill folder` line printed with "
                 "this skill): `agents/`, `resources/` and `docs/` below resolve there. In Claude Code, read "
                 "`docs/claude.md` there first; the reviewer subagent types are `agylite:egm-<name>` (for example "
                 "`agylite:egm-zoom-out`).")
EGM_SLASH = (re.compile(r"`/egm:egm-([\w-]+)"), r"`agylite skill load egm/egm-\1")
EGM_CLAUDE_DOC = [
    (re.compile(r"```sh\nclaude plugin marketplace add google/elephant-goldfish-model\nclaude plugin install egm@egm\n```"
                r"\n\nEnable the installed plugin with `claude plugin enable egm@egm`\.\nStart messages with [^\n]*\n"),
     "In Agylite, EGM ships inside the bundle (`files/egm/`): nothing to install or enable. Spec reviews route to\n"
     "`egm-review`; any other EGM skill loads with `agylite skill load egm/<name>`.\n"),
    (re.compile(r"`egm:egm-"), "`agylite:egm-"),
    (re.compile(r"`\.claude-plugin/agents/`"), "Agylite's plugin `agents/` folder (`egm-*.md`)"),
    (re.compile(r"\$\{CLAUDE_PLUGIN_ROOT\}"), "the EGM root"),
]
CALDO = [
    (re.compile(r"\*\*Do not stop until there is nothing worth fixing left\.\*\*"),
     "**In Agylite each round is one plan step: fix a batch, run `agylite verify`, have fresh subagents scan again, "
     "and append the round (problem → fix → files) to the decision log in the project's plan. Repeat until they find "
     "nothing worth fixing.**"),
]
# Step 4b (doc 24 §2.3): Astryx records carry internal workflow frontmatter (owners, review_triggers, specs).
ASTRYX_RECORD = [(re.compile(r"\A---\n.*?\n---\n", re.S),
                  "<!-- Astryx design record (meta/astryx, MIT); internal frontmatter removed by Agylite. -->\n")]
ASTRYX_RECORDS = ("spatial-hierarchy", "control-rhythm", "shape-relationships", "elevation-hierarchy", "iconography",
                  "template-composition", "user-states", "system-states", "mobile-typography")

# Step 6 (doc 26): system-design-skills names its blocks as host skills and draws with its own diagram skill. In Agylite a
# block loads as `sysdesign/<name>` and Archify owns diagrams.
SYSDESIGN_NOTE = (re.compile(r"\A(---\n.*?\n---\n)", re.S), (
    r"\1\n> **Agylite:** a building block named here (`caching`, `data-storage`, …) loads with "
    r"`agylite skill load sysdesign/<name>`; load one only when the design needs it. `GUIDE #n` is failure mode n in "
    r"`references/failure-modes.md` of `sysdesign/system-design`." "\n"))
SYSDESIGN_DIAGRAM = (re.compile(r"(?:\bthe\s+)?(?:\bin-plugin\s+)?`architecture-diagram`(?:\s+skill\b)?"),
                     "Archify (`agylite skill load archify/archify`)")
SYSDESIGN_BLOCKS = (
    "api-design", "back-of-the-envelope", "blob-store", "caching", "consistency-coordination", "content-delivery",
    "data-storage", "distributed-logging", "distributed-search", "dns", "load-balancing", "messaging-streaming",
    "observability", "requirements-scoping", "resilience-failure", "scaling-evolution", "sequencer",
    "service-decomposition", "sharded-counters", "task-scheduling")

# Step 6 (doc 26): AI systems, databases, infrastructure, email, translation and store releases.
def _note(text):
    """Insert an Agylite note right after the front matter."""
    return (re.compile(r"\A(---\n.*?\n---\n)", re.S), lambda m: f"{m.group(1)}\n> **Agylite:** {text}\n")


EVALS_NOTE = _note("an eval skill named here (`error-discovery`, `write-judge-prompt`, …) loads with "
                   "`agylite skill load evals/<name>`. Traces can hold personal data: keep them out of git and mask what the "
                   "review does not need.")
EVALS_SKILLS = ("build-review-interface", "error-discovery", "evaluate-rag", "evals-start", "generate-synthetic-data",
                "validate-evaluator", "write-code-eval", "write-judge-prompt")

# 3D-1 (doc 27): one note on every three.js skill (the owner's default renderer, D-065) and no links to skills left out.
_THREE = ("a new project builds on the WebGPU and TSL section (`WebGPURenderer` falls back to WebGL 2 by itself); a project "
          "that already uses `WebGLRenderer` keeps it. Cap the pixel ratio at 2. A `threejs-…` skill named here loads with "
          "`agylite skill load threejs/<name>`.")
THREE_NOTE = _note(_THREE)
THREE_SKILLS = ("animation", "lighting", "loaders", "materials", "performance", "react-three-fiber", "shaders", "textures")

# D-049 (IMPLEMENTATION_PLAN §2.2): Addy's devtools skill drives Chrome through the `chrome-devtools` command line of the
# pinned chrome-devtools-mcp package (no MCP server is ever configured) and AgyLite's own `agylite verify --browser`.
# Usage statistics are switched off. The Security Boundaries section (untrusted page content) stays verbatim.
CDT = "npx -y -p chrome-devtools-mcp@1.12.0 chrome-devtools"
ADDY_DEVTOOLS_SETUP = f"""## Setting Up Chrome DevTools (Agylite: command line, no MCP server)

Agylite drives Chrome from the command line; it never configures an MCP server.

- **The check that decides "done" for UI work:** `agylite verify --browser [--url <url>] [--flows .agylite/flows.yaml]`
  (pinned Playwright + Chromium, a throwaway context per run; `agylite runtime install browser` once). It takes
  screenshots at 1440, 768 and 390 px, collects console errors and failed requests, checks horizontal overflow at
  390 px, runs the task's flows and writes evidence to `.agylite/evidence/browser/<run-id>/`.
- **Interactive DevTools for debugging:** the `chrome-devtools` command line of the same package Addy's MCP setup used,
  pinned, with its own isolated temporary profile and usage statistics off:

```bash
{CDT} start --isolated --headless --usageStatistics=false
{CDT} new_page http://localhost:3000
{CDT} list_console_messages <pageId>
{CDT} stop
```

Never pass `--autoConnect` or `--browserUrl` to your own browser profile; see Profile Isolation below.

### Available Tools

| Tool | Command (`{CDT} …`) | When to Use |
|------|-------------|-------------|
| **Screenshot** | `take_screenshot <pageId>` (or `agylite verify --browser`) | Visual verification, before/after comparisons |
| **DOM Inspection** | `take_snapshot <pageId>` | Verify component rendering, check structure |
| **Console Logs** | `list_console_messages <pageId>`, `get_console_message <pageId> <id>` | Diagnose errors, verify logging |
| **Network Monitor** | `list_network_requests <pageId>`, `get_network_request <pageId> <id>` | Verify API calls, check payloads |
| **Performance Trace** | `performance_start_trace`, `performance_stop_trace`, `performance_analyze_insight`, `lighthouse_audit` | Profile load time, identify bottlenecks |
| **Element Styles** | `get_css_styles <pageId> <uid>` | Debug CSS issues, verify styling |
| **Accessibility Tree** | `take_snapshot <pageId>` (the snapshot is the accessibility tree) | Verify screen reader experience |
| **JavaScript Execution** | `evaluate_script` | Read-only state inspection and debugging (see Security Boundaries) |

"""
ADDY_DEVTOOLS = [
    (re.compile(r" Requires the chrome-devtools MCP server to be configured\."),
     " Agylite runs it from the command line (`agylite verify --browser` and the chrome-devtools CLI), never as an MCP "
     "server."),
    (_section("Setting Up Chrome DevTools MCP"), ADDY_DEVTOOLS_SETUP),
]

# (repo, path) -> [(pattern, replacement)]
REWRITES = {
    ("addy", "skills/browser-testing-with-devtools/SKILL.md"): ADDY_DEVTOOLS,
    ("ytagent", "skills/yt-script/SKILL.md"): [YT_TOOL, YT_VOICE, YT_BARE],
    ("ytagent", "skills/yt-package/SKILL.md"): [YT_TOOL, YT_VOICE, YT_BARE],
    ("ytagent", "skills/yt-edit/SKILL.md"): [YT_TOOL, YT_WHISPER],
    ("ytagent", "skills/yt-chapters/SKILL.md"): [YT_TOOL, YT_BARE],
    ("ytagent", "skills/yt-retention/SKILL.md"): [YT_TOOL, YT_SLASH],
    ("ytagent", "skills/yt-viral/SKILL.md"): [YT_TOOL, YT_COLLECT],
    ("ytagent", "skills/yt-audit/SKILL.md"): [YT_VOICE, YT_REL, YT_SLASH],
    ("ytagent", "skills/yt-shorts/SKILL.md"): [YT_REL],
    ("ytagent", "skills/yt-plan/SKILL.md"): [YT_VOICE, YT_SLASH],
    ("ytagent", "skills/yt-comment/SKILL.md"): [YT_VOICE],
    ("ytagent", "templates/voice.md"): [(re.compile(r"Copy this to `~/\.claude/youtube/voice\.md`"),
                                         "`agylite youtube voice init` copies this to `~/.agylite/youtube/voice.md`; fill it in")],
    ("ytagent", "skills/yt-seo/SKILL.md"): [YT_VOICE, YT_SLASH],
    ("archify", "archify/SKILL.md"): ARCHIFY,
    ("elaya", "skills/landing-page-design/SKILL.md"): ELAYA,
    **{("egm", f"skills/{s}/SKILL.md"): [EGM_ROOT_LINE]
       for s in ("egm-review", "egm-resolve", "egm-review-loop", "egm-drift-report", "egm-bootstrap")},
    ("egm", "skills/egm-brainstorm/SKILL.md"): [EGM_ROOT_LINE, EGM_SLASH],
    ("egm", "skills/egm-draft/SKILL.md"): [EGM_ROOT_LINE, EGM_SLASH],
    ("egm", "docs/claude.md"): EGM_CLAUDE_DOC,
    ("caldo", "skills/untangle-codebase/SKILL.md"): CALDO,
    **{("astryx", f"docs/design/{r}.md"): ASTRYX_RECORD for r in ASTRYX_RECORDS},
    # P13 (D-027/D-035/D-038): no MCP and no browser automation as a data source; parse artifacts the user provides.
    ("addy", "agents/web-performance-auditor.md"): [
        (re.compile(r", `npx -p chrome-devtools-mcp chrome-devtools lighthouse_audit --output-format=json` "
                    r"\(Chrome DevTools MCP CLI, no install required\)"), ""),
        (re.compile(r"Defer interpretation to Chrome DevTools MCP \(`performance_analyze_insight`\); without MCP, "
                    r"summarize"), "Summarize"),
        (re.compile(r"^- \*\*Live capture via Chrome DevTools MCP server\*\*:.*\n- \*\*Chrome DevTools MCP CLI\*\*.*\n",
                    re.M), ""),
        (re.compile(r"^\| Live trace, LCP attribution.*\n\| Manual terminal capture.*\n", re.M),
         "| Live trace / attribution | A trace or report the user captured and provides | Not captured by the OS "
         "(browser automation is disabled, config/verification.yaml) |\n"),
    ],
    ("graphify", "graphify/skills/claude/references/exports.md"): [
        (re.compile(r", `--mcp`\)"), ")"),
        (re.compile(r"^### Step 7d - MCP server.*?(?=^### )", re.M | re.S), ""),
    ],
    ("unlazy", "SKILL.md"): [
        (re.compile(r"node <skill-dir>/scripts/install-hooks\.mjs"),
         "agylite runtime unlazy-hook --enable   # Agylite registers the Stop hook centrally, never in the project"),
    ],
    ("beyondseo", "SKILL.md"): [
        (re.compile(r"For an installation request, follow \[the host-specific guide\]\(docs/agent-installation\.md\), "
                    r"including Cursor, Lovable workspace imports and agents managing Vercel projects\."),
         "Installation and host registration are handled by Agylite (`agylite runtime install seo`)."),
        (re.compile(r"For Lovable execution, read \[the Lovable host guide\]\(docs/lovable\.md\)[^\n]*\n\n?"), ""),
    ],
    ("ecc", "rules/README.md"): [
        (re.compile(r"(?:^\./install\.sh [^\n]*\n)+", re.M),
         "# Agylite activates these rule packs for the detected stack; no install step is needed.\n"),
    ],
    # D-049 (browser on; supersedes the D-035 rewrite that replaced this step with "never open a browser"): gstack
    # review's exploratory QA reads gstack /qa's sections, which are not bundled — `/qa` runs from gstack's own setup
    # inside Agylite's home (`agylite runtime install gstack`, D-055). Only the anchor line changes; it names no home path, which the domain
    # transform would map into the bundle, so upstream's wording below it stays verbatim
    # (Phase 9: the old multi-line pattern drifted when upstream numbered the step and reworded its last line).
    ("gstack", "review/SKILL.md"): [
        (re.compile(r"^(\d+\. )?From the installed /review SKILL\.md's directory, choose one path:$", re.M),
         r"\1From the `review` folder under the gstack `skills` path that `agylite runtime status` prints (set up by "
         r"`agylite runtime install gstack`; this bundled copy has no QA sections), choose one path:"),
        # Step 4b (plan 4b.2 B): one owner per job — the merge (egm-synthesizer) owns multi-reviewer dispatch.
        (re.compile(r"^> \*\*Section: Review Army[^\n]*\n", re.M),
         "> **Agylite (one owner per job):** skip the Review Army dispatch here. When the route lists several reviewers, "
         "they run as fresh subagents and `agylite:egm-synthesizer` merges them; use `specialists: {}` without claiming "
         "specialist coverage.\n"),
    ],
    # D-034: keep the native-mobile rules no other bundled source has; drop what needs the Appllama MCP/credits,
    # what Taste/ECC already own canonically, and the simulator screenshot/recording loop (D-035).
    ("appllama", "skills/appllama-app-design-skill/SKILL.md"): [
        (re.compile(r"^description: .*$", re.M),
         "description: Native-feeling Expo / React Native screens — Apple HIG fidelity, semantic colors, native "
         "controls, navigation semantics (push vs replace, modal vs sheet vs overlay, one-way doors where back must "
         "not exist) and purposeful Reanimated motion. Use for mobile UI design and implementation."),
        (_section("The Prime Directive: study before you draw"),
         "## Study patterns, not pixels\n\nWhere reference screens of shipping apps are available, extract the "
         "pattern (layout skeleton, hierarchy, control choices, CTA placement), then design your own screen in the "
         "product's voice. Never copy a screen 1:1.\n\n"),
        (re.compile(r"6\. \*\*Study the grammar, not just the pixels\.\*\* Walking a winning flow on\n   Appllama, "
                    r"note what each step \*is\* — push, modal, sheet — and copy that\n   consistency\."),
         "6. **Study the grammar, not just the pixels.** For every flow, note what each step *is* —\n"
         "   push, modal, sheet — and keep that consistent across the app."),
        (_section("Anti-slop laws"),
         "## Anti-slop\n\nCanonical anti-slop rules live in `design/visual-quality` (Taste + OpenDesign). Apply them; "
         "the mobile additions are SF/Material Symbols over emoji in chrome and one label per intent.\n\n"),
        (re.compile(r"- The bar: 60 fps through the hero flow, .*?fresh eyes\.\n", re.S),
         "- The bar: 60 fps through the hero flow, measured on a **release build on\n  the slowest device you "
         "support** — Expo Go and dev builds hide exactly\n  the jank you're hunting. A frame-rate claim needs a "
         "profiler number recorded as evidence.\n"),
        (_section("State architecture"),
         "## State architecture\n\nServer/client/ephemeral state separation is canonical in `engineering/stack-packs` "
         "(ECC react-native-patterns). Mobile addition: uncontrolled `TextInput`s on high-frequency typing "
         "surfaces.\n\n"),
        (re.compile(r"- Cold-start TTI and bundle discipline live in\n  \[references/performance\.md\]"
                    r"\(references/performance\.md\) — apply the\n  measure → optimize → re-measure loop, never blind "
                    r"memoization\.\n"),
         "- Cold-start TTI and bundle discipline: `engineering/stack-packs` (ECC rules/react-native/performance.md);\n"
         "  measure → optimize → re-measure, never blind memoization.\n"),
        (_section("Image & illustration assets"), ""),
        (re.compile(r"^## The simulator loop \(non-negotiable\)\n.*?(?=^## Definition of done)", re.M | re.S),
         APPLLAMA_VERIFY),
        (_section("Definition of done, per screen"), APPLLAMA_DONE),
        (re.compile(r"^## References\n.*\Z", re.M | re.S),
         "## References\n\n| File | Load when |\n|---|---|\n"
         "| [references/native-controls.md](references/native-controls.md) | Choosing/wiring iOS+Android native "
         "controls, menus, pickers, sheets |\n"
         "| [references/motion.md](references/motion.md) | Any Reanimated work: gestures, transitions, springs, layout "
         "animations |\n"),
    ],
    ("pocock", "skills/productivity/grill-me/SKILL.md"): [POCOCK_NO_AUTO, POCOCK_SKILL_CALL],
    ("pocock", "skills/engineering/grill-with-docs/SKILL.md"): [POCOCK_NO_AUTO, POCOCK_SKILL_TWICE],
    ("pocock", "skills/engineering/to-spec/SKILL.md"): [
        POCOCK_NO_AUTO, POCOCK_SETUP,
        (re.compile(r"and publish it to the project issue tracker:"), "and save it in the project's living plan:"),
        (re.compile(r"then publish it to the project issue tracker\. Apply the `ready-for-agent` triage label - no need "
                    r"for additional triage\."), "then save it as above; no labels."),
    ],
    ("pocock", "skills/engineering/to-tickets/SKILL.md"): [
        POCOCK_NO_AUTO, POCOCK_SETUP, POCOCK_TICKETS_PUBLISH,
        (re.compile(r"published to the configured tracker \(edges as text in one file per ticket locally, or native "
                    r"blocking links on a real tracker\)"),
         "published as tasks in the project's living plan (one `--depends` per blocking edge)"),
    ],
    ("pocock", "skills/engineering/wayfinder/SKILL.md"): [
        POCOCK_NO_AUTO, WAYFINDER_MAP, WAYFINDER_TRACKER, WAYFINDER_LABEL, WAYFINDER_NOTES, POCOCK_SKILL_TWICE,
        POCOCK_SKILL_CALL,
    ],
    ("pocock", "skills/engineering/improve-codebase-architecture/SKILL.md"): [POCOCK_NO_AUTO, POCOCK_SKILL_CALL],
    ("pocock", "skills/engineering/implement/SKILL.md"): [
        POCOCK_NO_AUTO, POCOCK_SKILL_CALL,
        (re.compile(r"fetch it from the issue tracker and state its title"),
         "read it from the project's living plan (`agylite plan show <phase>`; a ticket is a task `T-…`) and state its "
         "title"),
    ],
    ("pocock", "skills/engineering/implement-spec/SKILL.md"): [POCOCK_NO_AUTO, POCOCK_SETUP, POCOCK_SKILL_CALL],
    ("pocock", "skills/engineering/tdd/SKILL.md"): [POCOCK_SKILL_CALL],
    ("pocock", "skills/engineering/code-review/SKILL.md"): [POCOCK_SETUP],
    ("pocock", "skills/productivity/handoff/SKILL.md"): [
        POCOCK_NO_AUTO,
        (re.compile(r"naming which skills the next agent should call the Skill tool for\."),
         "naming which skills the next agent should load (`agylite skill load <upstream>/<name>`)."),
    ],
    # MP3 §2.3: ponytail-review leads engineering/review; Ponytail's slash command does not exist in Agylite (the router
    # and `agylite skill load ponytail/ponytail-review` invoke it). The review method itself is unchanged.
    ("ponytail", "skills/ponytail-review/SKILL.md"): [
        (re.compile(r'"is this over-engineered", /ponytail-review\.'), '"is this over-engineered".'),
    ],
    # MP4 §1.3: Taste v2.1's scripts run through the `agylite design taste` runtime (bundle paths, TASTE_SKILL_TMP,
    # the draw memory under ~/.agylite); "done" names agylite verify. Taste's look-and-fix loop and juror rubric stay.
    ("taste", "skills/taste-skill/SKILL.md"): [
        (re.compile(r"node <skill>/scripts/(draw|lint|inspect|scenes|assets)\.mjs"), r"agylite design taste \1"),
        (re.compile(r"4\. \*\*You look at what you made\.\*\* Screenshots at three widths, a juror's rubric, fix, look again\."),
         "4. **You look at what you made.** Run `agylite design taste inspect`, look at the screenshots, and fix every "
         "FAIL; then a juror's rubric, fix, look again. The task is complete only when `agylite verify` passes: tests, "
         "types, lint incl. `agylite design taste lint`, build, and `agylite design taste inspect` with 0 FAIL."),
    ],
    ("sysdesign", "skills/system-design/SKILL.md"): [
        SYSDESIGN_NOTE,
        (re.compile(r"This plugin is a wiki of composable parts\. (As each concern comes up in the loop,\n)"
                    r"\*\*invoke the focused skill\*\* \(via the Skill tool\)"),
         r"\1**load the focused skill** (`agylite skill load sysdesign/<name>`)"),
        (re.compile(r" — a self-contained\n  dark-theme HTML\+SVG generator that ships in this plugin \(no external\n"
                    r"  dependency\)\."), "."),
        (re.compile(r"^## Running it as a workflow\n.*?(?=^## )", re.M | re.S), ""),   # its /design command and agent
        SYSDESIGN_DIAGRAM,
    ],
    ("sysdesign", "skills/system-design/references/building-blocks-index.md"): [
        (re.compile(r"^## Entry points\n.*?(?=^## )", re.M | re.S), ""),
        (re.compile(r"This plugin is a wiki"), "This set is a wiki"),
        (re.compile(r"Render     architecture-diagram"), "Render     archify/archify     "),
    ],
    ("sysdesign", "skills/system-design/references/diagramming.md"): [
        (re.compile(r"\*\*The diagram engine for this plugin is .*?clear enough to draw\.", re.S),
         "Archify (`agylite skill load archify/archify`) draws the diagram. Hand off to it once the design is clear "
         "enough to draw."),
        (re.compile(r"^## Conventions \(handled.*?(?=^## )", re.M | re.S), ""),
        (re.compile(r"^## Optional collaborative mode\n.*\Z", re.M | re.S), ""),
        SYSDESIGN_DIAGRAM,
    ],
    ("sysdesign", "skills/system-design/references/worked-example-news-feed.md"): [SYSDESIGN_DIAGRAM],
    ("sysdesign", "skills/system-design/assets/design-doc-template.md"): [SYSDESIGN_DIAGRAM],
    **{("sysdesign", f"skills/{name}/SKILL.md"): [SYSDESIGN_NOTE, SYSDESIGN_DIAGRAM] for name in SYSDESIGN_BLOCKS},
    ("sysdesign", "skills/back-of-the-envelope/SKILL.md"): [   # upstream's unquoted ": " makes the header unreadable
        (re.compile(r"replication\): it carries"), "replication) - it carries"), SYSDESIGN_NOTE, SYSDESIGN_DIAGRAM],
    # Step 6 (doc 26).
    **{("evals", f"skills/{name}/SKILL.md"): [EVALS_NOTE] for name in EVALS_SKILLS},
    ("evals", "skills/eval-audit/SKILL.md"): [
        EVALS_NOTE,
        (re.compile(r" via an observability MCP server or local files\."), " as local files or exports."),
        (re.compile(r"Check whether the user has an observability MCP server connected.*?ask for local files: "),
         "Ask for local files or an export from the user's observability tool: "),
    ],
    ("pgaiguide", "skills/design-postgres-tables/SKILL.md"): [
        _note("this is for PostgreSQL. On another database keep the modelling rules (normalise, constraints, an index per "
              "real query) and take types and syntax from that engine: `agylite skill load ecc/mysql-patterns` for MySQL "
              "or MariaDB, its own documentation for the rest. A change to a table that holds data needs a migration: "
              "`agylite skill load ecc/database-migrations`."),
        (re.compile(r"FKs from partitioned tables not supported; use triggers\."),
         "FKs from partitioned tables work (PG11+), and so do FKs that reference them (PG12+)."),
        (re.compile(r"needs exact matching unique index \(partial indexes don't work\)\."),
         "needs a matching unique index. For a partial unique index repeat its condition: "
         "`ON CONFLICT (email) WHERE deleted_at IS NULL`."),
        (re.compile(r"volatile defaults \(e\.g\., `now\(\)`, `gen_random_uuid\(\)`\) rewrites entire table\. "
                    r"Non-volatile defaults are fast\."),
         "volatile defaults (e.g., `clock_timestamp()`, `gen_random_uuid()`) rewrites entire table. Non-volatile defaults, "
         "including `now()`, are fast (PG11+)."),
        (re.compile(r"  email TEXT NOT NULL UNIQUE,\n"), "  email TEXT NOT NULL,\n"),
    ],
    ("pgaiguide", "skills/pgvector-semantic-search/SKILL.md"): [
        _note("when users may only see some rows, the access filter belongs in the same query as the vector search, never "
              "after it. For the whole answer pipeline (chunks, prompts, citations) load `agylite context engineering/rag`."),
    ],
    ("pgaiguide", "skills/postgres-hybrid-text-search/SKILL.md"): [
        _note("its keyword half needs `pg_textsearch`, a prerelease that many hosted databases do not offer. The rank "
              "fusion below works the same with built-in full-text search: a GIN index on "
              "`to_tsvector('english', content)`, `websearch_to_tsquery` and `ts_rank_cd`."),
    ],
    ("ecc", "skills/docker-patterns/SKILL.md"): [
        (re.compile(r"^## Hardened CLI Installer Harnesses\n.*?(?=^## \.dockerignore$)", re.M | re.S), "")],
    ("ecc", "skills/i18n-sync/SKILL.md"): [
        (re.compile(r"^## Optional Locakit Reports\n.*?(?=^## Out of Scope$)", re.M | re.S), ""),
        (re.compile(r"^- Extracting hardcoded strings into locale files$", re.M),
         "- Extracting hardcoded strings into locale files (`agylite context engineering/i18n`)"),
        (re.compile(r"\n## Related\n.*\Z", re.S), ""),
    ],
    ("resend", "skills/email-best-practices/SKILL.md"): [
        _note("the code samples call Resend. Keep the provider the project already has and use its own SDK for the same "
              "steps. Never send to real people while testing: use the provider's test addresses or a local mail catcher.")],
    ("resend", "skills/email-best-practices/references/sending-reliability.md"): [
        (re.compile(r"new AbortSignal\.timeout"), "AbortSignal.timeout"),
        (re.compile(r"  headers: \{\n    'Idempotency-Key': idempotencyKey\n  \}\n"), "  idempotencyKey,\n"),
    ],
    ("resend", "skills/email-best-practices/references/webhooks-events.md"): [
        (re.compile(r"  // Return 200 immediately to acknowledge receipt\n.*?catch\(console\.error\);\n", re.S),
         "  const event = verify(req);          // step 2; answer 400 when it fails\n"
         "  await saveEvent(event);             // store or queue it first: a crash after 200 loses the event\n"
         "  res.status(200).send('OK');         // a worker processes the stored event\n"),
        (re.compile(r"app\.post\('/webhooks/resend', \(req, res\) => \{\n  try"),
         "// The signature covers the exact bytes received, so this route needs the raw body, not parsed JSON.\n"
         "app.post('/webhooks/resend', express.raw({ type: 'application/json' }), (req, res) => {\n  try"),
        (re.compile(r"JSON\.stringify\(req\.body\)"), "req.body.toString('utf8')"),
    ],
    ("resend", "skills/email-best-practices/references/list-management.md"): [
        (re.compile(r"suppressions\.findOne\(\{ email \}\)"), "suppressions.findOne({ email: email.toLowerCase() })")],
    ("lastmile", "plugin/skills/ship/SKILL.md"): [
        _note("the status board and the GitHub page checks are optional: offer them once on a first release and create them "
              "only on a yes. Commit and push only when the user asks. `/ship`, `/ship status` and `/ship sweep` mean the "
              "user asking for that in words."),
        (re.compile(r" \(plus an\nanimated page when The Last Mile Tools' ship-board skill is installed\)"), ""),
        (re.compile(r"; install it in GitHub projects, as `references/board\.md` says"),
         "; offer it in GitHub projects, as `references/board.md` says"),
        (re.compile(r"show the\n   table, and hand over the page too when the ship-board skill is installed\."),
         "show the\n   table."),
        (re.compile(r"^4\. Commit and push `store/status\.json` the way the project's rules say, and stop\.", re.M),
         "3. Stop."),
        (re.compile(r"^## The ship journal\n.*?(?=^## )", re.M | re.S), ""),
        (re.compile(r" Offer the search-pages skill if the site needs to be found\."), ""),
        (re.compile(r"Run the fact-check skill on the traps that apply, so\nthe rules are current, then check"),
         "Open the source link of each trap that applies, so\nthe rules are current, then check"),
        (re.compile(r" The see-it-work skill can smoke test every screen\."), ""),
        (re.compile(r"^- If the project keeps a screen history and .*?(?=^## )", re.M | re.S), "\n"),
        (re.compile(r"run the store-listing skill\. It picks keywords.*?If it is not\n  installed: write", re.S), "write"),
        (re.compile(r"^6\. If it would catch other apps.*?(?=^## )", re.M | re.S), "\n"),
        (re.compile(r"^- Add the final entry to `store/journal\.md`.*?(?=^- Tell)", re.M | re.S), ""),
    ],
    ("lastmile", "plugin/skills/ship/references/board.md"): [
        (re.compile(r" When a ship-board skill is\nalso installed.*?the terminal\.", re.S), ""),
        (re.compile(r"Commit it: it is the\nrelease's state, and the next session starts from it\."),
         "It is the\nrelease's state, and the next session starts from it."),
        (re.compile(r"^3\. \*\*If the ship-board skill is installed.*?(?=^4\. )", re.M | re.S), ""),
        (re.compile(r"^4\. \*\*Give the gist", re.M), "3. **Give the gist"),
        (re.compile(r"- \*\*Install it\*\* when the project is on GitHub and has no"),
         "- **Install it** when the user said yes, the project is on GitHub and has no"),
        (re.compile(r"exactly as it is, commit it with\n  the status file, and tell"),
         "exactly as it is, commit it with\n  the status file when the user asks for the commit, and tell"),
    ],
    ("lastmile", "plugin/skills/ship/references/rulebooks.md"): [
        (re.compile(r"\(if one will not load, use the fallbacks in the\nfact-check skill\)"),
         "(if one will not\nload, say so and search the store's current help pages)")],
    ("ecc", "skills/deployment-patterns/SKILL.md"): [
        (re.compile(r"# Railway: redeploy previous commit\nrailway up --commit <previous-sha>\n"),
         "# Railway: roll back to the previous deployment in the dashboard\n"),
        (re.compile(r"# Database: rollback migration \(if reversible\)\nnpx prisma migrate resolve --rolled-back <migration-name>\n"),
         "# Database: run the reviewed down migration, or ship a new forward migration that undoes the change.\n"
         "# `prisma migrate resolve --rolled-back` only edits Prisma's history; it does not change the schema.\n"),
    ],
    **{("threejs", f"skills/threejs-{name}/SKILL.md"): [THREE_NOTE] for name in THREE_SKILLS},
    ("threejs", "skills/threejs-fundamentals/SKILL.md"): [
        THREE_NOTE, (re.compile(r"^- `threejs-webxr`, `threejs-labels`, .*\n", re.M), "")],
    ("threejs", "skills/threejs-geometry/SKILL.md"): [
        THREE_NOTE, (re.compile(r"^- `threejs-labels`, `threejs-exporters` - .*\n", re.M), "")],
    ("threejs", "skills/threejs-interaction/SKILL.md"): [
        THREE_NOTE,
        (re.compile(r"^- `threejs-loaders`, `threejs-labels`, `threejs-webxr` - .*$", re.M),
         "- `threejs-loaders` - the models you make interactive")],
    ("threejs", "skills/threejs-asset-pipeline/SKILL.md"): [
        _note(_THREE + " `npx` downloads the tools below and runs them: ask before the first run, then pin them as dev "
              "dependencies. The `ktx` command is a system install; ask for that too."),
        (re.compile(r"^- `threejs-exporters` - .*\n", re.M), "")],
    ("threejs", "skills/threejs-postprocessing/SKILL.md"): [   # n8ao needs `postprocessing`; 6.39.6 accepts three <0.188.0 only
        THREE_NOTE,
        (re.compile(r", or install the third-party `n8ao` package and its `postprocessing` peer: .*?first pass of the chain\."),
         ". Do not add the `n8ao` package: it needs `postprocessing`, and version 6.39.6 of that does not accept three.js 0.188."),
        (re.compile(r"needs a baked aoMap or the n8ao package\."), "needs a baked aoMap."),
    ],
    ("uiuxpromax", ".claude/skills/ui-ux-pro-max/SKILL.md"): [
        (re.compile(r"\$\{CLAUDE_PLUGIN_ROOT\}/\.claude/skills/ui-ux-pro-max/scripts/"),
         f"{BUNDLE}/files/uiuxpromax/src/ui-ux-pro-max/scripts/"),
    ],
}


def applies(repo, path):
    return (repo, path) in REWRITES


def apply(repo, path, text):
    for pattern, replacement in REWRITES[(repo, path)]:
        text, count = pattern.subn(replacement, text)
        if count == 0:
            raise RewriteDrift(f"{repo}:{path}: pattern no longer matches upstream text: {pattern.pattern[:60]}")
    return text
