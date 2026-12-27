"""MP2 Tier 1 harness: real headless Claude Code sessions, three arms, the pilot's isolation (AUDIT_REPORT §9).

Every session: `claude -p --setting-sources project,local --strict-mcp-config` (no user plugins, no MCP) in a fresh
workspace outside any git repository. Arms:
- baseline  — nothing extra
- upstream  — the upstream the way its authors benchmark it (a plugin via --plugin-dir, Addy's --append-system-prompt,
  or project skills copied into the workspace's .claude/skills)
- agylite   — this checkout via --plugin-dir, with its own AGYLITE_HOME (the installed bundle and runtimes linked, no
  `core`), so `bin/agylite` runs this checkout's code and its events stay out of ~/.agylite
Isolation is verified from the stream-json `init` event, never assumed. Paid sessions need `--yes-spend`.
"""
import json
import os
import re
import shutil
import subprocess
import tempfile
import time
from dataclasses import dataclass, field
from pathlib import Path

from ...paths import agylite_home, repo_root

BUILTIN_SOURCE = "@builtin"
DEFAULT_MODEL = "claude-opus-5-5"


class SpendRefused(RuntimeError):
    pass


class IsolationError(RuntimeError):
    pass


class UsageLimit(RuntimeError):
    """The host refused the session (5-hour session limit, weekly cap, rate limit, rejected token): stop the run,
    never grade it."""


# The host's refusal is one short line; an agent's answer about rate limiting (HTTP 429, "rate limit") is not one.
LIMIT_REPLY = re.compile(r"^\s*(?:You've hit your (?:session|weekly|usage|daily) limit|Claude (?:AI )?usage limit reached|"
                         r"API Error: 429\b.*rate_limit_error|"
                         # a rejected token (e.g. a bad CLAUDE_CODE_OAUTH_TOKEN paste): every later cell would fail too
                         r"Failed to authenticate\. API Error: 401\b|Invalid auth token\b)", re.I)
LIMIT_REPLY_MAX = 300


def is_usage_limit(text) -> bool:
    return bool(text) and len(text) <= LIMIT_REPLY_MAX and bool(LIMIT_REPLY.search(text))


@dataclass
class ArmSetup:
    """How one arm differs: extra CLI args, env, files copied into the workspace, expected non-builtin plugins."""
    name: str
    args: list = field(default_factory=list)
    env: dict = field(default_factory=dict)
    plugins: tuple = ()           # expected plugin names besides Claude Code's builtins
    project_skills: tuple = ()    # skill folders copied into <workspace>/.claude/skills/
    reads: tuple = ()             # skill sources outside the workspace this arm's skill itself uses (C3-2)


def fresh_workspace(prefix: str) -> Path:
    """A new directory outside any git repository (Claude Code shows a repo's branch and commits to the model)."""
    ws = Path(tempfile.mkdtemp(prefix=f"agy-q-{prefix}-"))
    probe = subprocess.run(["git", "rev-parse", "--show-toplevel"], cwd=ws, capture_output=True, text=True)
    if probe.returncode == 0:
        raise IsolationError(f"workspace {ws} is inside git repo {probe.stdout.strip()}")
    return ws


def agylite_home_for(run_dir: Path) -> Path:
    """A per-run engine home: the installed bundles and runtimes linked read-only, no `core` (so the plugin's launcher
    runs this checkout's source), its own projects/cache/events."""
    home = run_dir / "agylite-home"
    home.mkdir(parents=True, exist_ok=True)
    real = agylite_home()
    pinned = run_dir / "bundle.txt"   # MP6: a candidate bundle under test becomes this home's `current`
    if pinned.is_file() and not (home / "bundles").exists():
        # C1-6: a copy, not a link: a candidate built in a session scratchpad was gone after a reboot, and with it the
        # run's bundle (the content-addressed id makes the copy the same bundle).
        src = Path(pinned.read_text(encoding="utf-8").strip())
        (home / "bundles").mkdir()
        shutil.copytree(src, home / "bundles" / src.name, symlinks=True)
        (home / "bundles" / "current").symlink_to(src.name)
    for name in ("bundles", "runtimes", "staging"):
        link = home / name
        if (real / name).exists() and not link.exists():
            link.symlink_to(real / name)
    return home


SNAPSHOT_SKIP = {".git", ".staging", "new", "__pycache__", ".agylite", "node_modules"}


def plugin_snapshot(run_dir: Path) -> Path:
    """A frozen copy of this checkout for one run, so editing the checkout while paid sessions run never changes the
    arm under test; the commit and dirty state are recorded next to it."""
    snap = run_dir / "agylite-plugin"
    if not snap.is_dir():
        shutil.copytree(repo_root(), snap, ignore=lambda d, names: [n for n in names if n in SNAPSHOT_SKIP])
        head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=repo_root(), capture_output=True, text=True).stdout.strip()
        dirty = subprocess.run(["git", "status", "--porcelain"], cwd=repo_root(), capture_output=True, text=True).stdout
        (run_dir / "agylite-plugin.json").write_text(json.dumps({"commit": head, "dirty": bool(dirty.strip())}),
                                                     encoding="utf-8")
    return snap


def agylite_arm(run_dir: Path, python: str | None = None) -> ArmSetup:
    home = agylite_home_for(run_dir)
    env = {"AGYLITE_HOME": str(home), "AGYLITE_NO_AUTO_UPDATE": "1", "AGYLITE_PLUGIN_SOURCE": "1"}
    if python:
        env["AGYLITE_PYTHON"] = python
    return ArmSetup("agylite", args=["--plugin-dir", str(plugin_snapshot(run_dir))], env=env, plugins=("agylite",))


def base_cmd(model: str | None) -> list:
    return ["claude", "-p", "--verbose", "--output-format", "stream-json", "--setting-sources", "project,local",
            "--strict-mcp-config", "--model", model or DEFAULT_MODEL]


def check_isolation(trace_lines, arm: ArmSetup) -> dict:
    """The session's `init` event lists exactly the arm's plugins (plus builtins), only their namespaced skills, and
    no MCP servers. Returns the init facts; raises IsolationError on a mismatch."""
    init = None
    for line in trace_lines:
        try:
            e = json.loads(line)
        except ValueError:
            continue
        if e.get("type") == "system" and e.get("subtype") == "init":
            init = e
            break
    if init is None:
        raise IsolationError("no init event in the trace")
    plugins = sorted(p["name"] for p in init.get("plugins") or [] if not str(p.get("source", "")).endswith(BUILTIN_SOURCE))
    if plugins != sorted(arm.plugins):
        raise IsolationError(f"arm {arm.name}: plugins {plugins} != expected {sorted(arm.plugins)}")
    spaces = sorted({s.split(":", 1)[0] for s in init.get("skills") or [] if ":" in s})
    if set(spaces) - set(arm.plugins):
        raise IsolationError(f"arm {arm.name}: skills from unexpected plugins {sorted(set(spaces) - set(arm.plugins))}")
    if init.get("mcp_servers"):
        raise IsolationError(f"arm {arm.name}: MCP servers present {[m.get('name') for m in init['mcp_servers']]}")
    return {"model": init.get("model"), "claude_code_version": init.get("claude_code_version"), "plugins": plugins,
            "skills": len(init.get("skills") or [])}


# Skill sources outside a workspace (C3-2): a no-skill cell that reads one is not a no-skill cell.
def skill_sources() -> list:
    from .suites import upstreams_dir
    claude, home = Path.home() / ".claude", agylite_home()
    # only the engine home's skill-bearing folders: user data there (youtube/voice.md, projects) is not a skill
    return [upstreams_dir(), claude / "plugins", claude / "skills", repo_root() / ".staging", repo_root() / "new",
            *(home / d for d in ("bundles", "benchmarks/candidates", "benchmarks/quality", "core", "src", "staging",
                                 "runtimes"))]   # benchmarks/quality: other runs' answers are off limits too


def _under(p: Path, root: Path) -> bool:
    return p == root or root in p.parents


def allowed_reads(arm: ArmSetup, workspace: Path) -> list:
    """What the arm itself uses: its workspace, plugin dirs, copied skills, declared reads and its engine home."""
    paths = [Path(workspace), *map(Path, arm.reads), *map(Path, arm.project_skills)]
    args = list(arm.args)
    paths += [Path(args[i + 1]) for i, a in enumerate(args[:-1]) if a == "--plugin-dir"]
    home = arm.env.get("AGYLITE_HOME")
    if home and Path(home).is_dir():   # the per-run home links the real bundles/runtimes (agylite_home_for)
        paths.append(Path(home))
        for p in Path(home).iterdir():
            if p.is_symlink():
                paths.append(p)
            elif p.is_dir():
                paths += [q for q in p.iterdir() if q.is_symlink()]
    return [p.resolve() for p in paths]


def skill_source_denies(arm: ArmSetup, workspace: Path) -> list:
    """Read rules (Claude Code applies them to Grep and Glob too) hiding every skill source the arm does not use.
    shortcut: Bash can still read them, so skill_source_reads checks the trace; switch to a temporary HOME if leaks
    keep invalidating cells."""
    allowed, rules = allowed_reads(arm, workspace), []
    for root in (r.resolve() for r in skill_sources()):
        if not any(_under(a, root) for a in allowed):
            rules.append(f"Read(/{root}/**)")
        elif root not in allowed and root.is_dir():
            rules += [f"Read(/{c}/**)" for c in sorted(root.iterdir()) if c.is_dir()
                      and not any(_under(a, c.resolve()) or _under(c.resolve(), a) for a in allowed)]
    return rules


PATH_TOKEN = re.compile(r"(?<![\w.~/-])(?:~|/)[^\s'\"`;|&<>(){}*?$]*")
SEARCH_CMD = re.compile(r"(?:^|[\s;|&(])(?:find|rg|fd|locate|mdfind|tree|grep\s+-\w*[rR]|ls\s+-\w*R)\b")


def skill_source_reads(trace_lines, arm: ArmSetup, workspace: Path) -> list:
    """Tool calls that read a skill source the arm does not use, or search a folder that holds one."""
    roots = [r.resolve() for r in skill_sources()]
    allowed = allowed_reads(arm, workspace)
    hits = set()
    for line in trace_lines:
        try:
            e = json.loads(line)
        except ValueError:
            continue
        if e.get("type") != "assistant":
            continue
        for c in (e.get("message") or {}).get("content") or []:
            if c.get("type") != "tool_use":
                continue
            inp, name = c.get("input") or {}, c.get("name")
            search = name in ("Glob", "Grep") or (name == "Bash" and SEARCH_CMD.search(inp.get("command") or ""))
            for key in ("file_path", "path", "notebook_path", "command"):
                for tok in PATH_TOKEN.findall(str(inp.get(key) or "")):
                    p = Path(os.path.expanduser(tok)).resolve()
                    if any(_under(p, a) for a in allowed):
                        continue
                    # a search over a folder holding the arm's own sources (AgyLite looking for its bundle) is not a
                    # leak by itself; reading another source from what it finds still is
                    own = any(_under(a, p) for a in allowed)
                    if any(_under(p, r) for r in roots) or (search and not own and any(_under(r, p) for r in roots)):
                        hits.add(f"{name} {tok}")
    return sorted(hits)[:10]


EDIT_TOOLS = {"Write", "Edit", "MultiEdit", "NotebookEdit"}


def summarize_trace(trace_lines) -> dict:
    """Cost, time, turns, tool calls and Agylite usage from a stream-json trace. `asked`: no file edited and the
    answer ends on a question (C1-9)."""
    out = {"cost": None, "duration_ms": None, "turns": None, "agylite_calls": [], "tool_calls": 0, "skill_loads": [],
           "edits": 0, "asked": False}
    for line in trace_lines:
        try:
            e = json.loads(line)
        except ValueError:
            continue
        if e.get("type") == "assistant":
            for c in (e.get("message") or {}).get("content") or []:
                if c.get("type") != "tool_use":
                    continue
                out["tool_calls"] += 1
                cmd = (c.get("input") or {}).get("command", "")
                if c.get("name") == "Bash" and "agylite" in cmd:
                    out["agylite_calls"].append(cmd[:200])
                if c.get("name") == "Skill":
                    out["skill_loads"].append((c.get("input") or {}).get("skill"))
                if c.get("name") in EDIT_TOOLS:
                    out["edits"] += 1
        elif e.get("type") == "result":
            text = e.get("result") or ""
            # last 3 paragraphs: Ponytail's closing skipped/risk lines follow the question (C1-9)
            tail = [x for x in text.strip().split("\n\n") if x.strip().strip("-*_ ")][-3:]
            # a session that waits for a background agent ends more than once: cost is a running total, these are not
            for key, part in (("duration_ms", e.get("duration_ms")), ("turns", e.get("num_turns"))):
                if part is not None:
                    out[key] = (out[key] or 0) + part
            out.update(cost=e.get("total_cost_usd"),
                       result=text[:4000], asked=any("?" in x for x in tail))
    out["asked"] = out["asked"] and out["edits"] == 0
    return out


def run_session(prompt: str, workspace: Path, arm: ArmSetup, *, model=None, allowed_tools=None, permission_mode="acceptEdits",
                append_system=None, timeout=900, extra_args=(), out_dir: Path | None = None, label="session") -> dict:
    """One paid session. The trace is stored gzipped under `out_dir` (outside the repo)."""
    import gzip
    for skill in arm.project_skills:
        dest = workspace / ".claude" / "skills" / Path(skill).name
        shutil.copytree(skill, dest, dirs_exist_ok=True)
    cmd = base_cmd(model) + ["--permission-mode", permission_mode] + list(arm.args) + list(extra_args)
    # Artifact: a page task published to claude.ai from outside the workspace leaves nothing to measure (R1-3)
    cmd += ["--disallowedTools", ",".join(["Artifact", *skill_source_denies(arm, workspace)])]
    if allowed_tools:
        cmd += ["--allowedTools", allowed_tools]
    if append_system:
        cmd += ["--append-system-prompt", append_system]
    env = {**os.environ, "CLAUDE_CODE_DISABLE_AUTO_MEMORY": "1", **arm.env}
    if not real_home():   # the token passes through os.environ, never a file
        env["HOME"] = str(session_home(arm, label, out_dir))
    t0 = time.time()
    try:
        proc = subprocess.run(cmd, input=prompt, text=True, capture_output=True, cwd=workspace, env=env, timeout=timeout)
        stdout, killed = proc.stdout, False
    except subprocess.TimeoutExpired as exc:
        stdout, killed = (exc.stdout or b"").decode() if isinstance(exc.stdout, bytes) else (exc.stdout or ""), True
    lines = stdout.splitlines()
    rec = {"label": label, "arm": arm.name, "wall_s": round(time.time() - t0, 1), "killed": killed,
           "workspace": str(workspace)}
    try:
        rec["init"] = check_isolation(lines, arm)
    except IsolationError as exc:
        rec["isolation_error"] = str(exc)
    leaks = skill_source_reads(lines, arm, workspace)
    if leaks and not rec.get("isolation_error"):
        rec["isolation_error"] = f"arm {arm.name} read a skill source it does not use: {'; '.join(leaks)}"
    rec.update(summarize_trace(lines))
    if out_dir is not None:
        out_dir.mkdir(parents=True, exist_ok=True)
        with gzip.open(out_dir / f"{label}.trace.jsonl.gz", "wt", encoding="utf-8") as f:
            f.write(stdout)
    if is_usage_limit(rec.get("result")):
        raise UsageLimit(rec["result"][:200])
    if killed or "result" not in rec:   # S5-1: a cut-off session left a half-built workspace; never score it
        rec["error"] = f"session cut off ({'timeout' if killed else 'no result event'}) after {rec['wall_s']} s"
    rec["_trace"] = stdout
    return rec


def session_home(arm: ArmSetup, label: str, out_dir: Path | None) -> Path:
    """C3-2 option 1 (owner 2026-11-10): every session runs in its own HOME (`<run_dir>/home/<label>`), so `~` reaches
    no skill source, plugin or user file (the archify leaks were Bash reads Read deny rules cannot stop; C3-9: the
    owner's ~/.agylite/youtube/voice.md). Only the home paths the arm declares in `reads` are linked in."""
    home = (Path(out_dir).parent / "home" / label) if out_dir else Path(tempfile.mkdtemp(prefix="agy-home-"))
    home.mkdir(parents=True, exist_ok=True)
    real = Path.home()
    for p in map(Path, arm.reads):
        if _under(p, real) and p.exists():
            dest = home / p.relative_to(real)
            if not dest.exists() and not dest.is_symlink():
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.symlink_to(p)
    return home


TOKEN = "CLAUDE_CODE_OAUTH_TOKEN"


def real_home() -> bool:
    """AGYLITE_BENCH_HOME=real: sessions run in the owner's logged-in HOME (no token needed), as Phase 9 did; the Read
    deny rules and the skill-source leak check (C3-2) still apply, so a leaking cell is invalid, not hidden. For suites
    whose no-skill arm leaked through Bash (diagram-archify), keep the per-session HOME."""
    return os.environ.get("AGYLITE_BENCH_HOME", "").lower() == "real"


def require_token():
    """Claude Code is logged out in a session's own HOME, so paid sessions need the owner's token in the shell."""
    if real_home():
        return
    token = os.environ.get(TOKEN, "")
    if token and (len(token) < 40 or not token.isascii() or any(c.isspace() for c in token)):
        # 2026-11-12: a pasted placeholder (17 chars with "…") failed every cell; say so before any session starts
        raise SpendRefused(f"{TOKEN} does not look like a token ({len(token)} characters"
                           f"{', not plain ASCII' if not token.isascii() else ''}): paste the whole line "
                           "`claude setup-token` printed, without quotes, brackets or `…`")
    if not token:
        raise SpendRefused(f"every paid session runs in its own HOME, where Claude Code is logged out: run "
                           f"`claude setup-token` once and `export {TOKEN}=…` in this shell (never in a file)")


JUDGE_USD = [0.0]   # running total of this process; tier1 records what each cell and the final judging added


def judge_call(prompt: str, *, model=None, cwd=None, tools=None, timeout=600) -> str:
    """One grader or judge call without plugins or MCP; its cost is added to JUDGE_USD."""
    raw = subprocess.run(["claude", "-p", "--setting-sources", "project,local", "--strict-mcp-config", "--output-format", "json",
                          "--model", model or DEFAULT_MODEL, *(["--allowedTools", tools] if tools else [])],
                         input=prompt, text=True, capture_output=True, cwd=cwd, timeout=timeout).stdout
    out = raw
    try:
        reply = json.loads(raw)
        if isinstance(reply, dict) and "result" in reply:
            out = reply["result"] or ""
            JUDGE_USD[0] += reply.get("total_cost_usd") or 0
    except ValueError:
        pass
    if is_usage_limit(out):
        raise UsageLimit(out.strip()[:200])
    return out


def ask(prompt: str, *, model=None, timeout=600) -> str:
    """A plain one-shot model call (graders, judges), in an empty directory."""
    with tempfile.TemporaryDirectory() as d:
        return judge_call(prompt, model=model, cwd=d, timeout=timeout)


def require_spend(yes_spend: bool, sessions: int, max_sessions: int | None):
    if not yes_spend:
        raise SpendRefused(f"{sessions} paid sessions planned; pass --yes-spend to run them (or --dry-run to see them)")
    if max_sessions is not None and sessions > max_sessions:
        raise SpendRefused(f"{sessions} sessions planned > --max-sessions {max_sessions}")


def agylite_usage(home: Path, workspace: Path) -> dict:
    """What Agylite did in one session, from the arm's own event log: prompt routes, context loads, unmatched."""
    counts = {"prompt_routed": 0, "context_loaded": 0, "route_unmatched": 0, "capabilities_selected": 0,
              "sessions": 0, "engines": []}
    target = str(Path(workspace).resolve())
    for log in Path(home).glob("projects/*/events/*.jsonl"):
        lines = log.read_text(encoding="utf-8").splitlines()
        events = [json.loads(x) for x in lines if x.strip()]
        roots = {str(Path(e["details"].get("root", "")).resolve()) for e in events
                 if e["event"] == "SESSION_STARTED" and e.get("details", {}).get("root")}
        if target not in roots:
            continue
        for e in events:
            key = e["event"].lower()
            if key in counts and key not in ("sessions", "engines"):
                counts[key] += 1
            if e["event"] == "PROMPT_ROUTED":   # C1-8: the engine has no CAPABILITIES_SELECTED event; routes carry them
                counts["capabilities_selected"] += len(e.get("capabilities") or [])
            if e["event"] == "SESSION_STARTED":
                counts["sessions"] += 1
                counts["engines"].append(e.get("details", {}).get("engine"))
    return counts


def engine_error(usage: dict, snapshot: Path):
    """None when every session in the workspace ran the snapshot under test (C1-1); else why the cell is invalid."""
    if not usage.get("sessions"):
        return "the AgyLite engine never started in this workspace (no SESSION_STARTED)"
    want = str(Path(snapshot).resolve())
    wrong = [e for e in usage.get("engines") or [] if not e or str(Path(e).resolve()) != want]
    if wrong:
        return f"engine {wrong[0] or 'without an engine field (an older install)'} is not the snapshot {want}"
    return None
