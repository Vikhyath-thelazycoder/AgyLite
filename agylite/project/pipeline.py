"""Product pipeline (Step 7, D-066): the stages that carry a product from one sentence to launch.

`config/pipeline.yaml` lists the stages and the plan phases each one uses. The current stage is read from the plan's
own statuses, so the two cannot disagree; `state.yaml` `pipeline` keeps only the pitch, the owner's approvals and an
unattended run. A project without that entry never reaches this module.
"""
import hashlib
import re
import subprocess
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

from ..paths import repo_root
from ..yamlcache import safe_load
from . import plan_index, reconcile, resume
from .lifecycle import DONE_STATES
from .state import load_state, now, update_state

CLOSED = DONE_STATES + ("INTENTIONALLY_DEFERRED",)
TAG = "[production]"
STARTED = ("READY_FOR_VERIFICATION", "IN_PROGRESS", "PARTIALLY_COMPLETE")
REVIEWED_FIRST = ("brief", "plan")     # stages with no plan phase: done when the owner approved them
FEATURE_STAGES = ("accounts", "features")


class PipelineError(ValueError):
    pass


def load(root: Path | None = None) -> dict:
    return safe_load(((root or repo_root()) / "config" / "pipeline.yaml").read_text(encoding="utf-8")) or {}


def problems(cfg, profiles, capabilities=()) -> list:
    """What is wrong with config/pipeline.yaml: every production phase in exactly one stage, known types and facets."""
    out, seen, ids = [], [], []
    types, facets = set(profiles["types"]), set(profiles["facets"])
    for s in cfg.get("stages") or []:
        sid = s.get("id")
        ids.append(sid)
        if not sid or not s.get("title"):
            out.append(f"stage {sid!r}: needs an id and a title")
        seen += s.get("phases") or []
        when = s.get("approve_when") or {}
        for name in [*(s.get("skip") or []), *(when.get("types") or [])]:
            if name not in types:
                out.append(f"{sid}: unknown product type {name}")
        out += [f"{sid}: unknown facet {f}" for f in when.get("facets") or [] if f not in facets]
        if set(s.get("phases") or []) != set(s.get("phase_names") or {}):
            out.append(f"{sid}: phase_names must name each of its phases")
        task = s.get("task")
        if task and (task.get("phase") not in (s.get("phases") or []) or not task.get("title") or not task.get("acceptance")):
            out.append(f"{sid}: its task needs one of the stage's phases, a title and an acceptance text")
        for cid in [s.get("capability"), *((task or {}).get("capabilities") or [])]:
            if cid and capabilities and cid not in capabilities:
                out.append(f"{sid}: unknown capability {cid}")
        if sid not in REVIEWED_FIRST and not s.get("capability"):
            out.append(f"{sid}: needs a capability")
    if tuple(ids[:2]) != REVIEWED_FIRST:
        out.append("the first two stages must be brief and plan")
    out += [f"duplicate {x}" for x in sorted({x for x in ids + seen if x and (ids + seen).count(x) > 1})
            if ids.count(x) > 1 or seen.count(x) > 1]
    out += [f"production phase {p['id']} is in no stage" for p in profiles["phases"] if p["id"] not in seen]
    run = cfg.get("run") or {}
    if not all(isinstance(run.get(k), (int, float)) and run[k] > 0 for k in ("max_tasks", "max_hours", "idle_turns")):
        out.append("run needs max_tasks, max_hours and idle_turns above 0")
    return out


# ── Stages, read from the plan ───────────────────────────────────────────────────────────────────────────────────
def _types(product):
    return {t for t in [(product or {}).get("type"), *((product or {}).get("also") or [])] if t}


def applies(stage, product, pitch="") -> bool:
    """False when every type of the product skips the stage, or the pitch says the app is private (`skip_words`)."""
    types = _types(product)
    if types and types <= set(stage.get("skip") or []):
        return False
    return not any(re.search(rf"\b{re.escape(w)}\b", (pitch or "").lower()) for w in stage.get("skip_words") or [])


def needs_approval(stage, product) -> bool:
    if not stage.get("approve"):
        return False
    when = stage.get("approve_when")
    return not when or bool(_types(product) & set(when.get("types") or [])
                            or set((product or {}).get("facets") or []) & set(when.get("facets") or []))


def stage_of(cfg, phase_name, active) -> str:
    """The stage a plan phase belongs to, by name; a skipped stage's phase goes to the next one, any other name is a
    feature phase."""
    from ..production.plan import _names
    keys = {p: p.replace("-", " ") for s in cfg["stages"] for p in s.get("phases") or []}
    order = [s["id"] for s in cfg["stages"]]
    for s in cfg["stages"]:
        if any(_names(phase_name, keys[p], keys.values()) for p in s.get("phases") or []):
            return next((sid for sid in order[order.index(s["id"]):] if sid in active), order[-1])
    return "features"


def _open_deps(row, statuses, phases):
    return [d for d in plan_index._list(row.get("depends", "")) if statuses.get(d, phases.get(d, "COMPLETED")) not in CLOSED]


def stages(project, state, index, cfg=None) -> list:
    """Every stage with its tasks: {id, title, state: done|current|todo|skipped, tasks, approve, approved, …}."""
    cfg = cfg or load()
    pipe, product = state["pipeline"], state.get("product")
    active = [s["id"] for s in cfg["stages"] if applies(s, product, pipe.get("pitch"))]
    tasks = {sid: [] for sid in active}
    for p in (index or {}).get("phases", []):
        tasks[stage_of(cfg, p["phase_name"], active)] += [
            {**t, "phase_id": p["phase_id"], "phase_name": p["phase_name"]} for t in p["tasks"]]
    out, current = [], None
    for s in cfg["stages"]:
        own = tasks.get(s["id"], [])
        approved = (pipe.get("approvals") or {}).get(s["id"])
        item = {"id": s["id"], "title": s["title"], "tasks": own, "approved": approved,
                "approve": s["approve"] if needs_approval(s, product) else None,
                "closed": sum(t["status"] in CLOSED for t in own)}
        first = s["id"] in REVIEWED_FIRST
        if not first and not own:       # nothing in the plan for it
            item["state"] = "skipped"
        elif item["closed"] == len(own) and (approved or not item["approve"]):
            item["state"] = "done"
        else:
            item["state"] = "todo" if current else "current"
            current = current or item
        out.append(item)
    # Until the plan is approved a stage without tasks is not skipped: its tasks may still be added.
    if not (pipe.get("approvals") or {}).get("plan"):
        for item in out:
            if item["state"] == "skipped" and item["id"] in active:
                item["state"] = "todo"
    return out


def current(rows):
    return next((s for s in rows if s["state"] == "current"), None)


def spec(cfg, stage_id) -> dict:
    return next(s for s in cfg["stages"] if s["id"] == stage_id)


def pending_questions(state) -> list:
    return [q for q in state.get("pending_questions") or [] if q not in (state.get("answers") or {})]


def waiting(state, rows):
    """What the owner has to do before work can go on: 'questions', 'approval', or None."""
    cur = current(rows)
    if pending_questions(state):
        return "questions"
    if cur and cur["approve"] and not cur["approved"] and cur["closed"] == len(cur["tasks"]):
        return "approval"
    return None


def next_task(project, state, index, rows):
    """The next open task of the current stage: a started one first, then the first whose dependencies are closed
    (production rules after the stage's own tasks of that phase), then a blocked one; None when the stage has none."""
    cur = current(rows)
    if not cur:
        return None
    open_ = [t for t in cur["tasks"] if t["status"] not in CLOSED]
    for status in STARTED:
        for t in open_:
            if t["status"] == status:
                return t
    statuses = {t["id"]: t["status"] for p in index["phases"] for t in p["tasks"]}
    phases = {p["phase_id"]: p["status"] for p in index["phases"]}
    ready = []
    for pid in dict.fromkeys(t["phase_id"] for t in open_):
        cells = {r["id"]: r for r in plan_index.task_rows(project, state, index, pid)}
        mine = [t for t in open_ if t["phase_id"] == pid and t["status"] != "BLOCKED"
                and not _open_deps(cells.get(t["id"], {}), statuses, phases)]
        ready += sorted(mine, key=lambda t: t["title"].startswith(TAG))
    return ready[0] if ready else open_[0] if open_ else None


def missing_approval(project, state, index, item_id):
    """The earlier stage whose approval is missing, when `item_id` (a task or phase) belongs to a later one."""
    rows = stages(project, state, index)
    phase = next((p["phase_id"] for p in index["phases"] if item_id in (p["phase_id"], *(t["id"] for t in p["tasks"]))), None)
    if phase is None:
        return None
    cfg = load()
    active = [s["id"] for s in cfg["stages"] if applies(s, state.get("product"), state["pipeline"].get("pitch"))]
    name = plan_index.phase(index, phase)["phase_name"]
    target = stage_of(cfg, name, active)
    for s in rows:
        if s["id"] == target:
            return None
        if s["approve"] and not s["approved"] and s["state"] != "skipped":
            return s
    return None


def next_step(project, state, index, rows=None) -> dict:
    """{step, why, command, stage, task, waiting}: `agylite next` for a project with a pipeline."""
    cfg = load()
    rows = rows or stages(project, state, index, cfg)
    cur = current(rows)
    if cur is None:
        return {"step": "The product is through every stage", "why": "every stage is done or skipped", "stage": None,
                "task": None, "waiting": None, "command": 'agylite plan reconcile "<the next request>"'}
    where = f"stage {[r['id'] for r in rows].index(cur['id']) + 1} of {len(rows)}, {cur['title']}"
    wait = waiting(state, rows)
    base = {"stage": cur["id"], "waiting": wait, "task": None}
    if wait == "questions":
        q = pending_questions(state)
        return {**base, "step": f"Answer the open question{'s' * (len(q) > 1)} {', '.join(q)}",
                "why": f"{where}: no task can start before they are answered",
                "command": f'agylite project answer {q[0]} "<answer>"' if q[0] != "product" else
                "agylite product set --type <type> [--facet …] [--market …]"}
    if wait == "approval":
        do = " ".join((spec(cfg, cur["id"]).get("do") or "").split())
        blockers = _open_blockers(project) if cur["id"] == "launch" else 0
        if blockers:
            return {**base, "waiting": None, "step": f"Close the {blockers} open production blockers",
                    "why": f"{where}: going live needs every blocker DONE or accepted in writing",
                    "command": "agylite production status"}
        return {**base, "step": do or f"Show the owner the result and ask them to approve {cur['approve']}",
                "why": f"{where}: it ends with the owner's approval of {cur['approve']}",
                "command": f'agylite pipeline approve {cur["id"]} --by "<who, when>"'}
    task = next_task(project, state, index, rows)
    if task["status"] == "BLOCKED":
        return {**base, "task": task, "step": f"Unblock {task['id']} {task['title']}",
                "why": f"{where}: it is blocked and nothing else in the stage can go on",
                "command": f"agylite plan show {task['phase_id']}"}
    verb, cmd = {"READY_FOR_VERIFICATION": ("Verify", f"agylite verify --task {task['id']}")}.get(
        task["status"], ("Finish" if task["status"] in STARTED else "Start", f"agylite pipeline task {task['id']}"))
    return {**base, "task": task, "step": f"{verb} {task['id']} {task['title']} (phase {task['phase_id']} {task['phase_name']})",
            "why": where, "command": cmd}


def _open_blockers(project) -> int:
    from ..production import plan
    return (plan.status(project) or {"open_blockers": 0})["open_blockers"]


MARKS = {"done": "✔", "current": "▶", "todo": " ", "skipped": "–"}


def status_lines(project, state, index) -> list:
    rows = stages(project, state, index)
    out = [f"Pipeline: {state['pipeline']['pitch']}"]
    for n, s in enumerate(rows, 1):
        note = []
        if s["tasks"]:
            note.append(f"{s['closed']}/{len(s['tasks'])} tasks")
        if s["approved"]:
            note.append(f"approved by {s['approved']['by']}")
        elif s["approve"] and s["state"] != "skipped":
            note.append(f"needs your approval of {s['approve']}")
        if s["state"] == "skipped":
            note = ["skipped"]
        out.append(f"{MARKS[s['state']]} {n:2} {s['title']}" + (f" ({', '.join(note)})" if note else ""))
    run = state["pipeline"].get("run")
    if run:
        out.append(run_line(run))
    step = next_step(project, state, index, rows)
    return out + [f"next: {step['step']}", f"command: {step['command']}"]


def session_lines(project, state, index) -> list:
    """Two or three lines for the session start."""
    step = next_step(project, state, index)
    run = state["pipeline"].get("run")
    return ([f"pipeline: {step['why']}", f"  next: {step['step'][:300]}"] + ([f"  {run_line(run)}"] if run else []))


# ── Start and approvals ──────────────────────────────────────────────────────────────────────────────────────────
def start(project, state, pitch):
    pitch = " ".join(pitch.split())
    if not pitch:
        raise PipelineError("say in one sentence what to build")
    if state.get("pipeline"):
        raise PipelineError("this project already has a pipeline: agylite pipeline status")

    def apply(s):
        s["pipeline"] = {"pitch": pitch, "started": now(), "approvals": {}, "run": None}
    return update_state(project, apply)


def _who_when(by):
    parts = [p.strip() for p in (by or "").split(",", 1)]
    if len(parts) != 2 or not all(parts) or any("<" in p for p in parts):
        raise PipelineError('--by needs who approved and when, for example --by "Asha, 2027-01-04"')
    return ", ".join(parts)


def approve(project, state, index, stage_id, by) -> list:
    """Record the owner's approval of the current stage; returns what was written because of it."""
    by = _who_when(by)
    if state["pipeline"].get("run"):
        raise PipelineError("an unattended run cannot approve a stage: end it with `agylite pipeline stop`, then ask the owner")
    cfg, rows = load(), stages(project, state, index)
    s = next((r for r in rows if r["id"] == stage_id), None)
    cur = current(rows)
    if s is None:
        raise PipelineError(f"no stage {stage_id} (one of: {', '.join(r['id'] for r in rows)})")
    if s["approved"]:
        raise PipelineError(f"{stage_id} is already approved ({s['approved']['by']})")
    if not cur or s["id"] != cur["id"]:
        raise PipelineError(f"{stage_id} is not the current stage" + (f" ({cur['id']} is)" if cur else ""))
    if not s["approve"]:
        raise PipelineError(f"{stage_id} needs no approval")
    if pending_questions(state):
        raise PipelineError(f"questions are still open: {', '.join(pending_questions(state))}")
    if s["closed"] < len(s["tasks"]):
        raise PipelineError(f"{len(s['tasks']) - s['closed']} tasks of {stage_id} are still open")
    if stage_id == "brief" and not (state.get("product") or {}).get("type"):
        raise PipelineError("the product type is unknown: agylite product set --type <type>")
    if stage_id == "plan":
        _check_features(project, state, index, rows)
    if stage_id == "launch" and _open_blockers(project):
        raise PipelineError(f"{_open_blockers(project)} production blockers are open: agylite production status")
    written = _write_documents(project, state, cfg) if stage_id == "brief" else []
    update_state(project, lambda st: st["pipeline"]["approvals"].__setitem__(stage_id, {"by": by, "at": now()}))
    return written


def _check_features(project, state, index, rows):
    """The plan can be approved when it has feature tasks and each one says how it is checked."""
    ids = {t["id"] for s in rows if s["id"] in FEATURE_STAGES for t in s["tasks"] if not t["title"].startswith(TAG)}
    if not ids:
        raise PipelineError('the plan has no feature task yet: agylite plan add-task <phase> "<feature>" --acceptance "…"')
    bare = [r["id"] for p in index["phases"] for r in plan_index.task_rows(project, state, index, p["phase_id"])
            if r["id"] in ids and r.get("acceptance", "").lower() in plan_index.EMPTY]
    if bare:
        raise PipelineError(f"these tasks have no acceptance criteria: {', '.join(bare)}")


def write_docs(project, names=None) -> list:
    """Copy the project document templates that are missing into docs/ (all of them, or `names`)."""
    docs, written = project.root / "docs", []
    docs.mkdir(exist_ok=True)
    for tpl in sorted((repo_root() / "templates" / "project-docs").glob("*.md")):
        dest = docs / tpl.name
        if dest.exists() or (names is not None and tpl.name not in names):
            continue
        dest.write_text(tpl.read_text(encoding="utf-8").replace("{{PROJECT_NAME}}", project.name)
                        .replace("{{DATE}}", date.today().isoformat()), encoding="utf-8")
        written.append(f"docs/{tpl.name}")
    return written


def _write_documents(project, state, cfg) -> list:
    """After the scope is approved: the documents, the plan phases in pipeline order, stage tasks, production rules."""
    from ..production import catalogue, plan as production
    product, pitch = state["product"], state["pipeline"]["pitch"]
    short = _types(product) <= set(cfg["docs"]["short_for"])
    written = write_docs(project, cfg["docs"]["short"] if short else None)
    index = plan_index.load_index(project, state)
    fresh = not any(p["tasks"] for p in index["phases"]) and len(index["phases"]) <= 1
    active = [s for s in cfg["stages"] if applies(s, product, pitch)]
    if fresh:       # an existing plan keeps its phases and their order
        for p in index["phases"]:
            text = reconcile._read_plan(project, state)
            reconcile._write_plan(project, state, text[:p["section"]["start"]] + text[p["section"]["end"]:])
            plan_index.load_index(project, state, rebuild=True)
        used = {r["phase"] for r in catalogue.select(product)["rules"]}
        for s in cfg["stages"]:
            for phase, name in (s.get("phase_names") or {}).items():
                always = s in active and (phase == "core" or (s.get("task") or {}).get("phase") == phase)
                if always or phase in used:
                    reconcile._add_phase(project, state, None, name)
    for s in active:
        task = s.get("task")
        if not task:
            continue
        index = plan_index.load_index(project, state, rebuild=True)
        if any(t["title"] == task["title"] for p in index["phases"] for t in p["tasks"]):
            continue
        name = s["phase_names"][task["phase"]]
        pid = next((p["phase_id"] for p in index["phases"] if p["phase_name"] == name), None) \
            or reconcile._add_phase(project, state, None, name)
        reconcile.add_task(project, state, None, pid, task["title"], capabilities=task.get("capabilities") or [],
                           acceptance=" ".join(task["acceptance"].split()))
    result = production.write(project, state, product)
    index = plan_index.load_index(project, state, rebuild=True)
    update_state(project, lambda st: st["plan"].__setitem__("current_phase", index.get("current_phase")))
    return written + [d for d in result["docs"] if d not in written]


# ── One task: its work order and its fix rounds ──────────────────────────────────────────────────────────────────
def find_task(index, task_id):
    for p in (index or {}).get("phases", []):
        for t in p["tasks"]:
            if t["id"].lower() == task_id.lower():
                return {**t, "phase_id": p["phase_id"], "phase_name": p["phase_name"]}
    raise PipelineError(f"no task {task_id} in the plan")


def task_stage(project, state, index, task) -> dict:
    cfg = load()
    active = [s["id"] for s in cfg["stages"] if applies(s, state.get("product"), state["pipeline"].get("pitch"))]
    return spec(cfg, stage_of(cfg, task["phase_name"], active))


def capabilities_for(project, state, index, task):
    """(the capability whose skill fits the task, whether the security reviewer checks it): the plan's Capabilities
    cell, else a routing rule that matches the title, else the stage's own capability."""
    from ..cli import _facts
    from ..routing import Router
    from ..registry.loader import load_cards
    stage = task_stage(project, state, index, task)
    cell = next(r for r in plan_index.task_rows(project, state, index, task["phase_id"]) if r["id"] == task["id"])
    named = [c for c in plan_index._list(cell.get("capabilities", "")) if c in load_cards()]
    route = Router().route(task["title"], project=_facts(project))
    routed = [c["id"] for c in route["capabilities"]] if route["method"].startswith("rules") else []
    if task["title"].startswith(TAG):
        routed = []
    lead = (named or routed[:1] or [stage["capability"]])[0]
    security = bool(stage.get("security_review")) or "engineering/security" in {*named, *routed}
    return lead, security


def fix_rounds(text, task_id) -> int:
    """Fix rounds recorded in the plan's change history since the task was last unblocked, so a new session cannot
    start the count again."""
    history = text[text.find(reconcile.HISTORY_HEADING):] if reconcile.HISTORY_HEADING in text else ""
    n = 0
    for line in history.splitlines():
        if re.match(rf"^\|[^|]*\| {re.escape(task_id)}: fix round \d+", line):
            n += 1
        elif re.match(rf"^\|[^|]*\| {re.escape(task_id)}: BLOCKED → ", line):
            n = 0
    return n


def fix(project, state, index, task_id, what) -> dict:
    """Send a task back with what must be fixed: round 1 and 2 are recorded in the plan, the next one blocks it."""
    task, what = find_task(index, task_id), " ".join((what or "").split())
    if not what:
        raise PipelineError("say what must be fixed")
    if task["status"] not in STARTED:
        raise PipelineError(f"{task['id']} is {task['status']}: only a started task can be sent back")
    limit = load()["fix_rounds"]
    done = fix_rounds(reconcile._read_plan(project, state), task["id"])
    if done >= limit:
        reconcile.set_status(project, state, index, task["id"], "BLOCKED")
        reconcile.note(project, state, f"{task['id']} still fails after {limit} fix rounds: {what}")
        return {"task": task["id"], "round": done, "blocked": True}
    if task["status"] != "IN_PROGRESS":
        reconcile.set_status(project, state, index, task["id"], "IN_PROGRESS")
    reconcile.note(project, state, f"{task['id']}: fix round {done + 1} of {limit}: {what}")
    return {"task": task["id"], "round": done + 1, "blocked": False}


def rules_left(project, task) -> list:
    """The register rows a production-rules task still has to settle; [] for any other task."""
    from ..production import plan as production
    if not task["title"].startswith(TAG):
        return []
    return production.open_rows(project, task["title"][len(TAG):].split(" rules:")[0].strip())


def order_lines(project, state, index, task) -> list:
    """The work order's facts: task, acceptance, dependencies, for a rules task the next open rules, and past fixes."""
    cell = next(r for r in plan_index.task_rows(project, state, index, task["phase_id"]) if r["id"] == task["id"])
    title = task["title"]
    out = []
    if title.startswith(TAG):       # its rule list can be 70 ids long: name one module's open rules at a time
        name = title[len(TAG):].split(" rules:")[0].strip()
        rows = rules_left(project, task)
        title = f"{TAG} {name} rules"
        out.append(f"Open rules: {len(rows)} left in docs/PRODUCTION_READINESS.md. Do these now, then the next module; "
                   "the task is done when none is left:" if rows else
                   "Open rules: none left; verify and close the task.")
        module = rows[0]["id"].rpartition("-")[0] if rows else None
        now_ = [r for r in rows if r["id"].rpartition("-")[0] == module][:10]
        out += [f"- {r['id']} {r['requirement']} (test: {r['test']})" for r in now_]
        if module:
            out.append(f"Rule text: `agylite production rules --module {module}`. Set a row to DONE with its file and test, "
                       "N/A with the reason, or IN_PROGRESS when it can only be tested after a later task (name that task).")
    else:
        out.append(f"Acceptance: {cell.get('acceptance') or '—'}")
    deps = plan_index._list(cell.get("depends", ""))
    if deps:
        out.append(f"Depends on: {', '.join(deps)}")
    text = reconcile._read_plan(project, state)
    out += [f"Fix now: {m}" for m in re.findall(rf"^\|[^|]*\| {re.escape(task['id'])}: fix round \d+ of \d+: (.*) \|$",
                                                text, re.M)[-1:] if fix_rounds(text, task["id"])]
    return [f"Task {task['id']}: {title} (phase {task['phase_id']} {task['phase_name']}, {task['status']})", *out]


# ── Unattended run ───────────────────────────────────────────────────────────────────────────────────────────────
def _utc(text):
    return datetime.fromisoformat(text)


def closed_count(index) -> int:
    return sum(t["status"] in DONE_STATES for p in index["phases"] for t in p["tasks"])


def run_line(run) -> str:
    return (f"unattended run {run['id']} since {run['started']}: at most {run['max_tasks']} tasks, until {run['deadline']} "
            "(`agylite pipeline stop` ends it)")


def fingerprint(project, state) -> str:
    """Changes when the plan, the rule register or the last verification changed: the run made progress."""
    h = hashlib.sha256(repr((state.get("verification") or {}).get("last")).encode())
    for path in (plan_index.plan_file(project, state), project.root / "docs" / "PRODUCTION_READINESS.md"):
        if path.is_file():
            h.update(path.read_bytes())
    return h.hexdigest()[:16]


def _git(project, *args):
    return subprocess.run(["git", "-C", str(project.root), *args], capture_output=True, text=True, timeout=20)


def auto(project, state, index, max_tasks=None, hours=None) -> dict:
    """Start an unattended run on its own local branch; refused where only the owner can go on."""
    import secrets
    if state["pipeline"].get("run"):
        raise PipelineError("an unattended run is already active: " + run_line(state["pipeline"]["run"]))
    limits = load()["run"]
    max_tasks, hours = limits["max_tasks"] if max_tasks is None else max_tasks, limits["max_hours"] if hours is None else hours
    if max_tasks < 1 or not 0 < hours <= 24:
        raise PipelineError("--tasks must be at least 1 and --hours between 0 and 24")
    why = stop_reason(project, state, index)
    if why:
        raise PipelineError(f"nothing to run unattended: {why}")
    started = datetime.now(timezone.utc)
    branch = None
    if _git(project, "rev-parse", "--is-inside-work-tree").stdout.strip() == "true":
        branch = _git(project, "branch", "--show-current").stdout.strip()
        if not branch.startswith("agylite/auto-"):
            branch = f"agylite/auto-{started:%Y%m%d-%H%M%S}"
            made = _git(project, "switch", "-c", branch)
            if made.returncode:
                raise PipelineError(f"could not create the branch {branch}: {made.stderr.strip()}")
    run = {"id": f"run-{secrets.token_hex(4)}", "started": started.isoformat(timespec="seconds"),
           "deadline": (started + timedelta(hours=hours)).isoformat(timespec="seconds"), "max_tasks": max_tasks,
           "closed_before": closed_count(index), "session": None, "idle": 0, "branch": branch,
           "fingerprint": fingerprint(project, state)}
    update_state(project, lambda s: s["pipeline"].__setitem__("run", run))
    return run


def stop_reason(project, state, index, at=None):
    """Why an unattended run has to stop here, or None. Without a run: why one cannot start."""
    run = state["pipeline"].get("run")
    rows = stages(project, state, index)
    if run:
        if (at or datetime.now(timezone.utc)) >= _utc(run["deadline"]):
            return "the time limit is reached"
        n = closed_count(index) - run["closed_before"]
        if n >= run["max_tasks"]:
            return f"the task limit is reached ({n} of {run['max_tasks']})"
    wait = waiting(state, rows)
    cur = current(rows)
    if wait == "questions":
        return f"the owner has to answer: {', '.join(pending_questions(state))}"
    if wait == "approval":
        return f"the stage {cur['title']} waits for the owner's approval of {cur['approve']}"
    if cur is None:
        return "every stage is done"
    blocked = [t["id"] for t in cur["tasks"] if t["status"] == "BLOCKED"]
    if blocked:
        return f"{', '.join(blocked)} is blocked and needs the owner"
    return None


def end_run(project, state, index, reason) -> dict | None:
    """End the run and leave a handoff that says why; None when no run is active."""
    run = (state.get("pipeline") or {}).get("run")
    if not run:
        return None
    n = closed_count(index) - run["closed_before"] if index else 0
    last = {"id": run["id"], "started": run["started"], "ended": now(), "tasks": n, "reason": reason, "branch": run["branch"]}

    def apply(s):
        s["pipeline"].update(run=None, last_run=last)
    state = update_state(project, apply)
    step = next_step(project, state, index)
    left = sum(t["status"] not in CLOSED for p in index["phases"] for t in p["tasks"])
    resume.write_handoff(project, done=f"unattended run finished {n} task{'s' * (n != 1)}"
                         + (f" on the branch {run['branch']} (not pushed)" if run["branch"] else ""),
                         left=f"it stopped because {reason}; {left} tasks are open", next=step["step"],
                         session_id=run["session"])
    return last


def owns(run, data) -> bool:
    """Is this hook event from the session that started the run? The run's id was printed there, so it is in that
    session's own transcript; every other session in the same project is left alone."""
    if run.get("session"):
        return run["session"] == data.get("session_id")
    try:
        return run["id"].encode() in Path(data["transcript_path"]).read_bytes()
    except (KeyError, OSError, TypeError):
        return False


def on_stop(project, state, index, data):
    """Stop hook while a run is active: ('go', None) to continue, ('end', last run) when it ended, None to stay out."""
    run = state["pipeline"]["run"]
    if data.get("agent_id") or not owns(run, data):
        return None
    if any(t.get("status") == "running" for t in data.get("background_tasks") or []):
        return None         # the session wakes up by itself when that work reports back
    reason = stop_reason(project, state, index)
    mark = fingerprint(project, state)
    idle = 0 if mark != run["fingerprint"] else run["idle"] + 1
    if not reason and idle >= load()["run"]["idle_turns"]:
        reason = f"{idle} turns passed without progress"
    if reason:
        return "end", end_run(project, state, index, reason)
    update_state(project, lambda s: s["pipeline"]["run"].update(session=data.get("session_id"), idle=idle, fingerprint=mark))
    return "go", None


def active_state(project):
    """The project's state when it has a pipeline, else None."""
    state = load_state(project)
    return state if state and state.get("pipeline") else None
