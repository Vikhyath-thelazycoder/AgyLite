"""MP2 Tier 1: run a suite's cells in three arms, score with the upstream's own instrument, compute retained gain.

Spend control: `dry_run` prints the session matrix; without `yes_spend` no paid session starts; `max_sessions` caps
the run. Runs alternate arm order per run index; one session at a time. Traces stay under ~/.agylite/benchmarks/.
A usage-limit or rate-limit reply stops the run (report `stopped`, `resume`); `resume=<run dir>` keeps that run's
valid records and runs only the cells still missing. `reuse_from=<run dir>` starts a new run that copies that run's
valid cells for every arm not in `arms` (IMPLEMENTATION_PLAN §2.4: never re-run an unchanged configuration), so a new
AgyLite build re-runs only the AgyLite arm and whatever the earlier run lacks. To compare two AgyLite versions, run each
with `judge=False`, then `judge_runs(old, new)`: one blind judge sees both versions' pages of a task side by side.
"""
import json
from datetime import datetime, timezone
from pathlib import Path

from ...paths import agylite_home, current_bundle
from . import harness, scoring, suites

ARMS = ("baseline", "upstream", "agylite")


def plan(suite: str, arms=ARMS, runs=1, tasks=None):
    cfg = suites.load_suite(suite)
    mod = suites.module(cfg)
    cells = [c for c in mod.cells(cfg) if not tasks or c["task"] in tasks]
    matrix = []
    for r in range(runs):
        order = list(arms) if r % 2 == 0 else list(reversed(arms))   # alternate arm order between runs
        for c in cells:
            for arm in order:
                matrix.append({**c, "arm": arm, "run": r})
    return cfg, mod, matrix


def _valid(rec) -> bool:
    """A finished cell: no error, no isolation problem, not a limit reply recorded as an answer, and at least one
    measured metric (an invalid grader reply scores nothing)."""
    if rec.get("error") or rec.get("isolation_error") or harness.is_usage_limit(rec.get("result")):
        return False
    return any(v is not None for v in (rec.get("metrics") or {}).values())


def run(suite: str, *, arms=ARMS, runs=1, tasks=None, dry_run=False, yes_spend=False, max_sessions=None,
        model=None, judge_model=None, python=None, out_root: Path | None = None, log=print, ledger=True,
        resume: Path | None = None, reuse_from: Path | None = None, bundle: Path | None = None, judge=True) -> dict:
    cfg, mod, matrix = plan(suite, ARMS if reuse_from else arms, runs, tasks)
    missing = missing_runtimes(cfg)
    if dry_run:
        for name in missing:   # C2-3: 9 browser-qa cells failed at $0 because the runtime was not installed
            log(f"[dry-run] MISSING runtime {name}: run `agylite runtime install {name}` before the paid run")
        kept = {}
        if resume or reuse_from:
            src = json.loads((Path(resume or reuse_from) / "records.json").read_text(encoding="utf-8"))
            kept = {r["label"] for r in src if _valid(r) and (resume or r["arm"] not in arms)}
        todo = [m for m in matrix if _label(m) not in kept]
        for m in todo:
            log(f"[dry-run] {suite} · {m['task']} · {m['arm']} · run {m['run']}")
        log(f"{len(todo)} sessions planned (none started)" + (f"; {len(matrix) - len(todo)} reused" if kept else ""))
        return {"suite": suite, "planned": len(todo), "reused": len(matrix) - len(todo), "started": 0}
    if resume:
        run_dir = Path(resume)
        stamp = run_dir.name.split("-", 1)[0]
        kept = {r["label"]: r for r in json.loads((run_dir / "records.json").read_text(encoding="utf-8")) if _valid(r)}
    else:
        stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        run_dir = (out_root or agylite_home() / "benchmarks" / "quality") / f"{stamp}-{suite}"
        kept = {}
        if reuse_from:   # the earlier run is read, never written
            kept = {r["label"]: r for r in json.loads((Path(reuse_from) / "records.json").read_text(encoding="utf-8"))
                    if _valid(r) and r["arm"] not in arms}
    todo = [m for m in matrix if _label(m) not in kept]
    if missing:
        raise harness.SpendRefused(f"suite {suite} needs runtime(s) {', '.join(missing)}: "
                                   + " && ".join(f"agylite runtime install {n}" for n in missing))
    harness.require_spend(yes_spend, len(todo), max_sessions)
    if todo:
        harness.require_token()
    run_dir.mkdir(parents=True, exist_ok=True)
    start = run_dir / "start.json"   # C1-12: the ledger records the commit the run started on, not HEAD at the end
    if not start.is_file():   # a run resumed from before this file existed: its frozen snapshot's commit
        snap = run_dir / "agylite-plugin.json"
        commit = json.loads(snap.read_text(encoding="utf-8")).get("commit") if snap.is_file() else _head()
        start.write_text(json.dumps({"commit": commit}), encoding="utf-8")
    if bundle is not None:   # MP6 §1.4: the AgyLite arm runs a reviewed candidate, not the active bundle
        (run_dir / "bundle.txt").write_text(str(Path(bundle).resolve()), encoding="utf-8")
    records, stopped = [kept[_label(m)] for m in matrix if _label(m) in kept], None
    for i, m in enumerate(todo):
        label = _label(m)
        ctx = {"arm": m["arm"], "run_dir": run_dir, "model": model or harness.DEFAULT_MODEL, "judge_model": judge_model,
               "python": python, "label": label, "run": m["run"]}
        log(f"[{i + 1}/{len(todo)}] {suite} · {m['task']} · {m['arm']} …")
        judged = harness.JUDGE_USD[0]
        try:
            rec = mod.run_cell(m, ctx)
        except harness.UsageLimit as exc:
            stopped = f"{exc} (at {label}, {len(records)}/{len(matrix)} cells done)"
            log(f"    stopped: {stopped}")
            break
        except Exception as exc:   # one broken cell is recorded, never silently dropped
            rec = {"label": label, "arm": m["arm"], "error": f"{type(exc).__name__}: {exc}"[:400], "metrics": {}}
        rec.pop("_trace", None)
        rec.update(task=m["task"], run=m["run"], judge_cost=round(harness.JUDGE_USD[0] - judged, 4))
        if m["arm"] == "agylite" and rec.get("workspace") and not rec.get("error"):
            rec["agylite_usage"] = harness.agylite_usage(run_dir / "agylite-home", Path(rec["workspace"]))
            wrong = harness.engine_error(rec["agylite_usage"], run_dir / "agylite-plugin")
            if wrong and not rec.get("isolation_error"):
                rec["isolation_error"] = wrong
        mark_asked(rec, m)
        log(f"    metrics {rec.get('metrics')} cost {rec.get('cost')} {rec.get('isolation_error') or rec.get('error') or ''}")
        records.append(rec)
        (run_dir / "records.json").write_text(json.dumps(records, indent=1, default=str), encoding="utf-8")
    judged = harness.JUDGE_USD[0]
    if judge and not stopped and hasattr(mod, "finalize"):   # suite-level steps that need every arm (e.g. a blind judge)
        try:
            records = mod.finalize(records, {"run_dir": run_dir, "judge_model": judge_model})
        except harness.UsageLimit as exc:
            stopped = f"{exc} (in the suite's final judging step; every cell is done)"
        (run_dir / "records.json").write_text(json.dumps(records, indent=1, default=str), encoding="utf-8")
    if stopped:   # no verdict and no ledger row from a partial run
        resume_cmd = f"agylite benchmark --quality --tier 1 --suite {suite} --yes-spend --resume {run_dir}"
        report = {"suite": suite, "run_dir": str(run_dir), "date": stamp, "sessions": len(records),
                  "planned": len(matrix), "stopped": stopped, "resume": resume_cmd, "verdict": "stopped"}
        (run_dir / "report.json").write_text(json.dumps(report, indent=1, default=str), encoding="utf-8")
        if ledger:
            from . import ledger as parity_ledger
            parity_ledger.note(f"{stamp} {suite}: stopped by a usage limit after {len(records)}/{len(matrix)} "
                               f"cells; resume: `{resume_cmd}`")
        return report
    report = score(suite, cfg, mod, records)
    report["judge_cost_usd"] = round(sum(r.get("judge_cost") or 0 for r in records) + harness.JUDGE_USD[0] - judged, 4)
    report.update(run_dir=str(run_dir), model=model or harness.DEFAULT_MODEL, judge_model=judge_model,
                  reused_from=str(reuse_from) if reuse_from else None,
                  bundle=(Path(bundle).name if bundle else current_bundle().name if current_bundle() else None),
                  date=stamp, runs=runs, commit=json.loads(start.read_text(encoding="utf-8")).get("commit"),
                  isolation="real (--setting-sources project,local --strict-mcp-config; init event checked)")
    (run_dir / "report.json").write_text(json.dumps(report, indent=1, default=str), encoding="utf-8")
    if ledger:
        from . import ledger as parity_ledger
        parity_ledger.append(report)   # IMPLEMENTATION_PLAN §6: every run is recorded
    return report


def judge_runs(suite: str, old: Path, new: Path, *, judge_model=None, yes_spend=False, dry_run=False, max_sessions=None,
               out_root: Path | None = None, log=print) -> dict:
    """The suite's own blind judge over two finished runs: each task and run is one pair, scored in one call. Both runs
    are only read. A pair where a side has no page is not judged: a page scored alone does not compare."""
    mod = suites.module(suites.load_suite(suite))
    if not hasattr(mod, "finalize"):
        raise ValueError(f"suite {suite} has no judging step")
    sides = []
    for d in (old, new):
        recs = json.loads((Path(d) / "records.json").read_text(encoding="utf-8"))
        sides.append({(r["task"], r["run"]): r for r in recs if r["arm"] == "agylite" and _valid(r)
                      and r.get("shots") and Path(r["shots"]).is_dir()})
    keys = sorted(sides[0].keys() & sides[1].keys())
    unjudged = [f"{t} run {r}" for t, r in sorted(sides[0].keys() ^ sides[1].keys())]
    log(f"{len(keys)} pairs to judge" + (f"; no pair for {', '.join(unjudged)}" if unjudged else ""))
    if dry_run or not keys:
        return {"suite": suite, "planned": len(keys), "started": 0, "unjudged": unjudged, "pairs": []}
    harness.require_spend(yes_spend, len(keys), max_sessions)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    run_dir = (out_root or agylite_home() / "benchmarks" / "quality") / f"{stamp}-{suite}-judge"
    run_dir.mkdir(parents=True)
    rep = {"suite": suite, "run_dir": str(run_dir), "old": str(old), "new": str(new), "judge_model": judge_model,
           "unjudged": unjudged, "pairs": []}
    for task, run_no in keys:
        pair = [s[(task, run_no)] for s in sides]
        for r in pair:   # a score from an earlier judging must not pass for this one
            r["metrics"]["judge_overall"] = None
        try:
            mod.finalize(pair, {"run_dir": run_dir, "judge_model": judge_model})
        except Exception as exc:   # one failed call must not lose the pairs already judged
            log(f"    {task} run {run_no}: {type(exc).__name__}: {str(exc)[:200]}")
        a, b = (r["metrics"]["judge_overall"] for r in pair)
        if a is None or b is None:
            rep["unjudged"].append(f"{task} run {run_no}")
        else:
            rep["pairs"].append({"task": task, "run": run_no, "old": a, "new": b})
        log(f"    {task} run {run_no}: old {a} new {b}")
        (run_dir / "report.json").write_text(json.dumps(rep, indent=1, default=str), encoding="utf-8")
    return rep


def render_judged(rep: dict) -> str:
    pairs = rep["pairs"]
    lines = [f"## {rep['suite']}: old against new, one judge ({len(pairs)} pairs)", "",
             "| task | old | new | new better / worse |", "|---|---:|---:|---:|"]
    for name in [*sorted({p["task"] for p in pairs}), "all"]:
        ps = [p for p in pairs if name in (p["task"], "all")]
        if ps:
            old, new = (sum(p[k] for p in ps) / len(ps) for k in ("old", "new"))
            lines.append(f"| {name} | {old:.2f} | {new:.2f} | {sum(p['new'] > p['old'] for p in ps)} / "
                         f"{sum(p['new'] < p['old'] for p in ps)} |")
    if rep["unjudged"]:
        lines.append(f"\nNot judged: {', '.join(rep['unjudged'])}")
    return "\n".join(lines) + "\n"


def missing_runtimes(cfg) -> list:
    """The suite's `runtimes:` that are not installed in the engine home (only `browser` has a health check today)."""
    from ...runtimes import browser
    checks = {"browser": lambda: browser.health(agylite_home())["status"] == "ready"}
    return [n for n in cfg.get("runtimes") or [] if n in checks and not checks[n]()]


def _head():
    import subprocess

    from ...paths import repo_root
    return subprocess.run(["git", "rev-parse", "HEAD"], cwd=repo_root(), capture_output=True, text=True).stdout.strip() or None


def mark_asked(rec: dict, cell: dict) -> dict:
    """C1-9: on a task that must act (suite.yaml `acts: true`), an answer that only asks is counted, not hidden."""
    if cell.get("acts") and rec.get("asked"):
        rec["asked_instead_of_acting"] = True
    return rec


def _skill_not_used(records) -> list:
    """C3-7: original cells that never invoked their skill. Only for suites whose original arm uses the Skill tool
    at all (Addy/Pocock pass the skill as a system prompt, so empty skill_loads means nothing there)."""
    up = [r for r in records if r["arm"] == "upstream"]
    if not any(r.get("skill_loads") for r in up):
        return []
    return [r["label"] for r in up if not r.get("skill_loads")]


def _label(m) -> str:
    return f"{m['task'].replace('/', '_').replace('#', '-')}__{m['arm']}__{m['run']}"


def score(suite, cfg, mod, records) -> dict:
    """Per task and per metric: values per arm, retained gain and verdict; suite verdict = weakest metric."""
    tasks = sorted({r["task"] for r in records})
    per_task, pooled = {}, {m: {a: [] for a in ARMS} for m in mod.METRICS}
    for t in tasks:
        per_task[t] = {}
        for metric, lower in mod.METRICS.items():
            vals = {a: [r["metrics"].get(metric) for r in records if r["task"] == t and r["arm"] == a
                        and not r.get("error") and r.get("metrics", {}).get(metric) is not None] for a in ARMS}
            for a in ARMS:
                pooled[metric][a] += vals[a]
            per_task[t][metric] = scoring.verdict(vals["baseline"], vals["upstream"], vals["agylite"], lower)
    overall = {m: scoring.verdict(v["baseline"], v["upstream"], v["agylite"], mod.METRICS[m]) for m, v in pooled.items()}
    cost = {a: round(sum(r.get("cost") or 0 for r in records if r["arm"] == a), 4) for a in ARMS}
    secs = {a: round(sum((r.get("duration_ms") or 0) for r in records if r["arm"] == a) / 1000, 1) for a in ARMS}
    return {"suite": suite, "target": cfg.get("target"), "metrics": overall, "per_task": per_task,
            "verdict": scoring.suite_verdict(overall), "cost_usd": cost, "agent_seconds": secs,
            "sessions": len(records), "errors": [r["label"] for r in records if r.get("error") or r.get("isolation_error")],
            "skill_not_used": _skill_not_used(records),
            "asked_instead_of_acting": [r["label"] for r in records if r.get("asked_instead_of_acting")],
            "agylite_usage": [r.get("agylite_usage") for r in records if r["arm"] == "agylite"]}


def render(rep: dict) -> str:
    if rep.get("stopped"):
        return (f"## {rep['suite']}: STOPPED ({rep['sessions']}/{rep['planned']} cells done)\n\n{rep['stopped']}\n"
                f"RESUME FROM: {rep['resume']}\n")
    lines = [f"## {rep['suite']}: {rep['verdict'].upper()} (n={rep.get('runs')}, model {rep.get('model')})", "",
             "| metric | no skill | original | AgyLite | retained | verdict |", "|---|---:|---:|---:|---:|---|"]
    fmt = lambda v: "—" if v is None else f"{v:.3g}"   # noqa: E731
    for m, v in rep["metrics"].items():
        lines.append(f"| {m}{' (lower is better)' if v.get('lower_is_better') else ''} | {fmt(v['baseline'])} | "
                     f"{fmt(v['upstream'])} | {fmt(v['agylite'])} | {fmt(v.get('retained'))} | {v['verdict']}"
                     f"{' (' + v['note'] + ')' if v.get('note') else ''} |")
    lines += ["", f"Cost (USD) per arm: {rep['cost_usd']} · agent time (s): {rep['agent_seconds']}"
              + (f" · judge (USD): {rep['judge_cost_usd']}" if rep.get("judge_cost_usd") else "")]
    if rep["errors"]:
        lines.append(f"Errors/isolation problems: {', '.join(rep['errors'])}")
    if rep.get("skill_not_used"):
        lines.append(f"Original cells that never used their skill (owner decides on a re-run): "
                     f"{', '.join(rep['skill_not_used'])}")
    if rep.get("asked_instead_of_acting"):
        lines.append(f"Cells that asked instead of acting: {', '.join(rep['asked_instead_of_acting'])}")
    return "\n".join(lines) + "\n"
