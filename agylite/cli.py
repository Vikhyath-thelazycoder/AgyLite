"""`agylite` command line: the single entry point every host adapter calls (D-009)."""
import argparse
import sys
from pathlib import Path

from . import __version__
from .paths import repo_root

# Subcommands planned in docs/plan/FILE_LEVEL_PLAN.md and the phase that delivers each.
PLANNED = {}


def _root(args) -> Path:
    return Path(args.root).resolve() if args.root else repo_root()


def _checked_root(args) -> Path:
    """The root `doctor` and `validate` check, said out loud: the installed engine checks itself, not the checkout you
    are standing in (O57-5)."""
    root, here = _root(args), Path.cwd().resolve()
    print(f"Checking {root} (Agylite v{__version__})")
    if here != root and (here / "agylite" / "cli.py").is_file():
        print(f"⚠️  This is not the checkout in {here}; for that one run ./scripts/validate or ./scripts/doctor there.")
    return root


def _doctor(args):
    from .diagnostics.doctor import run
    return run(_checked_root(args))


def _validate(args):
    from .diagnostics.validate import run
    code = run(_checked_root(args), online=args.online, unittests=not args.no_unittest)
    return max(code, _validate_project())


def _validate_project():
    """Step 6 G: the current project's own skills and routes; silent when it has none."""
    from .context.loader import ContextLoader
    from .paths import current_bundle
    from .project import local_skills
    from .project.identity import detect
    project = detect(None)
    if not local_skills.folder(project).is_dir():
        return 0
    problems, warnings, count = local_skills.check(project, ContextLoader(project, None, current_bundle()))
    print(f"\nProject skills in {local_skills.folder(project)}: {count}"
          + ("" if not count or local_skills.approved(project) else " (not used yet: read them, then `agylite skills approve`)"))
    for w in warnings:
        print(f"  ⚠️  may be written to steer an agent, read it: {w}")
    for p in problems:
        print(f"  ❌ {p}")
    if not problems:
        print("  ✅ skills and routes are valid")
    return 1 if problems else 0


def _quality(args):
    """MP2: `benchmark --quality --tier 0|1`."""
    import json

    from .benchmark.quality import harness, tier0, tier1
    if args.report:
        rep = json.loads((Path(args.report) / "report.json").read_text(encoding="utf-8"))
        print(tier1.render(rep), end="")
        return 0
    if args.tier == 0:
        base = json.loads(Path(args.compare_to).read_text(encoding="utf-8")) if args.compare_to else None
        rep = tier0.run(bundle=Path(args.bundle) if args.bundle else None, baseline=base)
        print(tier0.render(rep), end="")
        if args.baseline_save:
            tier0.save_baseline(rep, Path(args.baseline_save))
            print(f"baseline saved: {args.baseline_save}")
        return 0 if rep["ok"] else 1
    if not args.suite:
        from .benchmark.quality import suites
        print("agylite benchmark --quality --tier 1: name --suite (" + ", ".join(suites.names()) + ")", file=sys.stderr)
        return 2
    if args.judge_runs:
        try:
            old, new = (Path(p).expanduser() for p in args.judge_runs.split(","))
            rep = tier1.judge_runs(args.suite, old, new, judge_model=args.judge_model, yes_spend=args.yes_spend,
                                   dry_run=args.dry_run, max_sessions=args.max_sessions)
        except harness.SpendRefused as exc:
            print(f"agylite benchmark: {exc}", file=sys.stderr)
            return 3
        except (ValueError, OSError) as exc:
            print(f"agylite benchmark: --judge-runs OLD_DIR,NEW_DIR: {exc}", file=sys.stderr)
            return 2
        if not args.dry_run:
            print(tier1.render_judged(rep), end="")
        return 1 if rep["unjudged"] else 0
    code = 0
    for suite in args.suite.split(","):
        try:
            rep = tier1.run(suite, arms=tuple(args.arms.split(",")), runs=args.runs,
                            tasks=args.tasks.split(",") if args.tasks else None, dry_run=args.dry_run,
                            yes_spend=args.yes_spend, max_sessions=args.max_sessions, model=args.model,
                            judge_model=args.judge_model, python=sys.executable,
                            resume=Path(args.resume).expanduser() if args.resume else None,
                            reuse_from=Path(args.reuse_from).expanduser() if args.reuse_from else None,
                            bundle=Path(args.bundle).expanduser() if args.bundle else None, judge=not args.no_judge)
        except harness.SpendRefused as exc:
            print(f"agylite benchmark: {exc}", file=sys.stderr)
            return 3
        if rep.get("stopped"):   # a usage limit: the rest of the suites wait for the reset too
            print(tier1.render(rep), end="")
            rest = args.suite.split(",")[args.suite.split(",").index(suite) + 1:]
            if rest:
                print(f"not started: {', '.join(rest)}")
            return 4
        if not args.dry_run:
            print(tier1.render(rep), end="")
            print(f"report: {rep['run_dir']}/report.json")
            code |= 0 if rep["verdict"] == "same" else 1
    return code


def _benchmark(args):
    if args.quality:
        return _quality(args)
    from .diagnostics.benchmark import compare, render, run
    root = Path(args.plugins_root).expanduser() if args.plugins_root else None
    if not args.compare:
        return run(plugins_root=root)
    print(render(compare(root, Path(args.out) if args.out else None)), end="")
    return 0


def _bundle(args):
    import json

    from .bundle import build as bundle_build
    from .paths import agylite_home
    home = agylite_home()
    if args.bundle_cmd == "fetch":
        from .bundle.fetch import FetchError, fetch
        # C1-7: the staging `bundle build` reads (the checkout's .staging when present), so a fetch fixes its drift
        try:
            fetch(Path(args.staging) if args.staging else bundle_build.default_staging(home))
        except FetchError as exc:
            print(f"bundle fetch failed: {exc}\nRun the same command again: it continues where it stopped.", file=sys.stderr)
            return 1
        return 0
    if args.bundle_cmd == "build":
        try:
            info = bundle_build.build(home, Path(args.staging) if args.staging else None,
                                      activate_bundle=not args.no_activate, self_test=args.self_test)
        except bundle_build.BuildError as exc:
            print(f"bundle build failed: {exc}", file=sys.stderr)
            return 1
        print(json.dumps({k: info[k] for k in ("bundle_id", "status", "counts", "error_count")}, indent=1))
        if info["status"] != "known-good":
            for err in info["errors"][:20]:
                print(f"  ✗ {err}", file=sys.stderr)
            return 1
        return 0
    if args.bundle_cmd == "verify":
        target = home / "bundles" / (args.bundle_id or "current")
        if not target.exists():
            print(f"no bundle at {target}", file=sys.stderr)
            return 1
        problems = bundle_build.verify(target.resolve())
        for p in problems[:50]:
            print(f"  ✗ {p}")
        print(f"bundle {target.resolve().name}: {'intact' if not problems else f'{len(problems)} problems'}")
        return 1 if problems else 0
    if args.bundle_cmd == "list":
        for b in bundle_build.list_bundles(home):
            print(f"{'*' if b['current'] else ' '} {b['bundle_id']}  {b['status']:10}  {b['created']}")
        return 0
    return 2


def _registry(args):
    import yaml

    from .paths import bundles_dir, current_bundle
    from .registry import generate, loader
    bundle = (bundles_dir() / args.bundle_id).resolve() if getattr(args, "bundle_id", None) else current_bundle()
    if args.registry_cmd == "check":
        problems = generate.check(bundle_dir=None if args.no_bundle else bundle)
        for p in problems[:50]:
            print(f"  ✗ {p}")
        where = f" + bundle {bundle.name}" if bundle and not args.no_bundle else ""
        print(f"registry ({len(loader.load_cards())} capabilities{where}): "
              f"{'valid' if not problems else f'{len(problems)} problems'}")
        return 1 if problems else 0
    if args.registry_cmd == "cards":
        from .production import catalogue
        changed = generate.write_card_docs()
        pages = catalogue.write_pages()
        print(f"CARD.md rendered: {len(changed)} changed; production rule pages: {len(pages)} changed")
        return 0
    if args.registry_cmd == "build":
        if bundle is None or not (bundle / "provenance.json").is_file():
            print("no built bundle (run `agylite bundle build` first)", file=sys.stderr)
            return 1
        reg = generate.write_registry(bundle)
        print(f"registry.yaml written for bundle {bundle.name}: {len(reg['capabilities'])} capabilities")
        return 0
    reg = (generate.load_registry(bundle) if bundle else None) or generate.plan_registry()
    if args.registry_cmd == "list":
        for cid, e in reg["capabilities"].items():
            mode = e["activation_conditions"]["mode"]
            print(f"{cid:36} {mode:14} p{e['priority']:<3} {e['token_cost_estimate']['bundled_files']:>4} files"
                  f"{'' if e['enabled'] else '  DISABLED'}")
        print(f"source: {reg['source']}{' ' + reg['bundle_id'] if reg.get('bundle_id') else ''}")
        return 0
    if args.registry_cmd == "show":
        entry = reg["capabilities"].get(args.capability)
        if entry is None:
            print(f"unknown capability {args.capability}", file=sys.stderr)
            return 1
        if not args.paths:
            entry = dict(entry, source_paths={r: f"{len(p)} files" for r, p in entry["source_paths"].items()})
        print(yaml.safe_dump({args.capability: entry}, sort_keys=False, allow_unicode=True, width=120), end="")
        return 0
    return 2


def _project_ref(args):
    from .project.identity import detect
    return detect(Path(args.project) if getattr(args, "project", None) else None)


def _facts(project, stage=None, stack=None):
    """ProjectFacts from flags, else recorded state, else detection (spec §15 project identification + state load)."""
    from .project import lifecycle, plan_index, state as pstate
    from .routing import ProjectFacts
    st = pstate.load_state(project)
    index = plan_index.load_index(project, st) if st else None
    return ProjectFacts(stage=stage or lifecycle.detect_stage(project.root, st), project_id=project.project_id,
                        phase=(index or {}).get("current_phase"),
                        stack=tuple(stack if stack is not None else (st or {}).get("stack")
                                    or lifecycle.detect_stack(project.root)))


def _emit_route(project, result, session_id=None):
    """Spec §30: DOMAIN_SELECTED then CAPABILITIES_SELECTED for one routing decision."""
    from .events import emit
    caps = [c["id"] for c in result["capabilities"]]
    emit(project, "DOMAIN_SELECTED", session_id=session_id, duration_ms=result["duration_ms"],
         details={"domains": result["domains"], "change_type": result["change_type"], "method": result["method"],
                  "confidence": result["confidence"]})
    emit(project, "CAPABILITIES_SELECTED", session_id=session_id, capabilities=caps,
         details={"dependencies": [d["id"] for d in result["dependencies"]], "fallbacks": result["fallbacks"],
                  "browser": result["browser"], "suppressed": len(result["suppressed"]), "rules": result["rules"]})
    if result.get("unmatched"):
        emit(project, "ROUTE_UNMATCHED", session_id=session_id, details=_unmatched_details(result["request"]))


def _unmatched_details(request, keywords=True):
    """MP1 F4: what MP6 needs to group requests nobody routes — content words, a hash and the length, never the text."""
    import hashlib

    from .routing.fallback_bm25 import tokenize
    d = {"request_sha256": hashlib.sha256(request.encode()).hexdigest()[:16], "length": len(request)}
    if keywords:
        d["keywords"] = sorted(set(tokenize(request)))[:12]
    return d


def _route(args):
    import json

    from .routing import Router, RoutingError
    stage = "new" if args.new else "existing" if args.existing else None
    project = _project_ref(args)
    try:
        result = Router().route(" ".join(args.request), paths=args.paths or (), requested=args.capability or (),
                                project=_facts(project, stage, args.stack))
    except RoutingError as exc:
        print(f"agylite route: {exc}", file=sys.stderr)
        return 2
    _emit_route(project, result, _session_id(args))
    if args.brief and result.get("unmatched"):
        print(f"{result['change_type']} · UNMATCHED · no capability fits; using principles only")
    elif args.brief:
        caps = ", ".join(c["id"] for c in result["capabilities"]) or "—"
        deps = ", ".join(d["id"] for d in result["dependencies"])
        print(f"{result['change_type']} · {result['confidence']} ({result['method']}) · {caps}"
              + (f" + deps: {deps}" if deps else ""))
    else:
        print(json.dumps(result, indent=1, ensure_ascii=False))
    return 0


def _event_summary(d):
    """A few words saying what an event was about (`events list`), from its details."""
    if d.get("change") == "task_added":
        return f"task {d.get('task')} added to {d.get('phase')}"
    if d.get("change") == "question_answered":
        return f"answered {d.get('question')}"
    if d.get("change") == "decision_recorded":
        return f"decision {d.get('decision')}"
    if d.get("change") == "project_initialised":
        return "project initialised"
    if d.get("item") and d.get("to"):
        return f"{d['item']} {d.get('from') or '?'} → {d['to']}" + (f" ({d['reason']})" if d.get("reason") else "")
    if d.get("change"):
        return str(d["change"])
    return ""


def _session_id(args, create=False):
    import os
    import secrets
    from datetime import datetime, timezone
    sid = getattr(args, "session", None) or os.environ.get("AGYLITE_SESSION_ID")
    if not sid and create:
        sid = f"s-{datetime.now(timezone.utc):%Y%m%dT%H%M%S}-{secrets.token_hex(3)}"
    return sid


def _hook(args):
    """MP1 F15: print the context to inject for the prompt on stdin; never fail, never block (exit 0 always)."""
    from .context import pipeline_hook, prompt_hook
    try:
        out = (pipeline_hook.stop if args.hook_cmd == "stop" else prompt_hook.run)(sys.stdin.read(), args.host)
    except BaseException:   # noqa: BLE001 — a hook may never break the host's prompt
        out = ""
    if out:
        sys.stdout.write(out)
    return 0


def _skill(args):
    """Plan B (IMPLEMENTATION_PLAN §2.1): print one whole skill with its folder and file list, or list skill ids."""
    from .context import levels
    from .context.loader import ContextError, ContextLoader
    from .paths import current_bundle
    project = _project_ref(args)
    loader = ContextLoader(project, _session_id(args), current_bundle(), use_cache=not args.no_cache)
    try:
        if args.skill_cmd == "list":
            for cid in sorted(set(loader.index["capabilities"]) | set(loader.guides)):
                if args.capability and cid != args.capability:
                    continue
                for e in loader.files_of(cid):
                    if e["kind"] == "skill":
                        print(f"{levels.skill_id(e):48} {cid:34} ~{e['tokens']} tokens")
            return 0
        entry = levels.find_skill(loader, args.skill_id or "")
        if entry is None:
            print(f"agylite skill: no bundled skill {args.skill_id!r}; list them with `agylite skill list`, or find one "
                  f"in every upstream with `agylite skills search \"<words>\"`", file=sys.stderr)
            return 2
        text, _ = levels.whole_skill(loader, entry, level="L2")
    except ContextError as exc:
        print(f"agylite skill: {exc}", file=sys.stderr)
        return 1
    loader.finish(active_capabilities=[next((c for c in sorted(set(loader.index["capabilities"]) | set(loader.guides))
                                              if any(x["path"] == entry["path"] for x in loader.files_of(c))), "")])
    sys.stdout.write(text)
    return 0


def _approve_skills(yes: bool) -> int:
    """D-064: the user allows this project's own skills on this computer, after seeing what is in the folder."""
    from .context.loader import ContextLoader
    from .paths import current_bundle
    from .project import local_skills
    from .project.identity import detect
    project = detect(None)
    base = local_skills.folder(project)
    if not base.is_dir():
        print(f"agylite skills: this project has no {base}", file=sys.stderr)
        return 1
    seen = local_skills.digest(project)
    print(f"Project skills in {base}:")
    for path in local_skills.files(project):
        print(f"  {path.relative_to(base)}" + (" (a link)" if path.is_symlink() else f"  {path.stat().st_size:,} bytes"))
    problems, warnings, _ = local_skills.check(project, ContextLoader(project, None, current_bundle()))
    for w in warnings:
        print(f"  ⚠️  may be written to steer an agent, read it: {w}")
    for p in problems:
        print(f"  ❌ {p}")
    if seen is None:
        print("Not approved: replace the links with the files themselves.", file=sys.stderr)
        return 1
    if local_skills.approved(project):
        print("Already approved on this computer.")
        return 0
    if not yes:
        if not sys.stdin.isatty():
            print("Not approved. Read the files, then run this in a terminal, or add --yes.", file=sys.stderr)
            return 1
        if input("Agents will follow these files. Did you read them, and do you trust them? [y/N] ").strip().lower() != "y":
            print("Not approved.")
            return 1
    local_skills.approve(project, seen)
    print("Approved on this computer. A change in the folder asks again.")
    return 0


def _skills(args):
    """Plan B breadth: `skills search` ranks the catalog of every pinned upstream; `skills get` fetches one folder;
    `skills list` shows what is installed, by area."""
    import json

    if args.skills_cmd == "approve":
        return _approve_skills(args.yes)
    from . import catalog
    from .paths import agylite_home, current_bundle
    bundle = current_bundle()
    if args.skills_cmd == "list":
        from .context.loader import ContextError, ContextLoader
        only = args.words[0].lower() if args.words else None
        try:
            found = catalog.areas(ContextLoader(None, None, bundle), only)
        except ContextError as exc:
            print(f"agylite skills: {exc}", file=sys.stderr)
            return 1
        if not found:
            from .registry.loader import load_domains
            print(f"agylite skills: no area or capability {only!r}; areas: {', '.join(load_domains())}", file=sys.stderr)
            return 2
        print(json.dumps(found, indent=1) if args.json else catalog.render_areas(found, bool(only)),
              end="\n" if args.json else "")
        return 0
    if not args.words:
        print(f"agylite skills {args.skills_cmd}: say what to {args.skills_cmd}", file=sys.stderr)
        return 2
    try:
        cat = catalog.load(bundle) if bundle else None
    except FileNotFoundError as exc:
        print(f"agylite skills: {exc}", file=sys.stderr)
        return 1
    if cat is None:
        print("agylite skills: no bundle installed (scripts/install)", file=sys.stderr)
        return 1
    if args.skills_cmd == "search":
        res = catalog.search(cat, " ".join(args.words), args.n)
        print(json.dumps(res, indent=1) if args.json else catalog.render(res), end="" if not args.json else "\n")
        return 0
    from .paths import repo_root
    licenses = json.loads((repo_root() / "third_party" / "licenses.json").read_text(encoding="utf-8"))
    try:
        dest = catalog.get(agylite_home(), cat, args.words[0], licenses)
    except (KeyError, PermissionError) as exc:
        print(f"agylite skills: {exc.args[0]}", file=sys.stderr)
        return 2
    print(f"fetched {args.words[0]} → {dest}\nRead {dest / 'SKILL.md'} and follow it like any skill; its files are in that folder.")
    return 0


def _bootstrap(args):
    import json

    from .context.budget import load_budgets
    from .context.levels import bootstrap
    from .paths import current_bundle
    from .project import lifecycle, plan_index, state as pstate
    from .events import emit
    project = _project_ref(args)
    sid = _session_id(args, create=True)
    record = lifecycle.start_session(project, sid, args.host)
    from .adapters import record_runtime
    record_runtime(args.host, project.project_id)   # host really ran the OS (P19–P22 RUNTIME_VERIFIED evidence)
    if record.get("new"):
        # engine = the source tree that ran: the quality harness checks it is the snapshot under test (C1-1)
        emit(project, "SESSION_STARTED", session_id=sid, host=args.host,
             details={"root": str(project.root), "engine": str(Path(__file__).resolve().parent.parent)})
    emit(project, "PROJECT_DETECTED", session_id=sid, host=args.host,
         details={"name": project.name, "origin": project.origin})
    st = pstate.load_state(project)
    index = plan_index.load_index(project, st) if st else None
    phase = next((f"{p['phase_id']} {p['phase_name']} ({p['status']})" for p in (index or {}).get("phases", [])
                  if p["phase_id"] == (index or {}).get("current_phase")), None)
    lines = pstate.summary_lines(st, index) if st else ["no project state yet (`agylite project init`)"]
    from .paths import agylite_home
    from .update.review import pending_line   # MP6 §2: local files only, never the network at session start
    waiting = pending_line(agylite_home())
    if waiting:
        lines = [waiting] + lines
    from .project import resume   # G1 C: the last session's handoff comes first; `agylite next` says what to do
    from .project import pitfalls   # G2 E: after the handoff, before the state summary `agylite state` can reprint
    if st and st.get("pipeline"):
        from .project import pipeline
        lines = pipeline.session_lines(project, st, index) + lines
    lines = resume.handoff_lines(resume.read_handoff(project)) + pitfalls.start_lines(pitfalls.load(project)) + lines
    pointer = (f"{index['plan_path']}#{index['current_phase']} · index .agylite/plan-index.yaml" if index else None)
    result = bootstrap(project=project, session_id=sid, host=args.host, bundle_dir=current_bundle(),
                       budgets=load_budgets(), stage=lifecycle.detect_stage(project.root, st), phase=phase,
                       state_lines=lines, plan_pointer=pointer)
    print(json.dumps(result, indent=1) if args.json else result["text"], end="" if not args.json else "\n")
    return 0


def _context(args):
    import json

    from .context import levels
    from .context.budget import load_budgets
    from .context.loader import ContextError, ContextLoader
    from .paths import current_bundle
    from .project.identity import detect
    from .registry.loader import load_cards
    budgets = load_budgets()
    caps, query = list(args.capability), args.request
    if args.route:
        from .routing import Router, context_order
        route = Router().route(args.route, project=_facts(_project_ref(args)))
        _emit_route(_project_ref(args), route, _session_id(args))
        caps = caps or context_order(route)   # the whole-skill capabilities first (Plan B)
        query = query or args.route
        args.whole = args.whole or max(len(route.get("whole_skills") or []), 1)
    if not query and not args.file:
        print("note: no --request given; files ranked by sources_priority only", file=sys.stderr)
    cards = load_cards()
    unknown = [c for c in caps if c not in cards]
    if unknown:
        print(f"agylite context: unknown capability {unknown[0]}", file=sys.stderr)
        return 2
    level = 3 if args.file else args.level
    if level == 3 and not args.file:
        print("agylite context: level 3 is explicit only; pass --file <bundle path> (spec §16)", file=sys.stderr)
        return 2
    if not caps and not args.file:
        print("agylite context: name capabilities, --route \"<request>\", or --file", file=sys.stderr)
        return 2
    project = detect(Path(args.project) if args.project else None)
    loader = ContextLoader(project, _session_id(args), current_bundle(), use_cache=not args.no_cache)
    out = []
    try:
        if args.file:
            out.append(levels.deep_reference(loader, args.file, budgets, sections=args.section, query=query))
        else:
            out.append(levels.domain_context(loader, caps, budgets))
            from .project import decisions
            relevant = decisions.relevant(project, caps)
            if relevant:   # spec §50–52: recorded decisions, only the kinds these capabilities need
                text = "## Project decisions (relevant)\n" + "".join(
                    f"- {d['decision_id']} [{d['kind']}] {d['topic']}: {d['decision']}\n" for d in relevant)
                out.append({"level": "L1", "text": text, "est_tokens": -(-len(text.encode()) // 4)})
            if level >= 2:
                out.append(levels.capability_context(loader, caps, budgets, query=query, whole=args.whole or 1))
    except ContextError as exc:
        print(f"agylite context: {exc}", file=sys.stderr)
        return 1
    loader.finish(active_capabilities=caps or None)
    if args.json:
        print(json.dumps({"levels": out, "load_log": loader.log, "session_id": loader.session_id,
                          "project_id": project.project_id}, indent=1))
    else:
        print("\n".join(o["text"] for o in out), end="")
        total = sum(o["est_tokens"] for o in out)
        hits = sum(1 for e in loader.log if e["cache"] == "hit")
        print(f"\n— context: ≈{total} est. tokens · {len(loader.log)} files ({hits} cached) · "
              f"levels {', '.join(o['level'] for o in out)}")
    return 0


def _print(data, as_json):
    import json

    import yaml
    if as_json:
        print(json.dumps(data, indent=1, ensure_ascii=False, default=str))
    else:
        print(yaml.safe_dump(data, sort_keys=False, allow_unicode=True, width=120), end="")


def _open_questions(project, request):
    """(questions to ask now, {id: why not}); the blocking ones are recorded, so no task starts before they are answered."""
    from .production import detect, intake
    from .project import decisions, lifecycle, questions, state as pstate
    from .routing import Router, capability_ids
    st = pstate.load_state(project) or {}
    stage = (st.get("project") or {}).get("stage") or lifecycle.detect_stage(project.root)
    route = Router().route(request, project=_facts(project))
    # PP2: the stored product, else what the request and repository show (not stored: `agylite product detect`)
    product = st.get("product") or detect.classify(request, project.root)
    if not st.get("product") and stage != "new":   # a change to an existing codebase is not held up by the intake
        product = {**product, "unknown": []}
    bank = questions.load_bank()
    decided = {d["topic"] for d in decisions.find(project)} if st else set()
    bank = {**bank, "questions": (bank.get("questions") or []) + intake.decision_questions(product, decided)}
    qs, skipped = questions.next_questions(bank, request, stage=stage,
                                           answers=st.get("answers"), stack=st.get("stack") or
                                           lifecycle.detect_stack(project.root), capabilities=capability_ids(route),
                                           product=product)
    for q in qs:
        if q["id"] == "product" and product.get("type"):   # gaps doc §2.4: the detector's best guess first
            q["question"] = f"Best guess: {detect.line(product)}. " + q["question"]
    blocking = [q["id"] for q in qs if q["priority"] == "BLOCKING"]
    if st and blocking:   # recorded: `plan set-status <task> IN_PROGRESS` refuses until they are answered
        pstate.update_state(project, lambda s: s.__setitem__(
            "pending_questions", sorted(set(s.get("pending_questions") or []) | set(blocking))))
    return qs, skipped


def _project_cmd(args):
    import shutil

    from .project import lifecycle, plan_index, questions, reconcile, state as pstate
    from .project.state import read_yaml, write_yaml
    project = _project_ref(args)
    cmd = args.project_cmd
    if cmd == "init":
        if pstate.load_state(project) and not args.force:
            print(f"project already initialised ({pstate.state_path(project)}); --force to reset state", file=sys.stderr)
            return 1
        stage = "new" if args.new else "existing" if args.existing else lifecycle.detect_stage(project.root)
        stack = args.stack if args.stack is not None else lifecycle.detect_stack(project.root)
        old_product = (pstate.load_state(project) or {}).get("product")
        st = pstate.new_state(project, stage, stack)
        if old_product:   # --force resets state, not the product the user chose (PP3: `init --docs` then writes it)
            st["product"] = old_product
        written = []
        if args.docs:
            from .project import pipeline
            written = pipeline.write_docs(project)
        pstate.save_state(project, st)
        reconcile.register(project)
        index = plan_index.load_index(project, st)
        if index:
            pstate.update_state(project, lambda s: s["plan"].__setitem__("current_phase", index.get("current_phase")))
        from .events import emit
        emit(project, "PROJECT_DETECTED", details={"name": project.name, "origin": project.origin, "stage": stage})
        emit(project, "STATE_UPDATED", details={"change": "project_initialised", "stack": stack, "docs": written})
        if args.docs and st.get("product"):
            from .production import plan
            written += [d for d in plan.write(project, pstate.require_state(project), st["product"])["docs"]
                        if d not in written]
        print(f"initialised {project.name} ({project.project_id}) as {stage} project; stack: {', '.join(stack) or '—'}")
        for w in written:
            print(f"  + {w}")
        if stage == "existing":
            print("next: `agylite conventions learn` records how this code is written, for every later change")
        return 0
    if cmd == "status":
        st = pstate.require_state(project)
        index = plan_index.load_index(project, st)
        _print({"project": st["project"], "root": str(project.root), "stack": st.get("stack"),
                "summary": pstate.summary_lines(st, index)}, args.json)
        return 0
    if cmd == "questions":
        qs, skipped = _open_questions(project, " ".join(args.request))
        _print({"ask": qs, "not_asked": skipped,
                **({"answer_with": "agylite project answer <id> \"<answer>\" (unless the question names its own command)"}
                   if qs else {})}, args.json)
        return 0
    if cmd == "answer":
        bank = {q["id"] for q in questions.load_bank().get("questions") or []}
        if args.question not in bank:
            print(f"unknown question {args.question}", file=sys.stderr)
            return 2
        def record(s):
            s["answers"][args.question] = " ".join(args.answer)
            s["pending_questions"] = [q for q in s.get("pending_questions") or [] if q != args.question]
        pstate.update_state(project, record)
        from .events import emit
        emit(project, "STATE_UPDATED", details={"change": "question_answered", "question": args.question})
        print(f"recorded {args.question}")
        return 0
    if cmd == "relink":
        old_dir = project.home / "projects" / args.old_id
        if not old_dir.is_dir():
            print(f"no machine-local data for project {args.old_id}", file=sys.stderr)
            return 1
        if old_dir == project.data_dir:
            print("project id unchanged; nothing to relink")
            return 0
        if project.data_dir.exists() and any(project.data_dir.iterdir()):
            print(f"{project.data_dir} already has data; refusing to merge two projects", file=sys.stderr)
            return 1
        if project.data_dir.exists():
            project.data_dir.rmdir()
        shutil.move(str(old_dir), str(project.data_dir))
        rec = read_yaml(project.data_dir / "project.yaml") or {}
        rec.update({"project_id": project.project_id, "root": str(project.root), "origin": project.origin})
        rec["aliases"] = sorted(set(rec.get("aliases") or []) | {args.old_id})
        write_yaml(project.data_dir / "project.yaml", rec)
        if pstate.load_state(project):
            pstate.update_state(project, lambda s: s["project"].__setitem__("project_id", project.project_id))
        print(f"relinked {args.old_id} → {project.project_id}")
        return 0
    return 2


def _product_cmd(args):
    """PP2: detect, set and show the product (type, also, facets, markets) stored in state.yaml `product`."""
    from datetime import date

    from .events import emit
    from .production import catalogue, detect
    from .project import state as pstate
    project = _project_ref(args)
    st = pstate.load_state(project)
    stored = (st or {}).get("product")
    if args.product_cmd == "show":
        _print({"product": stored, "line": detect.line(stored) or None}, args.json)
        return 0
    if st is None:
        if args.product_cmd == "detect":   # still useful before `project init`; nothing to store into
            _print({"detected": detect.classify(" ".join(args.request), project.root), "stored": False}, args.json)
            return 0
        print("no project state yet (run `agylite project init`)", file=sys.stderr)
        return 1
    if args.product_cmd == "detect":
        found = detect.classify(" ".join(args.request), project.root)
        keep = bool(stored and stored.get("source") == "user")   # the user's own answer is never overwritten
        product = None if keep else {k: found[k] for k in ("type", "also", "facets", "markets", "unknown")}
        if product:
            product.update(source="detected", decided=date.today().isoformat())
    else:
        base = dict(stored or {})
        for key, val in (("type", args.type), ("also", args.also), ("facets", args.facet), ("markets", args.market)):
            if val is not None:
                base[key] = val
        product = {"type": base.get("type"), "also": base.get("also") or [], "facets": base.get("facets") or [],
                   "markets": base.get("markets") or [], "unknown": [], "source": "user",
                   "decided": date.today().isoformat()}
        bad = detect.check(product, catalogue.load()["profiles"])
        if bad:
            print("\n".join(bad), file=sys.stderr)
            return 2
    if product:
        def apply(s):
            s["product"] = product
            if product["source"] == "user":   # answers the intake's product question for good
                s.setdefault("answers", {})["product"] = detect.line(product)
                s["pending_questions"] = [q for q in s.get("pending_questions") or [] if q != "product"]
        pstate.update_state(project, apply)
        emit(project, "STATE_UPDATED", details={"change": "product_" + args.product_cmd, "product": detect.line(product)})
    out = {"product": product or stored, "line": detect.line(product or stored)}
    if args.product_cmd == "detect":
        out = {"detected": found, "stored": bool(product),
               **({"kept": "the stored product was set by the user; change it with `agylite product set`"} if keep else {})}
    _print(out, args.json)
    return 0


def _production_cmd(args):
    """PP3: write the production rules for the stored product into docs/ and the plan; PP1 module pages."""
    from .production import catalogue, plan
    from .project import state as pstate
    if args.production_cmd == "rules":
        cat = catalogue.load()
        pages = catalogue.render_pages(cat)
        if args.module:
            if args.module not in pages:
                print(f"unknown module {args.module} (one of: {', '.join(pages)})", file=sys.stderr)
                return 2
            print(pages[args.module], end="")
            return 0
        product = (pstate.load_state(_project_ref(args)) or {}).get("product")
        if not product:
            print("no product stored (run `agylite product detect` or `agylite product set`)", file=sys.stderr)
            return 1
        sel = catalogue.select(product, cat)
        _print({"rules": [{"id": r["id"], "title": r["title"], "phase": r["phase"], "blocker": r["blocker"]}
                          for r in sel["rules"]], "not_applicable": [m["module"] for m in sel["not_applicable"]]},
               args.json)
        return 0
    project = _project_ref(args)
    if args.production_cmd == "status":   # PP4 gate: exit 1 while a blocker row is open
        result = plan.status(project)
        if result is None:
            print("no register: run `agylite production plan --write` first", file=sys.stderr)
            return 1
        _print(result, args.json)
        return 0 if result["ready_to_launch"] else 1
    st = pstate.load_state(project)
    if not st or not st.get("product"):
        print("no product stored (run `agylite product detect \"<pitch>\"` or `agylite product set …`)", file=sys.stderr)
        return 1
    write = args.write or args.refresh
    result = plan.write(project, st, st["product"], write=write)
    if write and (result["docs"] or result["plan"]):
        from .events import emit
        emit(project, "STATE_UPDATED", details={"change": "production_plan", "docs": result["docs"],
                                                "plan": result["plan"]})
    _print({**result, "written": write, **({} if write else {"write_with": "agylite production plan --write"})},
           args.json)
    return 0


def _state_cmd(args):
    from .project import plan_index, state as pstate
    project = _project_ref(args)
    st = pstate.require_state(project)
    index = plan_index.load_index(project, st)
    cur = next((p for p in (index or {}).get("phases", []) if p["phase_id"] == (index or {}).get("current_phase")), None)
    _print({"project": st["project"], "stack": st.get("stack"), "plan": st.get("plan"),
            "current_phase": {k: cur[k] for k in ("phase_id", "phase_name", "status", "active_tasks")} if cur else None,
            "answers": st.get("answers"), "pending_questions": st.get("pending_questions") or [],
            "verification": st.get("verification"),
            "summary": pstate.summary_lines(st, index)}, args.json)
    return 0


def _next_cmd(args):
    from .project import plan_index, resume, state as pstate
    project = _project_ref(args)
    st = pstate.load_state(project)
    index = plan_index.load_index(project, st) if st else None
    handoff = resume.read_handoff(project)
    if st and st.get("pipeline"):
        from .project import pipeline
        step = pipeline.next_step(project, st, index)
    else:
        step = resume.next_step(st, index, handoff)
    if args.json:
        _print({**step, "handoff": handoff}, True)
    else:
        print(f"next: {step['step']}\nwhy: {step['why']}\ncommand: {step['command']}")
        for line in resume.handoff_lines(handoff):
            print(line)
    return 0


def _handoff_cmd(args):
    from .project import resume
    project = _project_ref(args)
    if args.handoff_cmd == "write":
        try:
            data = resume.write_handoff(project, done=args.done, left=args.left, next=args.next,
                                        session_id=_session_id(args))
        except ValueError as exc:
            print(f"agylite handoff: {exc}", file=sys.stderr)
            return 1
        _print(data, True) if args.json else print("handoff written; the next session start shows it")
        return 0
    if args.handoff_cmd == "clear":
        print("handoff cleared" if resume.clear_handoff(project) else "no handoff to clear")
        return 0
    handoff = resume.read_handoff(project)
    if args.json:
        _print(handoff, True)
    else:
        print("\n".join(resume.handoff_lines(handoff)) or "no handoff")
    return 0


def _pitfalls_cmd(args):
    from .project import pitfalls
    project = _project_ref(args)
    if args.pitfalls_cmd == "add":
        try:
            entry, new = pitfalls.add(project, " ".join(args.text))
        except ValueError as exc:
            print(f"agylite pitfalls: {exc}", file=sys.stderr)
            return 1
        if args.json:
            _print(entry, True)
        else:
            print(f"{entry['id']} recorded; later sessions start with it" if new else f"already recorded as {entry['id']}")
        return 0
    if args.pitfalls_cmd == "remove":
        if not pitfalls.remove(project, args.id):
            print(f"no pitfall {args.id}", file=sys.stderr)
            return 1
        print(f"{args.id} removed")
        return 0
    rows = pitfalls.load(project)
    if args.json:
        _print(rows, True)
    else:
        print("\n".join(f"{r['id']}  {r['date']}  {r['text']}" for r in rows) or "no pitfalls recorded")
    return 0


def _conventions_cmd(args):
    from .project import conventions
    project = _project_ref(args)
    if args.conventions_cmd == "learn":
        try:
            lines = conventions.learn(project)
        except ValueError as exc:
            print(f"agylite conventions: {exc}", file=sys.stderr)
            return 1
        if args.json:
            _print(lines, True)
            return 0
        print("\n".join(f"- {ln}" for ln in lines) or "no clear habit found (too few files, or mixed styles)")
        print(f"written to {conventions.path_of(project)}; add your own rules below the markers")
        return 0
    path = conventions.path_of(project)
    if not path.is_file():
        print("no conventions file (`agylite conventions learn`)", file=sys.stderr)
        return 1
    found = conventions.rules(path.read_text(encoding="utf-8"))
    _print(found, True) if args.json else print("\n".join(f"- {ln}" for ln in found))
    return 0


def _pipeline_refuses(project, st, index, item):
    """Why this task may not start now: an earlier stage waits for the owner, or an unattended run would unblock it."""
    from .project import pipeline
    missing = pipeline.missing_approval(project, st, index, item)
    if missing:
        return (f"the owner has not approved {missing['approve']} yet (stage {missing['title']}): finish that stage, ask them, "
                f"then agylite pipeline approve {missing['id']} --by \"<who, when>\"")
    if st["pipeline"].get("run") and any(t["id"] == item and t["status"] == "BLOCKED" for p in index["phases"] for t in p["tasks"]):
        return "an unattended run cannot unblock a task; only the owner decides that"
    return None


def _after_task(project, index):
    """A task was closed: end an unattended run that reached a limit, then say what comes next."""
    from .context import pipeline_hook
    from .project import pipeline, state as pstate
    st = pstate.require_state(project)
    reason = st["pipeline"].get("run") and pipeline.stop_reason(project, st, index)
    if reason:
        last = pipeline.end_run(project, st, index, reason)
        print(f"unattended run ended: {last['reason']}. Stop here and report; do not start another task.")
        return
    # The whole step, not only its name (S7-6: a session that went straight on skipped the subagent and the review).
    print(pipeline_hook.step_text(project, st, index, _last_host(project), with_skill=False)[0], end="")


def _pipeline_cmd(args):
    """Step 7 (D-066): carry a product through its stages; `agylite next` and the prompt hook follow the same order."""
    from .context import pipeline_hook
    from .events import emit
    from .project import lifecycle, pipeline, plan_index, reconcile, state as pstate
    project = _project_ref(args)
    st = pstate.load_state(project)
    cmd = args.pipeline_cmd
    args.host = getattr(args, "host", None) or _last_host(project)

    def changed(what, **details):
        emit(project, "STATE_UPDATED", details={"change": f"pipeline_{what}", **details})

    def show_next(st):
        index = plan_index.load_index(project, st)
        print(pipeline_hook.step_text(project, st, index, args.host, with_skill=False)[0], end="")
    try:
        if cmd == "start":
            pitch = " ".join(args.pitch)
            if st and st.get("pipeline"):
                raise pipeline.PipelineError("this project already has a pipeline: agylite pipeline status")
            if not pitch.strip():
                raise pipeline.PipelineError("say in one sentence what to build")
            if st is None:
                stage = lifecycle.detect_stage(project.root)
                pstate.save_state(project, pstate.new_state(project, stage, lifecycle.detect_stack(project.root)))
                reconcile.register(project)
                st = pstate.require_state(project)
            if not st.get("product"):
                _store_detected(project, pitch)
            pipeline.start(project, pstate.require_state(project), pitch)
            written = pipeline.write_docs(project, ["PRD.md"])
            qs, _ = _open_questions(project, pitch)
            changed("started")
            st = pstate.require_state(project)
            from .production.detect import line
            print(f"pipeline started: {st['pipeline']['pitch']}\nproduct: {line(st.get('product')) or 'unknown'}"
                  + "".join(f"\n  + {w}" for w in written))
            if qs:
                print("ask the owner, in one message:")
            for q in qs:
                print(f"- {q['id']} ({q['priority']}): {' '.join(q['question'].split())}\n  record: "
                      + (q.get("answer_with") or f'agylite project answer {q["id"]} "<answer>"'))
            print("Wait for the answers; then:" if qs else "", end="\n" if qs else "")
            show_next(st)
            return 0
        if not st or not st.get("pipeline"):
            raise pipeline.PipelineError('this project has no pipeline: agylite pipeline start "<what to build>"')
        index = plan_index.load_index(project, st)
        if cmd == "status":
            if args.json:
                rows = pipeline.stages(project, st, index)
                _print({"pitch": st["pipeline"]["pitch"], "stages": rows, "run": st["pipeline"].get("run"),
                        "last_run": st["pipeline"].get("last_run"), "next": pipeline.next_step(project, st, index, rows)}, True)
            else:
                print("\n".join(pipeline.status_lines(project, st, index)))
            return 0
        if cmd == "task":
            step = pipeline.next_step(project, st, index)
            task = pipeline.find_task(index, args.task) if args.task else step["task"]
            if task is None:
                show_next(st)
                return 0
            print("\n".join(pipeline_hook.work_order(project, st, index, task, args.host)))
            return 0
        if cmd == "approve":
            written = pipeline.approve(project, st, index, args.stage, args.by)
            changed("approved", stage=args.stage, by=args.by)
            print(f"{args.stage} approved by {args.by}" + "".join(f"\n  + {w}" for w in written))
            show_next(pstate.require_state(project))
            return 0
        if cmd == "fix":
            result = pipeline.fix(project, st, index, args.task, " ".join(args.what))
            if not result["blocked"]:
                print(f"{result['task']}: fix round {result['round']} recorded; send it back with what must be fixed")
                return 0
            print(f"{result['task']} is BLOCKED: it still fails after {result['round']} fix rounds. Stop and tell the owner "
                  "what was tried and what you saw.")
            st = pstate.require_state(project)
            if st["pipeline"].get("run"):
                pipeline.end_run(project, st, plan_index.load_index(project, st), f"{result['task']} still fails after "
                                 f"{result['round']} fix rounds")
            return 3
        if cmd == "auto":
            run = pipeline.auto(project, st, index, args.tasks, args.hours)
            changed("run_started", tasks=run["max_tasks"], deadline=run["deadline"])
            print(f"started {pipeline.run_line(run)}")
            if args.host != "claude-code":
                print("This host has no Stop hook: after each task run `agylite pipeline task` and go on until it says to stop.")
            show_next(pstate.require_state(project))
            return 0
        if cmd == "stop":
            last = pipeline.end_run(project, st, index, args.reason or "it was stopped with `agylite pipeline stop`")
            print(f"unattended run ended: {last['reason']}; tasks finished: {last['tasks']}. The handoff says what is left."
                  if last else "no unattended run is active")
            if last:
                changed("run_ended", reason=last["reason"], tasks=last["tasks"])
            return 0
    except (pipeline.PipelineError, lifecycle.TransitionError) as exc:
        print(f"agylite pipeline: {exc}", file=sys.stderr)
        return 3
    return 2


def _last_host(project):
    import json

    from .events.log import CURRENT_SESSION, sessions_dir
    try:
        return json.loads((sessions_dir(project) / CURRENT_SESSION).read_text(encoding="utf-8")).get("host")
    except (OSError, ValueError):
        return None


def _store_detected(project, pitch):
    from datetime import date

    from .production import detect
    from .project import state as pstate
    found = detect.classify(pitch, project.root)
    product = {**{k: found[k] for k in ("type", "also", "facets", "markets", "unknown")}, "source": "detected",
               "decided": date.today().isoformat()}
    pstate.update_state(project, lambda s: s.__setitem__("product", product))


def _plan_cmd(args):
    from .project import plan_index, reconcile, state as pstate
    project = _project_ref(args)
    st = pstate.require_state(project)
    index = plan_index.load_index(project, st, rebuild=args.plan_cmd == "index" and args.rebuild)
    if index is None:
        print(f"no plan at {plan_index.plan_file(project, st)} (`agylite project init --docs` creates one)",
              file=sys.stderr)
        return 1
    cmd = args.plan_cmd

    def screened(text, what):
        """G2 F: the plan steers later sessions, so its text is checked on the way in and out; it warns, never blocks."""
        from .events import injection
        from .paths import current_bundle
        seen = injection.check(text or "", current_bundle())
        if seen["findings"]:
            print(injection.warning(seen, what), file=sys.stderr)
        return seen["text"]

    if cmd == "index":
        if args.json:
            _print(index, True)
        else:
            for p in index["phases"]:
                mark = "*" if p["phase_id"] == index["current_phase"] else " "
                flags = ",".join(f for f in ("security", "design", "testing") if p[f"{f}_flags"]) or "—"
                print(f"{mark} {p['phase_id']:5} {p['status']:22} {p['phase_name']}  tasks {len(p['tasks'])}"
                      f"  active {', '.join(p['active_tasks']) or '—'}  flags {flags}")
        return 0
    if cmd == "show":
        print(screened(plan_index.phase_section(project, st, index, args.phase), f"phase {args.phase} of the plan"), end="")
        return 0
    if cmd == "locate":
        best, ranking = reconcile.locate_phase(index, " ".join(args.request), args.paths or ())
        _print({"phase": best and {"phase_id": best["phase_id"], "phase_name": best["phase_name"]},
                "ranking": ranking[:5]}, args.json)
        return 0
    if cmd == "add-task":
        task, reopened = reconcile.add_task(project, st, index, args.phase,
                                            screened(" ".join(args.title), "the new task's title"),
                                            capabilities=args.capability or (), depends=", ".join(args.depends or []) or None,
                                            acceptance=screened(args.acceptance, "the new task's acceptance text"))
        plan_index.load_index(project, st, rebuild=True)
        print(f"{task['id']} added to {args.phase}" + (" (phase reopened)" if reopened else ""))
        return 0
    if cmd == "set-status":
        pending = [q for q in st.get("pending_questions") or [] if q not in (st.get("answers") or {})]
        if pending and args.status.upper() == "IN_PROGRESS" and not args.item.upper().startswith("P"):
            print(f"agylite plan: blocking requirements questions are unanswered: {', '.join(pending)}\n"
                  f"  answer each first: agylite project answer <id> \"<answer>\" "
                  f"(the questions: agylite project questions \"<request>\")", file=sys.stderr)
            return 3
        if st.get("pipeline") and args.status.upper() == "IN_PROGRESS" and (why := _pipeline_refuses(project, st, index, args.item)):
            print(f"agylite plan: {why}", file=sys.stderr)
            return 3
        closing = st.get("pipeline") and args.status.upper() in ("VERIFIED", "COMPLETED")
        left = []
        if closing:
            from .project import pipeline
            task = pipeline.find_task(index, args.item) if not args.item.upper().startswith("P") else None
            left = pipeline.rules_left(project, task) if task else []
            untouched = [r["id"] for r in left if r["status"] == "MISSING"]
            if untouched:
                print(f"agylite plan: {len(untouched)} rules of {args.item} have no answer yet in docs/PRODUCTION_READINESS.md: "
                      f"{', '.join(untouched[:10])}. `agylite pipeline task {args.item}` lists them.", file=sys.stderr)
                return 3
        old = reconcile.set_status(project, st, index, args.item, args.status.upper(), args.evidence)
        index = plan_index.load_index(project, st, rebuild=True)
        print(f"{args.item}: already {old} (unchanged)" if old == args.status.upper()
              else f"{args.item}: {old} → {args.status.upper()}")
        if left:
            print(f"carried forward, still open: {', '.join(r['id'] for r in left)}. Going live is refused while a blocker is open.")
        if closing and old != args.status.upper():
            _after_task(project, index)
        return 0
    if cmd == "reconcile":
        from .routing import Router
        report = reconcile.reconcile(project, st, Router(), screened(" ".join(args.request), "the request added to the plan"),
                                     args.paths or (), screened(args.new_phase, "the new phase's name"))
        report.pop("route", None) if report["status"] == "planned" else None
        _print(report, args.json)
        return 0 if report["status"] == "planned" else 3
    return 2


def _decide_cmd(args):
    from .project import decisions
    project = _project_ref(args)
    if args.decide_cmd == "add":
        entry = decisions.add(project, kind=args.kind, topic=args.topic, decision=args.decision, reason=args.reason,
                              alternatives=args.alternative or (), impact=args.impact or "",
                              supersedes=args.supersedes, tags=args.tag or ())
        print(f"{entry['decision_id']} recorded ({entry['kind']}: {entry['topic']})")
        return 0
    if args.decide_cmd == "list":
        rows = decisions.find(project, kind=args.kind, topic=args.topic, status=None if args.all else "ACTIVE")
        for d in rows:
            print(f"{d['decision_id']}  {d['status']:10} {d['kind']:14} {d['topic']}: {d['decision']}")
        return 0
    if args.decide_cmd == "show":
        match = [d for d in decisions.load(project)["decisions"] if d["decision_id"] == args.id]
        if not match:
            print(f"no decision {args.id}", file=sys.stderr)
            return 1
        _print(match[0], args.json)
        return 0
    return 2


def _events_cmd(args):
    import json

    from .events import emit, read
    from .events import rules_cel
    from .events.redact import redact
    from .paths import current_bundle
    project = _project_ref(args)
    if args.events_cmd == "list":
        rows = read(project, event=args.type, session_id=args.session, limit=args.tail)
        if args.json:
            print(json.dumps(rows, indent=1, ensure_ascii=False))
        else:
            for r in rows:
                caps = f" [{', '.join(r['capabilities'][:3])}{'…' if len(r['capabilities']) > 3 else ''}]" if r["capabilities"] else ""
                what = _event_summary(r.get("details") or {})
                print(f"{r['ts']}  {r['event']:28} {r['severity']:8} {r.get('session_id') or '-':22}{caps}"
                      + (f"  {what}" if what else ""))
        return 0
    rules_dir = rules_cel.rules_dir_for(current_bundle())
    if rules_dir is None:
        print("no bundled detection rules (install the bundle: scripts/install)", file=sys.stderr)
        return 1
    rules = rules_cel.load_rules(rules_dir)
    if args.events_cmd == "rules":
        failed, total = [], 0
        for rule in rules:
            for name, verdict, ok in rules_cel.run_embedded_tests(rule) if args.test else []:
                total += 1
                if not ok:
                    failed.append(f"{rule['id']}::{name} (expected {verdict})")
        print(f"{len(rules)} rules from {rules_dir}")
        if args.test:
            print(f"embedded tests: {total - len(failed)}/{total} pass")
            for f in failed:
                print(f"  ✗ {f}")
        return 1 if failed else 0
    # observe: Beacon-shaped tool events from a host adapter (stdin JSON object or JSON lines)
    raw = sys.stdin.read().strip()
    incoming = json.loads(raw) if raw.startswith("[") else [json.loads(line) for line in raw.splitlines() if line.strip()]
    findings = []
    for event in incoming:
        sid = (event.get("session") or {}).get("id") or _session_id(args) or "unknown"
        event.setdefault("session", {})["id"] = sid
        buf = project.data_dir / "events" / "observed" / f"{sid}.jsonl"
        from .isolation import atomic, guard_for
        guard_for(project).check(buf, "write")
        history = [json.loads(line) for line in buf.read_text(encoding="utf-8").splitlines()] if buf.is_file() else []
        reported = {r["details"].get("rule") for r in read(project, event="RISK_DETECTED", session_id=sid)}
        for hit in rules_cel.detect(rules, history + [event]):
            if hit["id"] in reported:
                continue
            severity = hit["severity"] if hit["severity"] in ("low", "medium", "high", "critical") else "medium"
            emit(project, "RISK_DETECTED", session_id=sid, severity=severity,
                 details={"rule": hit["id"], "title": hit["title"], "reason": hit["reason"],
                          "action": (event.get("event") or {}).get("action")})
            findings.append(hit)
            reported.add(hit["id"])
        history = (history + [redact(event)])[-200:]
        atomic.write_text(buf, "".join(json.dumps(h, sort_keys=True) + "\n" for h in history))
    print(json.dumps({"findings": findings}, indent=1))
    return 0


def _runtime_cmd(args):
    from .paths import current_bundle, agylite_home
    from .runtimes import graphify
    home, bundle = agylite_home(), current_bundle()
    from .runtimes import unlazy
    if args.runtime_cmd == "status":
        from .runtimes import uiux
        from .runtimes import brag, seo
        from .runtimes import archify, browser as browser_rt, designlang, gstack, research, taste, youtube
        _print({"runtimes": [graphify.health(home, bundle), unlazy.health(home), uiux.health(bundle),
                             taste.health(bundle, home), designlang.health(home), seo.health(home, bundle),
                             brag.health(home, bundle), archify.health(bundle), youtube.health(bundle, home),
                             research.health(home, bundle), browser_rt.health(home), gstack.health(home)]}, args.json)
        return 0
    if args.runtime_cmd == "unlazy-hook":
        before = unlazy.stop_hook_commands()
        try:
            p = unlazy.stop_hook(home, enable=args.enable)
        except unlazy.UnlazyError as exc:
            print(f"agylite runtime unlazy-hook: {exc}", file=sys.stderr)
            return 1
        print((p.stdout or p.stderr).strip())
        after = unlazy.stop_hook_commands()   # MP3 §3.2: say exactly what changed in the user's settings
        added, removed = [c for c in after if c not in before], [c for c in before if c not in after]
        print("~/.claude/settings.json: " + ("; ".join([f"added Stop hook `{c}`" for c in added] +
                                                       [f"removed Stop hook `{c}`" for c in removed]) or "unchanged"))
        return p.returncode
    if args.name == "brag":
        from .runtimes import brag
        try:
            _print(brag.install_music(home, bundle), args.json)
        except (brag.BragError, OSError) as exc:
            print(f"agylite runtime install: {exc}", file=sys.stderr)
            return 1
        return 0
    if args.name in ("browser", "gstack"):   # D-049: pinned Playwright + Chromium; gstack full (owner settings)
        from .runtimes import browser as browser_rt, gstack
        try:
            _print((browser_rt if args.name == "browser" else gstack).install(home), args.json)
        except (browser_rt.BrowserError, gstack.GstackError, OSError) as exc:
            print(f"agylite runtime install: {exc}", file=sys.stderr)
            return 1
        return 0
    if args.name == "research":   # MP5 §1.2: Agent-Reach at the audited commit + constraints.txt; no extras
        import subprocess

        from .runtimes import research
        try:
            _print(research.install(home, bundle), args.json)
        except (research.ResearchError, OSError, subprocess.CalledProcessError) as exc:
            print(f"agylite runtime install: {exc}", file=sys.stderr)
            return 1
        return 0
    if args.name == "designlang":
        from .runtimes import designlang
        try:
            _print(designlang.install(home), args.json)
        except (designlang.DesignlangError, OSError) as exc:
            print(f"agylite runtime install: {exc}", file=sys.stderr)
            return 1
        return 0
    if args.name == "seo":
        from .runtimes import seo
        extras = [e for e in ("browser", "reports") if getattr(args, e, False)]
        try:
            _print(seo.install(home, bundle, extras), args.json)
        except (seo.SEOError, OSError) as exc:
            print(f"agylite runtime install: {exc}", file=sys.stderr)
            return 1
        return 0
    src = graphify.source_dir(bundle)
    if src is None:
        print("agylite runtime: no active bundle with files/graphify (run `agylite bundle build`)", file=sys.stderr)
        return 1
    try:
        info = graphify.install(home, src)
    except (graphify.GraphifyError, OSError) as exc:
        print(f"agylite runtime install: {exc}", file=sys.stderr)
        return 1
    _print(info, args.json)
    return 0


def _codebase_cmd(args):
    from .codebase import affected
    from .paths import current_bundle
    from .runtimes.graphify import Graphify, GraphifyBlocked, GraphifyError
    project = _project_ref(args)
    if args.codebase_cmd == "affected":
        result = affected(project, args.paths, bundle_dir=current_bundle(), depth=args.depth,
                          use_graph=not args.structural, force_update=args.update)
        if args.json:
            _print(result, True)
            return 0
        if result["notice"]:
            print(f"! {result['notice']}")
        print(f"changed ({result['source']}): {', '.join(result['changed']) or '—'}")
        print(f"files ({result['method']}, ≤{result['limit']}):")
        for f in result["files"]:
            print(f"  {f['file']}  [{f['reason']}]")
        print("tests:")
        for t in result["tests"]:
            print(f"  {t['file']}  [{t['reason']}]")
        if any(result["omitted"].values()):
            print(f"omitted by the code-surface limit: {result['omitted']['files']} files, {result['omitted']['tests']} tests")
        for u in result["unknown"]:
            print(f"  ? {u['path']}: {u['reason']}")
        return 0
    try:
        g = Graphify(project, project.home, current_bundle())
        if args.codebase_cmd == "update":
            from .codebase import structural
            files, _ = structural.scan(project.root.resolve())
            _print(g.ensure_graph(structural.fingerprint(project.root.resolve(), files), force=args.force), args.json)
            return 0
        if not g.graph_json.is_file():
            print("agylite codebase: no graph yet; run `agylite codebase update`", file=sys.stderr)
            return 1
        p = g.passthrough(args.codebase_cmd, args.terms + (["--budget", str(args.budget)] if args.budget else []))
    except GraphifyBlocked as exc:
        print(f"agylite codebase: {exc}", file=sys.stderr)
        return 2
    except GraphifyError as exc:
        print(f"agylite codebase: {exc}", file=sys.stderr)
        return 1
    print(p.stdout, end="")
    if p.returncode:
        print(p.stderr, end="", file=sys.stderr)
    return p.returncode


def _gates_cmd(args):
    from .paths import agylite_home
    from .runtimes import unlazy
    project = _project_ref(args)
    extra = [*(["--jobs", str(args.jobs)] if args.jobs else []), *(["--timeout", str(args.timeout)] if args.timeout else [])]
    try:
        p = unlazy.gates(agylite_home(), args.mode, args.files, project.root, extra)
    except unlazy.UnlazyError as exc:
        print(f"agylite gates: {exc}", file=sys.stderr)
        return 2
    print(p.stdout, end="")
    print(p.stderr, end="", file=sys.stderr)
    return p.returncode


def _research_cmd(args):
    """MP5 §1.2: read-only research through the allow-listed tools; credentials only via `enable` (hidden input)."""
    import getpass
    import json as _json
    import re as _re

    from .paths import agylite_home, current_bundle
    from .research import secrets, web
    from .runtimes import research as rr
    home, bundle, cmd = agylite_home(), current_bundle(), args.research_cmd
    as_json = getattr(args, "json", False)

    def out(data, text):
        print(_json.dumps(data, indent=1, ensure_ascii=False) if as_json else text)

    def tool_output(p, name):
        if p.returncode:
            print(f"agylite research {name}: {(p.stderr or p.stdout).strip()[-400:]}", file=sys.stderr)
            return p.returncode
        print(p.stdout, end="")
        return 0

    try:
        if cmd == "doctor":
            rows = rr.doctor(home, bundle)
            out(rows, "\n".join(f"{k}: {v}" for k, v in rows.items()))
            return 0
        if cmd == "enable":
            names = secrets.CHANNELS[args.channel]
            print(f"Enabling {args.channel} (read-only). Research then reads as your account: keep volume low; you "
                  f"accept the platform's terms-of-service risk. Paste the cookie value(s) from your browser's "
                  f"developer tools (Application → Cookies); input is hidden. Never a password.")
            values = {n: getpass.getpass(f"{n}: ").strip() for n in names}
            rr.add_extra(home, bundle, args.channel, log=lambda m: print(m, file=sys.stderr))
            where = secrets.store(home, args.channel, values)
            print(f"{args.channel}: enabled (stored in {'the macOS Keychain' if where == 'keychain' else '~/.agylite/secrets/research.env, mode 0600'})")
            return 0
        if cmd == "disable":
            removed = secrets.delete(home, args.channel)
            print(f"{args.channel}: disabled" + (" (credentials deleted)" if removed else " (nothing was stored)"))
            return 0
        if cmd == "read":
            if not args.direct:
                marker = rr.tmp_dir(home) / f".jina-warned-{_session_id(args) or 'default'}"
                if not marker.exists():
                    print("agylite research: the page URL is sent to r.jina.ai (use --direct to read it on this "
                          "machine)", file=sys.stderr)
                    marker.touch()
            from .events import injection
            page = web.read(args.url, direct=args.direct)
            seen = injection.check(page["text"], bundle)
            seen_title = injection.check(page["title"], bundle)
            seen["findings"] += seen_title["findings"]
            page = {**page, "title": seen_title["text"], "text": seen["text"], "injection": seen["findings"],
                    "injection_checked": seen["checked"]}
            warn = injection.warning(seen, "this page")
            if not seen["checked"]:
                print("agylite research: this page was not checked for hidden instructions (no bundle installed)",
                      file=sys.stderr)
            slug = _re.sub(r"[^a-z0-9]+", "-", args.url.lower().split("://", 1)[-1])[:80].strip("-")
            path = rr.tmp_dir(home) / f"read-{slug}.md"
            path.write_text((warn + "\n\n" if warn else "") + page["text"], encoding="utf-8")
            text = page["text"] if len(page["text"]) <= args.max_chars else (
                page["text"][: args.max_chars] + f"\n\n[… {len(page['text']) - args.max_chars} more characters in {path}]")
            out({**page, "file": str(path)},
                (warn + "\n\n" if warn else "") + f"# {page['title'] or args.url}\nsource: {args.url} (via {page['via']}) · full text: {path}\n\n{text}")
            return 0
        if cmd == "rss":
            feed = rr.rss(home, bundle, args.feed, args.limit)
            out(feed, f"# {feed['title']}\n" + ("".join(f"- {e['title']} — {e['link']} ({e['published']})\n"
                                                      for e in feed["entries"]) or f"(no entries {feed['error']})"))
            return 0
        if cmd == "video":
            if not (args.subs or args.meta or args.comments):
                args.meta = True
            r = rr.video(home, bundle, args.url, subs=args.subs, meta=args.meta, comments=args.comments)
            lines = []
            if r.get("meta"):
                m = r["meta"]
                lines += [f"# {m['title']}", f"channel: {m['channel'] or m['uploader']} · date: {m['upload_date']} · "
                          f"duration: {m['duration']}s · views: {m['view_count']}", f"url: {m['webpage_url'] or args.url}"]
                lines += [f"chapter {c['at']} {c['title']}" for c in m.get("chapters") or []]
                lines += ["", (m.get("description") or "").strip()]
            for k in ("meta_error", "subs_error"):
                if r.get(k):
                    lines.append(f"[{k.split('_')[0]} unavailable: {r[k]}]")
            if r.get("transcript"):
                lines += ["", f"## transcript ({r['subtitle_file']}, repeated caption lines removed)"]
                lines += [f"[{x['at']}] {x['text']}" for x in r["transcript"]]
            if r.get("comments") is not None:
                lines += ["", f"## top comments ({len(r['comments'])}, best-effort)"]
                lines += [f"- ({c['likes']}) {c['author']}: {c['text']}" for c in r["comments"]]
            lines += ["", "files: " + ", ".join(r["files"])] if r["files"] else []
            out(r, "\n".join(lines))
            return 0
        if cmd == "video-search":
            rows = rr.video_search(home, bundle, args.query, args.n)
            out(rows, "".join(f"- {v['title']} — {v['channel']} · {v['views']} views · {v['url']}\n" for v in rows))
            return 0
        if cmd == "channel":
            data = rr.channel(home, bundle, args.url, args.n)
            rows = web.swipe_rows(data, args.url)
            if args.swipe:
                target = (_project_ref(args).root / args.swipe) if not Path(args.swipe).is_absolute() else Path(args.swipe)
                have = _json.loads(target.read_text(encoding="utf-8")) if target.is_file() else []
                seen = {r["url"] for r in have}
                have += [r for r in rows if r["url"] not in seen]
                target.write_text(_json.dumps(have, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
                print(f"{target}: {len(rows)} videos from {rows[0]['channel'] if rows else args.url} "
                      f"({len(have)} in the file); next: agylite youtube swipe {target} --min 2.0")
                return 0
            out(rows, "".join(f"- {r['views']:>10,} views · {r['title']} · {r['url']}\n" for r in rows)
                or "(no videos with view counts)")
            return 0
        if cmd == "github":
            rows = rr.github(home, bundle, args.query, args.type, args.n)
            out(rows, "".join(f"- {r.get('fullName') or r.get('title') or r.get('path')} — "
                              f"{r.get('description') or (r.get('repository') or {}).get('nameWithOwner', '')} "
                              f"{('★' + str(r['stargazersCount'])) if 'stargazersCount' in r else ''} {r.get('url')}\n"
                              for r in rows))
            return 0
        if cmd == "x":
            return tool_output(rr.x(home, bundle, args.query, args.n), "x")
        if cmd == "reddit":
            if not (args.query or args.read):
                print("agylite research reddit: give a query or --read <post-id>", file=sys.stderr)
                return 2
            return tool_output(rr.reddit(home, bundle, args.query, sub=args.sub, n=args.n, read=args.read), "reddit")
    except (rr.ResearchError, web.ReadError, secrets.SecretError) as exc:
        print(f"agylite research {cmd}: {exc}", file=sys.stderr)
        return 1
    return 2


def _browser_check_cmd(args):
    """D-049: the browser check (`agylite verify --browser` runs this); exit 0 PASSED, 1 FAILED, 2 not runnable."""
    from .paths import agylite_home
    from .runtimes import browser
    project = _project_ref(args)
    try:
        r = browser.check(project.root, agylite_home(), url=args.url, flows=args.flows)
    except browser.BrowserError as exc:
        print(f"agylite browser-check: {exc}", file=sys.stderr)
        return 2
    print(f"browser check: {r['result']} ({r['url']}) · evidence {r['dir']}")
    for d in r["defects"]:
        print(f"  ✗ {d}")
    return 0 if r["result"] == "PASSED" else 1


def _youtube_cmd(args):
    """MP5 §2.3: one stdlib tool from the bundle, run in the project, exit code preserved; `voice init` never overwrites."""
    from .paths import agylite_home, current_bundle
    from .runtimes import youtube
    project = _project_ref(args)
    bundle, home = current_bundle(), agylite_home()
    try:
        if args.tool == "status":
            _print(youtube.health(bundle, home), "--json" in args.args)
            return 0
        if args.tool == "voice":
            action = (args.args or ["status"])[0]
            if action not in ("init", "status"):
                print("agylite youtube voice: use `init` or `status`", file=sys.stderr)
                return 2
            info = (youtube.voice_init(bundle, home) if action == "init" else
                    {"voice": str(youtube.voice_path(home)), "status": youtube.voice_status(bundle, home)})
            if action == "init":
                print(f"{info['voice']}: {'created from the template' if info['created'] else info['status']}")
                print(info["next"])
            else:
                _print(info, "--json" in args.args)
            return 0
        return youtube.run(bundle, args.tool, args.args, cwd=project.root).returncode
    except youtube.YouTubeError as exc:
        print(f"agylite youtube: {exc}", file=sys.stderr)
        return 1


def _diagram_cmd(args):
    """MP5 §3.3: `agylite diagram <archify-command> …` with the exit code preserved; `status` reports node/Chrome."""
    from .paths import current_bundle
    from .runtimes import archify
    project = _project_ref(args)
    if args.args[:1] == ["status"]:
        _print(archify.health(current_bundle()), "--json" in args.args)
        return 0
    try:
        p, info = archify.run(current_bundle(), args.args, cwd=project.root,
                              log=lambda m: print(f"agylite diagram: {m}", file=sys.stderr))
    except archify.ArchifyError as exc:
        print(f"agylite diagram: {exc}", file=sys.stderr)
        return 1
    return p.returncode


def _design_cmd(args):
    from .design import tokens
    from .paths import current_bundle
    from .runtimes import uiux
    project = _project_ref(args)
    if args.design_cmd == "rules":   # D-067: the owner's UI rules with the CSS for glass and ambient light
        from .paths import repo_root
        print((repo_root() / "skills/agylite-design/references/ui-rules.md").read_text(encoding="utf-8").rstrip())
        return 0
    if args.design_cmd == "taste":   # MP4 §1.3: Taste v2.1 scripts from the bundle, run in the project
        from .paths import agylite_home
        from .runtimes import taste
        if args.script == "status":
            _print(taste.health(current_bundle(), agylite_home()), args.json)
            return 0
        try:
            return taste.run(current_bundle(), agylite_home(), args.script, args.args, cwd=project.root).returncode
        except taste.TasteError as exc:
            print(f"agylite design taste: {exc}", file=sys.stderr)
            return 1
    if args.design_cmd == "extract":   # MP4 §2.3: inspiration URLs → one DESIGN.md, then stop for the owner
        from .design import extract
        from .paths import agylite_home
        from .runtimes import designlang
        axes = {a: getattr(args, a) for a in extract.AXES if getattr(args, a, None)}
        if axes and len(args.urls) != 2:
            print("agylite design extract: --*-from axes need exactly two URLs", file=sys.stderr)
            return 2
        try:
            r = extract.run(project.root.resolve(), args.urls, runtime=designlang.runtime(agylite_home()),
                            out=args.out, primary=args.primary, dark=args.dark, depth=args.depth, axes=axes,
                            replace=args.replace, allow_local=args.allow_local)
        except (extract.ExtractError, designlang.DesignlangError) as exc:
            print(f"agylite design extract: {exc}", file=sys.stderr)
            return 2
        if args.json:
            _print(r, True)
            return 0
        s = r["summary"]
        print(f"palette: {', '.join(s['palette'])}\nfonts: {', '.join(s['fonts']) or '—'}\n"
              f"spacing base: {s['spacing_base'] or '—'}\nradii: {', '.join(map(str, s['radii'])) or '—'}")
        if r["overrides"]:
            print(f"design check overrides: {r['overrides']}")
        print(f"DESIGN.md: {r['design_md']}\nnotes: {r['merge_notes']}\nall outputs: {r['out']}")
        if r["needs_replace_decision"]:
            print("A DESIGN.md already exists, so this one was written beside it. Ask the owner before replacing it "
                  "(rerun with --replace).")
        print("Stop here: the owner reviews DESIGN.md. Write no UI code until it is approved, then record it:\n"
              '  agylite decide add --kind design --topic DESIGN.md --decision "DESIGN.md approved" --reason "<who, when>"')
        return 0
    if args.design_cmd == "check":
        result = tokens.check(project.root.resolve())
        if result["overrides"]:   # MP4 §2.3: the first use of DESIGN.md's overrides is recorded once
            from .project import decisions
            try:
                if not decisions.find(project, kind="design", topic="design-check-overrides"):
                    decisions.add(project, kind="design", topic="design-check-overrides",
                                  decision=f"design check uses the DESIGN.md limits {result['overrides']}",
                                  reason="The approved DESIGN.md needs more than config/design.yaml allows (MP4 §2.3)")
            except decisions.DecisionError as exc:
                print(f"note: decision not recorded ({exc})", file=sys.stderr)
        if args.json:
            _print(result, True)
        else:
            for c in result["checks"]:
                fix = f"  → {c['why']}" if c["status"] == "FAIL" else ""
                print(f"{c['status']:4}  {c['check']:16} {c['count']:>3} (limit {c['limit']})  {', '.join(map(str, c['values']))}{fix}")
            print(f"design check: {result['status']}" + ("" if result["design_md"] else " · no DESIGN.md"))
        return 1 if result["status"] == "FAIL" else 0
    try:
        if args.design_cmd == "search":
            p = uiux.search(current_bundle(), " ".join(args.query), domain=args.domain, stack=args.stack,
                            max_results=args.max_results, as_json=args.json, cwd=project.root)
        else:
            p = uiux.design_system(current_bundle(), project, " ".join(args.query), project_name=args.project_name,
                                   persist=args.persist, page=args.page, force=args.force,
                                   dials={"variance": args.variance, "motion": args.motion, "density": args.density})
    except uiux.UIUXError as exc:
        print(f"agylite design: {exc}", file=sys.stderr)
        return 1
    print(p.stdout, end="")
    print(p.stderr, end="", file=sys.stderr)
    return p.returncode


def _verify_cmd(args):
    from .paths import current_bundle
    from .project import state as pstate
    from .verify import engine, evidence
    project = _project_ref(args)
    kinds = ["test"] if args.command == "test" else (args.kind or None)
    if args.plan:
        impact, selected = engine.plan_for(project, args.paths, full=args.all, kinds=kinds,
                                           include_e2e=args.include_e2e, bundle_dir=current_bundle(),
                                           inspect=getattr(args, "inspect", None),
                                           diagrams=getattr(args, "diagram", None), browser=getattr(args, "browser", False),
                                           url=getattr(args, "url", None), flows=getattr(args, "flows", None))
        _print(engine.describe(selected, impact), args.json)
        return 0
    try:
        record, rel, results = engine.verify(project, args.paths, full=args.all, kinds=kinds,
                                             include_e2e=args.include_e2e, task=args.task,
                                             bundle_dir=current_bundle(), timeout=args.timeout,
                                             session_id=_session_id(args), inspect=getattr(args, "inspect", None),
                                             diagrams=getattr(args, "diagram", None),
                                             browser=getattr(args, "browser", False), url=getattr(args, "url", None),
                                             flows=getattr(args, "flows", None))
    except evidence.EvidenceError as exc:
        print(f"agylite verify: {exc}", file=sys.stderr)
        return 1
    if args.json:
        _print({**record, "evidence": rel}, True)
    else:
        for r in results:
            n = " ".join(f"{k}={r[k]}" for k in ("passed", "failed", "skipped") if k in r)
            print(f"{r['result']:8} {r['kind']:9} {r['name']:12} exit {r['exit_code']:<3} {n}"
                  + (" (flaky)" if r.get("flaky") else ""))
            for d in r.get("diagnosis", [])[:6]:
                print(f"           {d}")
        print(f"verification: {record['result']} · evidence {rel}")
    return 0 if record["result"] == "PASSED" else 1


def _seo_cmd(args):
    from .paths import current_bundle, agylite_home
    from .runtimes import seo
    from .seo import authorization
    project = _project_ref(args)
    if args.seo_cmd == "authorize":
        try:
            entry = authorization.grant(project, site=args.site, task=args.task, reason=args.reason, hours=args.hours)
        except authorization.AuthorizationError as exc:
            print(f"agylite seo authorize: {exc}", file=sys.stderr)
            return 2
        _print(entry, args.json)
        return 0
    if args.seo_cmd == "evidence":
        try:
            rows = seo.capture_report(agylite_home(), current_bundle(), Path(args.run_dir))
        except seo.SEOError as exc:
            print(f"agylite seo evidence: {exc}", file=sys.stderr)
            return 1
        if args.json:
            _print(rows, True)
        else:
            for r in rows:
                print(f"{r['url']}\n  presence claims: [{r['presence']['label']}] {r['presence']['why']}"
                      f"\n  absence claims:  [{r['absence']['label']}] {r['absence']['why']}")
        return 0
    rest = [a for a in args.args if a != "--"]
    try:
        cmd, action = seo.check_command(rest)
        if (cmd, action) in seo.LIVE_WRITE:
            site = rest[rest.index("--site") + 1] if "--site" in rest[:-1] else None
            authorization.require(project, args.authorization, action=action, site=site)
        print(f"[agylite] running beyondseo {cmd}… (network; results print when it finishes, Ctrl+C to stop)",
              file=sys.stderr, flush=True)
        p, out = seo.run(project, agylite_home(), current_bundle(), rest)
    except (seo.SEOError, authorization.AuthorizationError) as exc:
        print(f"agylite seo: {exc}", file=sys.stderr)
        return 2
    print(p.stdout, end="")
    print(p.stderr, end="", file=sys.stderr)
    if out:
        print(f"[agylite] output: {out}")
    return p.returncode


def _media_cmd(args):
    from .paths import current_bundle, agylite_home
    from .runtimes import brag
    project = _project_ref(args)
    try:
        if args.media_cmd == "plan":
            _print(brag.plan(project, current_bundle(), full=args.full), args.json)
            return 0
        p = brag.music_cues(agylite_home(), current_bundle(), Path(args.audio),
                            Path(args.out) if args.out else project.root / "brag-output" / "audio")
    except brag.BragError as exc:
        print(f"agylite media: {exc}", file=sys.stderr)
        return 1
    print(p.stdout, end="")
    print(p.stderr, end="", file=sys.stderr)
    return p.returncode


def _adapters_cmd(args):
    from .adapters import all_adapters, get
    adapters = [get(args.host)] if getattr(args, "host", None) else all_adapters()
    if args.adapters_cmd == "status":
        _print({"hosts": [a.status() for a in adapters]}, args.json)
        return 0
    if args.adapters_cmd == "render":
        if args.check:
            stale = {a.host: a.stale() for a in adapters if a.stale()}
            for host, files in stale.items():
                print(f"  ✗ {host}: {', '.join(files)} out of date (run `agylite adapters render`)")
            print("adapter files: " + ("current" if not stale else f"{sum(map(len, stale.values()))} stale"))
            return 1 if stale else 0
        for a in adapters:
            for rel in a.write_repo_files():
                print(f"{a.host}: wrote {rel}")
        return 0
    try:
        done = adapters[0].install() if args.adapters_cmd == "install" else adapters[0].uninstall()
    except (NotImplementedError, FileExistsError) as exc:
        print(f"agylite adapters {args.adapters_cmd}: {exc}", file=sys.stderr)
        return 1
    for d in done:
        print(f"{args.adapters_cmd}ed {d}")
    return 0


def _dashboard_cmd(args):
    from .dashboard.server import Dashboard
    project = _project_ref(args)
    try:
        d = Dashboard(project, port=args.port, demo=args.demo,
                      sleep_after=args.idle_minutes * 60 if args.idle_minutes is not None else None)
    except OSError as exc:
        print(f"agylite dashboard: cannot listen on 127.0.0.1:{args.port} ({exc})", file=sys.stderr)
        return 1
    print(f"Agent Office for {project.name}: {d.url}" + ("  (demo replay)" if args.demo else ""), flush=True)
    print("Read-only · 127.0.0.1 only · stops after it has been idle, or with Ctrl+C.", flush=True)
    if args.open:
        import webbrowser
        webbrowser.open(d.url)   # the user's own browser shows the page; the OS never drives it
    reason = d.serve()
    print(f"dashboard stopped ({reason})")
    return 0


def _update_cmd(args):
    from .events import emit
    from .paths import agylite_home
    from .update import UpdateError, gc, rollback, update
    home = agylite_home()
    try:
        if args.command == "update" and (args.review or args.latest or args.approve or args.reject or args.pending):
            return _update_review(args, home)
        if args.command == "update" and (args.check or args.promote or args.schedule):
            from .update import track
            if args.schedule:
                path = track.schedule(home, enable=args.schedule == "install")
                print(f"weekly update job {'installed' if args.schedule == 'install' else 'removed'}: {path}")
                return 0
            if args.promote:
                changed = track.promote(home)
                print("pins promoted into docs/audit/evidence: " + (", ".join(changed) or "none changed"))
                return 0
            repos = [args.repo] if args.repo else None
            if args.check:
                rows = track.check(home, repos=repos)
                if args.json:
                    _print(rows, True)
                else:
                    for x in rows:
                        print(f"{x['repo']:11} {x['track']:8} {x['pinned'][:7]} → {(x['latest'] or '???????')[:7]}  "
                              f"{x['status']}{'' if x['due'] else ' (not due)'}{'  ' + x['error'] if x.get('error') else ''}")
                return 0
        if args.command == "update":
            if not (args.repo and args.sha):
                print("agylite update: give <repo> <sha>, or use --check / --latest", file=sys.stderr)
                return 2
            r = update(home, args.repo, args.sha, source=Path(args.source) if args.source else None,
                       self_test=args.self_test)
            if r["status"] == "activated":
                emit(_project_ref(args), "UPSTREAM_UPDATED", severity="medium",
                     details={k: r[k] for k in ("repo", "from", "to", "bundle_id", "previous_bundle")})
        elif args.command == "rollback":
            r = rollback(home, args.to)
            emit(_project_ref(args), "UPSTREAM_ROLLBACK", severity="medium", details=r)
        else:
            r = gc(home, dry_run=args.dry_run)
    except (UpdateError, OSError) as exc:
        print(f"agylite {args.command}: {exc}", file=sys.stderr)
        return 1
    _print(r, args.json)
    return 0 if r.get("status", "ok") in ("activated", "ok") or args.command != "update" else 1


def _update_review(args, home):
    """MP6 (owner decision 2026-10-21): review → benchmark → the owner approves. Nothing activates automatically."""
    from .events import emit
    from .update import UpdateError
    from .update import review as rv
    if args.pending:
        rows = rv.pending(home)
        if args.json:
            _print(rows, True)
        else:
            for e in rows:
                print(f"{e['repo']:11} {e['from'][:7]} → {e['sha'][:7]}  {e['verdict']:20} build {e['build']:10} "
                      f"{'approvable' if e['approvable'] else 'not approvable'} · {e['review']}/REPORT.md")
            print(f"{len(rows)} reviewed update(s) pending" if rows else "no reviewed updates pending")
        return 0
    if args.approve:
        repo, _, sha = args.approve.partition("@")
        r = rv.approve(home, repo, sha or None, args.review if isinstance(args.review, str) else None)
        emit(_project_ref(args), "UPSTREAM_UPDATED", severity="medium",
             details={k: r[k] for k in ("repo", "from", "to", "bundle_id", "verdict", "who")})
        _print(r, args.json)
        return 0
    if args.reject:
        repo, _, sha = args.reject.partition("@")
        if not (sha and args.reason):
            print("agylite update --reject: give <repo>@<sha> and --reason \"…\"", file=sys.stderr)
            return 2
        _print(rv.reject(home, repo, sha, args.reason), args.json)
        return 0
    if args.latest:
        print("updates are review-and-approve (owner decision 2026-10-21); run `agylite update --approve …` after "
              "reading the report")
    repos = args.repo_list or ([args.repo] if args.repo else None)
    rep = rv.review(home, repos=repos, only_due=args.due or args.latest, tracks=args.track or None, to=args.to,
                    out=Path(args.out) if args.out else None, tier1_plan=args.tier1_plan,
                    log=lambda m: print(m, file=sys.stderr))
    if args.json:
        _print(rep, True)
    else:
        for r in rep["upstreams"]:
            n = len(r["commits"]) if isinstance(r.get("commits"), list) else r.get("commits", "—")
            print(f"{r['repo']:11} {str(n):>5} commits  {r['verdict']:20} {'; '.join(r.get('why') or [])[:110]}")
        print(f"report: {rep['dir']}/REPORT.md")
    return 0


def _guarded(func):
    """Expected user-facing errors print one line and exit 1 instead of a traceback."""
    def run(args):
        from .project.decisions import DecisionError
        from .project.lifecycle import TransitionError
        from .project.plan_index import PlanError
        from .project.reconcile import ReconcileError
        from .project.state import StateError
        try:
            return func(args)
        except (StateError, PlanError, ReconcileError, TransitionError, DecisionError) as exc:
            print(f"agylite {args.command}: {exc}", file=sys.stderr)
            return 1
    return run


def build_parser():
    parser = argparse.ArgumentParser(prog="agylite", description="Agylite")
    parser.add_argument("-v", "--version", action="version", version=f"agylite v{__version__}")
    sub = parser.add_subparsers(dest="command")

    for name, func, helptext in (("doctor", _doctor, "Check plugin structure, manifests, environment and no-MCP"),
                                 ("validate", _validate, "Run the validation suite")):
        p = sub.add_parser(name, help=helptext)
        p.add_argument("--root", help="Repository root to check (default: this package's repo)")
        p.set_defaults(func=func)
        if name == "validate":
            p.add_argument("--online", action="store_true", help="Verify pinned SHAs against GitHub")
            p.add_argument("--no-unittest", action="store_true", help="Skip running the unit test suite")

    p = sub.add_parser("benchmark", help="Measure the always-loaded context of installed host plugins")
    p.add_argument("--baseline", action="store_true", help="Old-model baseline only (default)")
    p.add_argument("--compare", action="store_true", help="OLD vs NEW per spec scenario: tokens, routing accuracy, speed")
    p.add_argument("--out", help="With --compare: also write the Markdown report here")
    p.add_argument("--plugins-root", help="Claude Code plugins dir (default: ~/.claude/plugins)")
    q = p.add_argument_group("quality (MP2: is Agylite as good as the upstream skill?)")
    q.add_argument("--quality", action="store_true", help="Quality benchmark instead of the token comparison")
    q.add_argument("--tier", type=int, choices=(0, 1), default=0, help="0: deterministic, free · 1: paid A/B sessions")
    q.add_argument("--suite", help="Tier 1 suite(s), comma-separated")
    q.add_argument("--arms", default="baseline,upstream,agylite")
    q.add_argument("--runs", type=int, default=1)
    q.add_argument("--tasks", help="Only these task ids (comma-separated)")
    q.add_argument("--dry-run", action="store_true", help="Print the session matrix; start nothing")
    q.add_argument("--yes-spend", action="store_true", help="Required to start paid sessions")
    q.add_argument("--max-sessions", type=int, help="Hard cap on paid sessions")
    q.add_argument("--model", help="Actor model id (default claude-opus-5-5)")
    q.add_argument("--judge-model", help="Grader/judge model id (default: the actor's)")
    q.add_argument("--bundle", help="Tier 0 / Tier 1 against this bundle directory, e.g. a reviewed update candidate "
                                    "(default: current)")
    q.add_argument("--baseline-save", help="Tier 0: save this run as the baseline file")
    q.add_argument("--compare-to", help="Tier 0: regression check against a saved baseline")
    q.add_argument("--report", help="Re-render a Tier 1 run directory's report")
    q.add_argument("--resume", help="Tier 1: continue a stopped run directory (keeps its valid cells, runs the rest)")
    q.add_argument("--reuse-from", help="Tier 1: new run reusing an earlier run's cells for the arms not in --arms "
                                        "(e.g. --arms agylite after an AgyLite change)")
    q.add_argument("--no-judge", action="store_true", help="Tier 1: skip the suite's final judging step (judge later "
                                                           "with --judge-runs)")
    q.add_argument("--judge-runs", metavar="OLD,NEW", help="Tier 1: one blind judge over two finished run directories "
                                                           "of --suite, both versions of a page side by side")
    p.set_defaults(func=_benchmark)

    p = sub.add_parser("bundle", help="Fetch pinned upstreams, build/verify/list the local capability bundle")
    bsub = p.add_subparsers(dest="bundle_cmd", required=True)
    b = bsub.add_parser("fetch", help="Clone the 14 pinned upstreams (network; explicit, D-023)")
    b.add_argument("--staging", help="Destination (default: $AGYLITE_HOME/staging/upstream)")
    b = bsub.add_parser("build", help="Build the bundle from staged upstreams")
    b.add_argument("--staging", help="Staged upstream snapshots (default: repo .staging/ or $AGYLITE_HOME/staging)")
    b.add_argument("--no-activate", action="store_true", help="Build without switching `current`")
    b.add_argument("--self-test", action="store_true", help="Run bundled runtime self-tests (Unlazy, UI/UX Pro Max)")
    b = bsub.add_parser("verify", help="Re-hash a bundle against its provenance")
    b.add_argument("bundle_id", nargs="?", help="Bundle id (default: current)")
    bsub.add_parser("list", help="List built bundles")
    p.set_defaults(func=_bundle)

    p = sub.add_parser("registry", help="Check, generate and inspect the capability registry")
    rsub = p.add_subparsers(dest="registry_cmd", required=True)
    r = rsub.add_parser("check", help="Validate cards, CARD.md and the generated registry (and the current bundle's)")
    r.add_argument("--no-bundle", action="store_true", help="Check the repository only, ignore any built bundle")
    rsub.add_parser("cards", help="Render every CARD.md from its card.yaml")
    r = rsub.add_parser("build", help="(Re)generate registry.yaml for a built bundle")
    r.add_argument("bundle_id", nargs="?", help="Bundle id (default: current)")
    rsub.add_parser("list", help="List capabilities (current bundle's registry, else the extraction plan)")
    r = rsub.add_parser("show", help="Show one capability's registry entry")
    r.add_argument("capability", help="Capability id, e.g. engineering/security")
    r.add_argument("--paths", action="store_true", help="List every source path instead of counts")
    p.set_defaults(func=_registry)

    p = sub.add_parser("route", help="Route a request to capabilities (deterministic; JSON output)")
    p.add_argument("request", nargs="+", help="The user request text")
    p.add_argument("--paths", nargs="*", help="Files the request touches (path rules, spec §15)")
    p.add_argument("--capability", action="append", help="Force-include a capability the user named explicitly")
    stage = p.add_mutually_exclusive_group()
    stage.add_argument("--new", action="store_true", help="Treat the project as new (requirements first)")
    stage.add_argument("--existing", action="store_true", help="Treat the project as existing (codebase first)")
    p.add_argument("--stack", nargs="*", help="Detected stack, e.g. python django (selects stack packs)")
    p.add_argument("--brief", action="store_true", help="One-line summary instead of JSON")
    p.add_argument("--project", help="Project directory (default: current directory)")
    p.set_defaults(func=_route)

    p = sub.add_parser("bootstrap", help="Print the Level-0 bootstrap context for this project and session")
    p.add_argument("--host", default="cli", help="Host name (claude-code, codex, cursor, antigravity, cli)")
    p.add_argument("--session", help="Session id (default: $AGYLITE_SESSION_ID, else a new id)")
    p.add_argument("--project", help="Project directory (default: current directory)")
    p.add_argument("--json", action="store_true", help="JSON output")
    p.set_defaults(func=_bootstrap)

    p = sub.add_parser("hook", help="Host hook entry points (Claude Code UserPromptSubmit: `hook prompt`, Stop: `hook stop`)")
    p.add_argument("hook_cmd", choices=("prompt", "stop"))
    p.add_argument("--host", default="claude-code")
    p.set_defaults(func=_hook)

    p = sub.add_parser("skill", help="Load one whole skill by id (Plan B): `agylite skill load <upstream>/<name>`")
    p.add_argument("skill_cmd", choices=("load", "list"))
    p.add_argument("skill_id", nargs="?", help="e.g. ponytail/ponytail-review, taste/design-taste-frontend")
    p.add_argument("--capability", help="With list: only this capability's skills")
    p.add_argument("--project", help="Project directory (default: current directory)")
    p.add_argument("--session", help="Session id (default: $AGYLITE_SESSION_ID)")
    p.add_argument("--no-cache", action="store_true")
    p.set_defaults(func=_skill)

    p = sub.add_parser("skills", help="List the installed skills by area, search every upstream's skills, fetch one at its pin, or approve this project's own")
    p.add_argument("skills_cmd", choices=("list", "search", "get", "approve"))
    p.add_argument("words", nargs="*", help="list: an area or capability (optional) · search: words · get: one skill id from search")
    p.add_argument("-n", type=int, default=5, help="search: results (default 5)")
    p.add_argument("--yes", action="store_true", help="approve: allow this project's own skills without the question")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=_skills)

    p = sub.add_parser("context", help="Load L1/L2 context for capabilities, or one L3 file (explicit)")
    p.add_argument("capability", nargs="*", help="Capability ids (from `agylite route`)")
    p.add_argument("--level", type=int, choices=(1, 2, 3), default=2,
                   help="1 = cards only; 2 = cards + capability files; 3 = one --file (explicit only)")
    p.add_argument("--route", metavar="REQUEST", help="Route REQUEST and load the selected capabilities")
    p.add_argument("--whole", type=int, choices=(1, 2), help="Whole primary skills to load (default: what the route says, else 1)")
    p.add_argument("--request", help="Request text used to rank files and sections")
    p.add_argument("--file", help="Level 3: one bundle file (path as listed by L2), explicit only")
    p.add_argument("--section", action="append", help="With --file: only these section ids")
    p.add_argument("--session", help="Session id (default: $AGYLITE_SESSION_ID); enables the session cache")
    p.add_argument("--project", help="Project directory (default: current directory)")
    p.add_argument("--no-cache", action="store_true", help="Resend content even if already loaded this session")
    p.add_argument("--json", action="store_true", help="JSON output with the load log")
    p.set_defaults(func=_context)

    def project_arg(parser):
        parser.add_argument("--project", help="Project directory (default: current directory)")
        parser.add_argument("--json", action="store_true", help="JSON output")

    p = sub.add_parser("project", help="Initialise and inspect this project's compact state")
    psub = p.add_subparsers(dest="project_cmd", required=True)
    q = psub.add_parser("init", help="Create .agylite/state.yaml (and docs/ templates with --docs)")
    stage = q.add_mutually_exclusive_group()
    stage.add_argument("--new", action="store_true", help="New project: requirements first")
    stage.add_argument("--existing", action="store_true", help="Existing project: codebase first")
    q.add_argument("--stack", nargs="*", help="Override the detected stack tags")
    q.add_argument("--docs", action="store_true", help="Add the spec §20 document templates under docs/ (never overwrites)")
    q.add_argument("--force", action="store_true", help="Reset existing state")
    project_arg(q)
    project_arg(psub.add_parser("status", help="Project identity and compact summary"))
    q = psub.add_parser("questions", help="Requirements questions worth asking now (spec §53)")
    q.add_argument("request", nargs="*", help="The request being planned")
    project_arg(q)
    q = psub.add_parser("answer", help="Record the answer to a requirements question")
    q.add_argument("question", help="Question id")
    q.add_argument("answer", nargs="+", help="Answer text")
    project_arg(q)
    q = psub.add_parser("relink", help="Move machine-local data after the project was moved or re-cloned")
    q.add_argument("--from", dest="old_id", required=True, help="Previous project id")
    project_arg(q)
    p.set_defaults(func=_guarded(_project_cmd))

    p = sub.add_parser("product", help="The product type, facets and markets that pick the production rules (PP2)")
    psub = p.add_subparsers(dest="product_cmd", required=True)
    q = psub.add_parser("detect", help="Detect the product from a request and the repository; stores it unless the user set it")
    q.add_argument("request", nargs="*", help="The product pitch or request")
    project_arg(q)
    q = psub.add_parser("set", help="Set the product yourself (omitted fields keep their stored value)")
    q.add_argument("--type", help="Base type, e.g. ecommerce, web-app, mobile-app")
    q.add_argument("--also", action="append", help="Another type it also is (repeat)")
    q.add_argument("--facet", action="append", help="A facet such as accounts, subscriptions, ai (repeat)")
    q.add_argument("--market", action="append", help="IN, EU, UK, US or global (repeat)")
    project_arg(q)
    project_arg(psub.add_parser("show", help="Print the stored product"))
    p.set_defaults(func=_guarded(_product_cmd))

    p = sub.add_parser("production", help="Production rules for the stored product: plan and documents (PP3), rule pages, launch gate (PP4)")
    psub = p.add_subparsers(dest="production_cmd", required=True)
    q = psub.add_parser("plan", help="Preview, or with --write add the rules to docs/ and the living plan")
    q.add_argument("--write", action="store_true", help="Write the documents and plan rows (inside markers only)")
    q.add_argument("--refresh", action="store_true", help="Same as --write: add new rules, keep every status and note")
    project_arg(q)
    q = psub.add_parser("rules", help="One module's rule page (--module SHOP), or the rules selected for the product")
    q.add_argument("--module", help="Module id, e.g. AUTH, SHOP, PRIV-IN")
    project_arg(q)
    project_arg(psub.add_parser("status", help="Open blocker rows per phase from the register; exit 1 while any is open"))
    p.set_defaults(func=_guarded(_production_cmd))

    p = sub.add_parser("state", help="Compact project state (cheap read)")
    project_arg(p)
    p.set_defaults(func=_guarded(_state_cmd))

    p = sub.add_parser("pipeline", help="Carry a product from one sentence to launch: stages, approvals, one task at a time")
    p.set_defaults(func=_guarded(_pipeline_cmd))
    ps = p.add_subparsers(dest="pipeline_cmd", required=True)
    host = dict(default=None, choices=("claude-code", "codex", "cursor", "antigravity"),
                help="Which host runs this (default: the last session's host)")
    x = ps.add_parser("start", help="Start with one sentence; prints the first questions for the owner")
    project_arg(x)
    x.add_argument("pitch", nargs="+")
    x.add_argument("--host", **host)
    x = ps.add_parser("status", help="Every stage, what is approved and what comes next")
    project_arg(x)
    x = ps.add_parser("approve", help="Record the owner's approval of the current stage")
    project_arg(x)
    x.add_argument("stage")
    x.add_argument("--by", required=True, help='Who approved and when: "Asha, 2027-01-04"')
    x.add_argument("--host", **host)
    x = ps.add_parser("task", help="The work order of one task (default: the next one)")
    project_arg(x)
    x.add_argument("task", nargs="?")
    x.add_argument("--host", **host)
    x = ps.add_parser("fix", help="Send a task back with what must be fixed; after two rounds it is BLOCKED")
    project_arg(x)
    x.add_argument("task")
    x.add_argument("what", nargs="+")
    x = ps.add_parser("auto", help="Work unattended up to the next approval, on a local branch (default: 5 tasks or 2 hours)")
    project_arg(x)
    x.add_argument("--tasks", type=int, default=None)
    x.add_argument("--hours", type=float, default=None)
    x.add_argument("--host", **host)
    x = ps.add_parser("stop", help="End the unattended run and write a handoff")
    project_arg(x)
    x.add_argument("--reason", default=None)

    p = sub.add_parser("next", help="The project's next step and why (blocking question, handoff, active or planned task)")
    project_arg(p)
    p.set_defaults(func=_guarded(_next_cmd))

    p = sub.add_parser("handoff", help="Pause and resume: write done / left / next for the next session, show or clear it")
    hsub = p.add_subparsers(dest="handoff_cmd", required=True)
    q = hsub.add_parser("write", help="Record where the work stops (shown at the next session start)")
    q.add_argument("--done", default="", help="What is finished and verified")
    q.add_argument("--left", default="", help="What is still open")
    q.add_argument("--next", required=True, help="The first thing the next session does")
    q.add_argument("--session", help="Session id (default: the host's current session)")
    project_arg(q)
    q = hsub.add_parser("show", help="Print the handoff, if there is one")
    project_arg(q)
    q = hsub.add_parser("clear", help="Remove the handoff once its next step is done")
    project_arg(q)
    p.set_defaults(func=_guarded(_handoff_cmd))

    p = sub.add_parser("pitfalls", help="Mistakes made in this project that later sessions must not repeat")
    fsub = p.add_subparsers(dest="pitfalls_cmd", required=True)
    q = fsub.add_parser("add", help="Record one: what goes wrong and what to do instead (shown at every session start)")
    q.add_argument("text", nargs="+")
    project_arg(q)
    q = fsub.add_parser("list", help="List them all")
    project_arg(q)
    q = fsub.add_parser("remove", help="Remove one that no longer applies")
    q.add_argument("id", help="Pitfall id, e.g. PF-001")
    project_arg(q)
    p.set_defaults(func=_guarded(_pitfalls_cmd))

    p = sub.add_parser("conventions", help="How this codebase is written, sent with the route of a code change")
    csub = p.add_subparsers(dest="conventions_cmd", required=True)
    q = csub.add_parser("learn", help="Measure the code and write .agylite/conventions.md (your own lines stay)")
    project_arg(q)
    q = csub.add_parser("show", help="Print the rules, yours first")
    project_arg(q)
    p.set_defaults(func=_guarded(_conventions_cmd))

    p = sub.add_parser("plan", help="Implementation plan index, sections, reconciliation and statuses")
    psub = p.add_subparsers(dest="plan_cmd", required=True)
    q = psub.add_parser("index", help="List phases from the compact index")
    q.add_argument("--rebuild", action="store_true", help="Re-read the plan even if unchanged")
    project_arg(q)
    q = psub.add_parser("show", help="Print one phase section of the plan")
    q.add_argument("phase", help="Phase id, e.g. P4")
    project_arg(q)
    q = psub.add_parser("locate", help="Which phase a request belongs to")
    q.add_argument("request", nargs="+")
    q.add_argument("--paths", nargs="*")
    project_arg(q)
    q = psub.add_parser("add-task", help="Add a PLANNED task to a phase")
    q.add_argument("phase")
    q.add_argument("title", nargs="+")
    q.add_argument("--capability", action="append")
    q.add_argument("--depends", action="append", help="A blocking task id (repeat for several)")
    q.add_argument("--acceptance")
    project_arg(q)
    q = psub.add_parser("set-status", help="Set a task (T-…) or phase (P…) status (spec §25 states)")
    q.add_argument("item")
    q.add_argument("status")
    q.add_argument("--evidence", help="Required for VERIFIED/COMPLETED")
    project_arg(q)
    q = psub.add_parser("reconcile", help="Route a change, locate its phase, add it to the plan (spec §56)")
    q.add_argument("request", nargs="+")
    q.add_argument("--paths", nargs="*")
    q.add_argument("--new-phase", help="Name of a new phase when no existing phase fits")
    project_arg(q)
    p.set_defaults(func=_guarded(_plan_cmd))

    p = sub.add_parser("decide", help="Structured decision memory (spec §50–52)")
    dsub = p.add_subparsers(dest="decide_cmd", required=True)
    q = dsub.add_parser("add", help="Record a decision")
    q.add_argument("--kind", required=True)
    q.add_argument("--topic", required=True)
    q.add_argument("--decision", required=True)
    q.add_argument("--reason", required=True)
    q.add_argument("--alternative", action="append")
    q.add_argument("--impact")
    q.add_argument("--supersedes")
    q.add_argument("--tag", action="append")
    project_arg(q)
    q = dsub.add_parser("list", help="List decisions (ACTIVE by default)")
    q.add_argument("--kind")
    q.add_argument("--topic")
    q.add_argument("--all", action="store_true")
    project_arg(q)
    q = dsub.add_parser("show", help="Show one decision")
    q.add_argument("id")
    project_arg(q)
    p.set_defaults(func=_guarded(_decide_cmd))

    p = sub.add_parser("used", help="What this session used: capabilities, upstream projects, engines, core steps")
    p.add_argument("--session", help="Session id (default: the host's current session, else the newest)")
    project_arg(p)
    p.set_defaults(func=_guarded(_used))
    p = sub.add_parser("diagnose", help="What went wrong in a session: failed checks, unfinished tasks, repeated prompts, blocked access")
    p.add_argument("--session", help="Session id (default: the newest session)")
    project_arg(p)
    p.set_defaults(func=_guarded(_diagnose))
    p = sub.add_parser("events", help="Project event log and risk detection (spec §30)")
    esub = p.add_subparsers(dest="events_cmd", required=True)
    q = esub.add_parser("list", help="Show recent events (redacted)")
    q.add_argument("--tail", type=int, default=50)
    q.add_argument("--type", help="Only this event type, e.g. CONTEXT_LOADED")
    q.add_argument("--session")
    project_arg(q)
    q = esub.add_parser("observe", help="Evaluate host tool events (Beacon shape, JSON on stdin) against the rules")
    q.add_argument("--session")
    project_arg(q)
    q = esub.add_parser("rules", help="List the bundled detection rules")
    q.add_argument("--test", action="store_true", help="Run every rule's embedded tests")
    project_arg(q)
    p.set_defaults(func=_events_cmd)

    p = sub.add_parser("runtime", help="Isolated upstream runtimes: status and explicit install (D-016)")
    rsub = p.add_subparsers(dest="runtime_cmd", required=True)
    q = rsub.add_parser("status", help="Health of each runtime (ready / not-installed / broken / no-bundle)")
    q.add_argument("--json", action="store_true", help="JSON output")
    q = rsub.add_parser("unlazy-hook", help="Register/remove Unlazy's Stop hook in ~/.claude/settings.json (never per project)")
    onoff = q.add_mutually_exclusive_group(required=True)
    onoff.add_argument("--enable", action="store_true")
    onoff.add_argument("--disable", action="store_true")
    q = rsub.add_parser("install", help="Install a runtime from the active bundle (network: pip dependencies)")
    q.add_argument("name", choices=("graphify", "seo", "brag", "designlang", "research", "browser", "gstack"))
    q.add_argument("--browser", action="store_true", help="seo: add the browser extra (Playwright + Chromium, large)")
    q.add_argument("--reports", action="store_true", help="seo: add the PDF reports extra")
    q.add_argument("--json", action="store_true", help="JSON output")
    p.set_defaults(func=_runtime_cmd)

    p = sub.add_parser("gates", help="Acceptance-gate ledgers (Unlazy): status, check, approve, reverify, lint")
    p.add_argument("mode", choices=("status", "check", "approve", "reverify", "lint"))
    p.add_argument("files", nargs="+", help="Ledger files, e.g. GATES.md")
    p.add_argument("--jobs", type=int, help="Parallel independent checks (1..64)")
    p.add_argument("--timeout", type=int, help="Per-check timeout in seconds")
    p.add_argument("--project", help="Project directory (default: current directory)")
    p.set_defaults(func=_gates_cmd)

    for name, helptext in (("verify", "Local test-first verification: impacted tests + static checks, with evidence"),
                           ("test", "Run only the impacted tests (same as verify --kind test)")):
        p = sub.add_parser(name, help=helptext)
        if name == "verify":
            p.add_argument("--browser", action="store_true", help="Also run the browser check (D-049; automatic for "
                                                                       "style/markup changes)")
            p.add_argument("--url", help="With --browser: the page to check (default: serve or start the project)")
            p.add_argument("--flows", help="With --browser: flows file (default .agylite/flows.yaml)")
            p.add_argument("--kind", action="append",
                           choices=("test", "security", "typecheck", "lint", "build", "e2e", "design", "diagram", "browser"))
            p.add_argument("--inspect", help="Design changes: the page Taste inspect opens (URL or file; default: "
                                             "the project's index.html or dist/index.html)")
            p.add_argument("--diagram", action="append", help="A delivered Archify page to check again (Archify check "
                                                              "+ Chrome browser-check; repeatable)")
        p.add_argument("--paths", nargs="*", help="Changed files (default: git working-tree changes)")
        p.add_argument("--plan", action="store_true", help="Show the selected checks without running them")
        p.add_argument("--all", action="store_true", help="Full suites instead of impacted tests")
        p.add_argument("--include-e2e", action="store_true", help="Also run the project's own headless E2E script")
        p.add_argument("--task", help="Plan task this verifies (recorded with the evidence)")
        p.add_argument("--timeout", type=int, default=900, help="Per-check timeout in seconds")
        p.add_argument("--session")
        project_arg(p)
        p.set_defaults(func=_verify_cmd)

    p = sub.add_parser("seo", help="BeyondSEO runtime: audits, research, evidence; live-site edits need authorization")
    ssub = p.add_subparsers(dest="seo_cmd", required=True)
    q = ssub.add_parser("run", help="Run a BeyondSEO command, e.g. `agylite seo run crawl https://example.com`")
    q.add_argument("--authorization", help="Authorization id for `edit apply|rollback` (live website writes)")
    project_arg(q)
    q.add_argument("args", nargs=argparse.REMAINDER, help="BeyondSEO command and its arguments")
    q = ssub.add_parser("evidence", help="Label what a crawl run can support: FACT/OBSERVATION/UNKNOWN per page")
    q.add_argument("run_dir")
    project_arg(q)
    q = ssub.add_parser("authorize", help="Authorize live-website edits for one task (expires)")
    q.add_argument("--site", required=True)
    q.add_argument("--task", required=True)
    q.add_argument("--reason", required=True)
    q.add_argument("--hours", type=int, default=2)
    project_arg(q)
    p.set_defaults(func=_seo_cmd)

    p = sub.add_parser("media", help="Launch videos (Brag): mode/tool plan, music-cue analysis")
    msub = p.add_subparsers(dest="media_cmd", required=True)
    q = msub.add_parser("plan", help="Which Brag workflow runs here (brag-slim default) and which tools are available")
    q.add_argument("--full", action="store_true", help="Ask for full /brag (only if Hyperframes is installed locally)")
    project_arg(q)
    q = msub.add_parser("music-cues", help="Beat/cue analysis of a soundtrack (needs `agylite runtime install brag`)")
    q.add_argument("audio")
    q.add_argument("--out", help="Output directory (default brag-output/audio in the project)")
    project_arg(q)
    p.set_defaults(func=_media_cmd)

    p = sub.add_parser("update", help="Pin one upstream to a new commit: build, check, switch only if everything passes")
    p.add_argument("repo", nargs="?", help="Upstream name, e.g. graphify")
    p.add_argument("sha", nargs="?", help="Full 40-character commit SHA")
    p.add_argument("--check", action="store_true", help="Show which upstreams have new commits (no download)")
    p.add_argument("--review", nargs="?", const=True, default=False, metavar="DIR",
                   help="Review new upstream commits: classify, diff, build + check a candidate, Tier 0, verdict, "
                        "report (never activates). With --approve: the review folder to approve from")
    p.add_argument("--repo", dest="repo_list", action="append", help="With --review: only this upstream (repeatable)")
    p.add_argument("--to", help="With --review --repo X: review up to this commit instead of the newest")
    p.add_argument("--out", help="With --review: report folder (default ~/.agylite/updates/review-<date>)")
    p.add_argument("--tier1-plan", action="store_true", help="With --review: print the Tier 1 plan with session counts")
    p.add_argument("--approve", metavar="REPO[@SHA]", help="Activate a reviewed candidate (refuses stale reviews)")
    p.add_argument("--reject", metavar="REPO@SHA", help="Remember a rejected update range (needs --reason)")
    p.add_argument("--reason", help="With --reject: why")
    p.add_argument("--pending", action="store_true", help="List reviewed candidates awaiting approval")
    p.add_argument("--latest", action="store_true", help="Alias of --review --due (updates never activate on their own)")
    p.add_argument("--due", action="store_true", help="With --review: only upstreams whose interval has passed")
    p.add_argument("--promote", action="store_true", help="Write the active bundle's pins into docs/audit/evidence (CI)")
    p.add_argument("--track", action="append", choices=("weekly", "monthly", "releases"),
                   help="With --latest: only upstreams with this policy (repeatable)")
    p.add_argument("--schedule", choices=("install", "remove"), help="Weekly job on this Mac (LaunchAgent)")
    p.add_argument("--source", help="Local tree of that commit (offline mirror); default: fetch it (network)")
    p.add_argument("--self-test", action="store_true", help="Also run the runtime self-tests before switching")
    p.add_argument("--json", action="store_true")
    p.add_argument("--project", help=argparse.SUPPRESS)
    p.set_defaults(func=_update_cmd)
    p = sub.add_parser("rollback", help="Switch back to the previous (or a named) known-good bundle")
    p.add_argument("--to", help="Bundle id (default: previous)")
    p.add_argument("--json", action="store_true")
    p.add_argument("--project", help=argparse.SUPPRESS)
    p.set_defaults(func=_update_cmd)
    p = sub.add_parser("gc", help="Remove old bundles and unused runtimes (keeps current, previous, 2 newest failed)")
    p.add_argument("--dry-run", action="store_true")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=_update_cmd)

    p = sub.add_parser("dashboard", help="Agent Office: live, read-only view of this project's agents (127.0.0.1)")
    p.add_argument("--port", type=int, default=0, help="Port (default: a free one)")
    p.add_argument("--demo", action="store_true", help="Replay sample events instead of the project's event log")
    p.add_argument("--open", action="store_true", help="Open the page in your default browser")
    p.add_argument("--idle-minutes", type=float, help="Stop after this many minutes without a page poll (default 10)")
    p.add_argument("--project", help="Project directory (default: current directory)")
    p.set_defaults(func=_dashboard_cmd)

    p = sub.add_parser("adapters", help="Host packaging and status: Claude Code, Codex, Cursor, Antigravity")
    asub = p.add_subparsers(dest="adapters_cmd", required=True)
    q = asub.add_parser("status", help="FILES_PRESENT / INSTALLED / RUNTIME_VERIFIED per host (spec §34)")
    q.add_argument("--host", choices=("claude-code", "codex", "cursor", "antigravity"))
    q.add_argument("--json", action="store_true")
    q = asub.add_parser("render", help="(Re)generate the host files in this repository from the entry skills")
    q.add_argument("--host", choices=("claude-code", "codex", "cursor", "antigravity"))
    q.add_argument("--check", action="store_true", help="Only report out-of-date files (CI/validate)")
    for name in ("install", "uninstall"):
        q = asub.add_parser(name, help=f"{name.capitalize()} user-level skills (cursor: ~/.cursor/skills, "
                                       "antigravity: ~/.gemini/config/skills)")
        q.add_argument("--host", required=True, choices=("cursor", "antigravity"))
    p.set_defaults(func=_adapters_cmd)

    p = sub.add_parser("design", help="Design engine (UI/UX Pro Max) search/system and local design-token checks")
    dsub2 = p.add_subparsers(dest="design_cmd", required=True)
    q = dsub2.add_parser("search", help="Search styles, colors, typography, UX rules, stack guidance")
    q.add_argument("query", nargs="+")
    q.add_argument("--domain", choices=("style", "color", "chart", "landing", "product", "ux", "typography", "icons",
                                        "gsap", "react", "web", "google-fonts"))
    q.add_argument("--stack")
    q.add_argument("-n", "--max-results", type=int, default=3)
    project_arg(q)
    q = dsub2.add_parser("system", help="Generate a design system; --persist writes design-system/ in this project only")
    q.add_argument("query", nargs="+")
    q.add_argument("--project-name")
    q.add_argument("--persist", action="store_true")
    q.add_argument("--page")
    q.add_argument("--force", action="store_true", help="Overwrite an existing MASTER.md")
    for dial in ("variance", "motion", "density"):
        q.add_argument(f"--{dial}", type=int, choices=range(1, 11), metavar="1-10")
    project_arg(q)
    q = dsub2.add_parser("check", help="Design-token checks: accents, greys, radii, fonts, the owner's UI rules "
                                           "(config/design.yaml)")
    project_arg(q)
    q = dsub2.add_parser("rules", help="The owner's UI rules, with the CSS for glass and ambient light")
    project_arg(q)
    q = dsub2.add_parser("extract", help="1-3 inspiration URLs → one DESIGN.md (designlang; MP4)")
    q.add_argument("urls", nargs="+")
    q.add_argument("--primary", help="With three URLs: the site paired with the second (default: the first)")
    q.add_argument("--dark", action="store_true", help="Also extract the dark theme")
    q.add_argument("--depth", type=int, help="Pages to follow per site")
    q.add_argument("--out", help="Output folder in the project (default .agylite/design/inspiration)")
    q.add_argument("--replace", action="store_true", help="Replace an existing DESIGN.md (ask the owner first)")
    q.add_argument("--allow-local", action="store_true", help="Allow localhost/private URLs (your own dev server)")
    for axis in ("colors", "typography", "spacing", "shape", "motion", "voice", "components"):
        q.add_argument(f"--{axis}-from", dest=f"{axis}_from", choices=("a", "b"), help="Two URLs: take this axis from a or b")
    project_arg(q)
    q = dsub2.add_parser("taste", help="Taste v2.1 scripts: draw | inspect | lint | scenes | assets | status (MP4)")
    project_arg(q)
    q.add_argument("script", choices=("draw", "inspect", "lint", "scenes", "assets", "status"))
    q.add_argument("args", nargs=argparse.REMAINDER, help="Passed to the script (e.g. --sector, --options 3)")
    p.set_defaults(func=_design_cmd)

    p = sub.add_parser("diagram", help="Archify diagrams: any archify command (finalize, validate, guide, check, "
                                       "browser-check …) run from the project root, plus `status` (MP5 §3)")
    p.add_argument("--project", help="Project directory (default: current directory)")
    p.add_argument("args", nargs=argparse.REMAINDER, help="Archify command and its arguments")
    p.set_defaults(func=_diagram_cmd)

    p = sub.add_parser("research", help="Read-only research: read | rss | video | video-search | channel | github | x | "
                                        "reddit | doctor | enable | disable (MP5 §1; discovery is the host's web search)")
    rsub2 = p.add_subparsers(dest="research_cmd", required=True)
    q = rsub2.add_parser("read", help="A page as text via r.jina.ai, or --direct on this machine")
    q.add_argument("url")
    q.add_argument("--direct", action="store_true", help="Plain HTTP GET + text extraction here (no third party)")
    q.add_argument("--max-chars", type=int, default=60000, help="Print at most this much (the full text is saved)")
    q.add_argument("--session")
    project_arg(q)
    q = rsub2.add_parser("rss", help="A feed's latest entries (feedparser)")
    q.add_argument("feed")
    q.add_argument("--limit", type=int, default=10)
    project_arg(q)
    q = rsub2.add_parser("video", help="YouTube metadata (default), --subs transcript, --comments N (yt-dlp, no download)")
    q.add_argument("url")
    q.add_argument("--subs", action="store_true")
    q.add_argument("--meta", action="store_true")
    q.add_argument("--comments", type=int, default=0)
    project_arg(q)
    q = rsub2.add_parser("video-search", help="Search YouTube (yt-dlp ytsearch)")
    q.add_argument("query")
    q.add_argument("--n", type=int, default=5)
    project_arg(q)
    q = rsub2.add_parser("channel", help="A channel's recent uploads; --swipe FILE appends yt-viral rows")
    q.add_argument("url")
    q.add_argument("--n", type=int, default=30)
    q.add_argument("--swipe", help="Append {channel,title,views,url,duration} rows to this JSON file")
    project_arg(q)
    q = rsub2.add_parser("github", help="gh search repos | code | issues")
    q.add_argument("query")
    q.add_argument("--type", default="repos", choices=("repos", "code", "issues"))
    q.add_argument("--n", type=int, default=10)
    project_arg(q)
    q = rsub2.add_parser("x", help="Search X (opt-in: `agylite research enable x`; ≤ 20 results)")
    q.add_argument("query")
    q.add_argument("--n", type=int, default=10)
    project_arg(q)
    q = rsub2.add_parser("reddit", help="Search Reddit or --read a post (opt-in: `agylite research enable reddit`; ≤ 25)")
    q.add_argument("query", nargs="?")
    q.add_argument("--sub", help="Only this subreddit")
    q.add_argument("--read", help="A post id: the post and its comments")
    q.add_argument("--n", type=int, default=10)
    project_arg(q)
    q = rsub2.add_parser("doctor", help="Allowed channels only: web, rss, video, github, x, reddit")
    project_arg(q)
    for name in ("enable", "disable"):
        q = rsub2.add_parser(name, help=f"{name.title()} X or Reddit (cookie values, hidden input; disable deletes them)")
        q.add_argument("channel", choices=("x", "reddit"))
    p.set_defaults(func=_research_cmd)

    p = sub.add_parser("browser-check", help="The browser check (D-049): screenshots 1440/768/390, console, network, "
                                             "overflow, alt text, flows; evidence in .agylite/evidence/browser/")
    p.add_argument("--project", help="Project directory (default: current directory)")
    p.add_argument("--url", help="Page to check (default: serve index.html or start the preview/dev/start script)")
    p.add_argument("--flows", help="Flows file (default .agylite/flows.yaml)")
    p.set_defaults(func=_browser_check_cmd)

    p = sub.add_parser("youtube", help="YouTube tools (youtube-agent-skill): hookscore | title | deadair | chapters | "
                                       "retention | swipe | voice init|status | status (MP5 §2; nothing renders or uploads)")
    p.add_argument("--project", help="Project directory (default: current directory)")
    p.add_argument("tool", choices=("hookscore", "title", "deadair", "chapters", "retention", "swipe", "voice", "status"))
    p.add_argument("args", nargs=argparse.REMAINDER, help="Passed to the tool (e.g. --hook \"…\", transcript.srt --json)")
    p.set_defaults(func=_youtube_cmd)

    p = sub.add_parser("codebase", help="Code graph (Graphify): affected files + related tests, scoped queries")
    csub = p.add_subparsers(dest="codebase_cmd", required=True)
    q = csub.add_parser("affected", help="Files and tests impacted by a change (default: git working-tree changes)")
    q.add_argument("--paths", nargs="*", help="Changed files or directories (default: `git status`)")
    q.add_argument("--depth", type=int, default=2, help="Reverse traversal depth (default 2)")
    q.add_argument("--structural", action="store_true", help="Skip the graph; limited structural analysis only")
    q.add_argument("--update", action="store_true", help="Force a graph rebuild first")
    project_arg(q)
    q = csub.add_parser("update", help="Build or refresh the project graph (only when code changed)")
    q.add_argument("--force", action="store_true", help="Rebuild even if unchanged")
    project_arg(q)
    for name, helptext in (("query", "Scoped subgraph for a question"), ("path", "Shortest path between two nodes"),
                           ("explain", "Explain one node and its neighbours")):
        q = csub.add_parser(name, help=helptext)
        q.add_argument("terms", nargs="+")
        q.add_argument("--budget", type=int, help="Token cap for the output (Graphify default 2000)")
        project_arg(q)
    p.set_defaults(func=_codebase_cmd)

    for name, phase in PLANNED.items():
        p = sub.add_parser(name, help=f"(available in {phase})")
        p.add_argument("args", nargs=argparse.REMAINDER, help=argparse.SUPPRESS)
        p.set_defaults(func=lambda args, n=name, ph=phase: _not_yet(n, ph))
    return parser


def _not_yet(name, phase):
    print(f"agylite {name}: not implemented yet (planned for {phase}).", file=sys.stderr)
    return 2


def _note_engine(args, code):
    """RUNTIME_USED for commands that run an upstream engine (`agylite used` reports them). Never raises."""
    from .events.used import ENGINES
    engine = ENGINES.get(getattr(args, "command", None))
    if not engine:
        return
    try:
        sub = next((getattr(args, a) for a in vars(args) if a.endswith("_cmd") and getattr(args, a)), None)
        details = {"engine": engine, "command": " ".join(x for x in (args.command, sub) if x), "exit_code": code}
        if engine == "graphify":
            from .paths import agylite_home, current_bundle
            from .runtimes import graphify
            ready = graphify.health(agylite_home(), current_bundle()).get("status") == "ready"
            if not ready:   # structural fallback: Graphify itself did not run
                return
        from .events import emit
        emit(_project_ref(args), "RUNTIME_USED", details=details)
    except Exception:   # noqa: BLE001 — reporting must never change a command's outcome
        pass


def _used(args):
    import json

    from .events.log import current_session, read
    from .events.used import render, session_events, summarize
    project = _project_ref(args)
    sid, events = session_events(read(project), args.session or current_session(project))
    summary = summarize(events)
    print(json.dumps({"session_id": sid, **summary}, indent=1) if args.json else render(summary, sid))
    return 0


def _diagnose(args):
    import json

    from .events.diagnose import diagnose, evidence_reader, render, window
    from .events.log import read
    project = _project_ref(args)
    sid, events, overlap = window(read(project), args.session)
    report = {"session_id": sid, "overlap": overlap, **diagnose(events, evidence_reader(project))}
    print(json.dumps(report, indent=1) if args.json else render(report))
    return 1 if args.session and not events else 0   # findings are the answer, not an error; an unknown id is one


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    from .events import install_hooks
    install_hooks()   # isolation violations → ISOLATION_VIOLATION_BLOCKED events
    if not getattr(args, "func", None):
        parser.print_help()
        return 0
    try:
        code = args.func(args)
        _note_engine(args, code)
        return code
    except KeyboardInterrupt:
        print(f"\nagylite {args.command}: stopped (Ctrl+C)", file=sys.stderr)
        return 130


if __name__ == "__main__":
    sys.exit(main())
