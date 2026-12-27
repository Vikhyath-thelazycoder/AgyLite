"""What the hooks send in a project with a product pipeline (Step 7, D-066): the next task and its skill on
"continue", the stage while the scope and the plan are being settled, and the next task again after each turn of an
unattended run. A project without a pipeline gets nothing from here.
"""
import json
import re

from ..project import pipeline, plan_index, state as pstate
from ..routing.classify import normalize
from . import prompt_hook

STOP_RULES = ("Stop with `agylite pipeline stop --reason \"<why>\"` when a password, key, account or payment is needed, or "
              "when the next step would leave this computer: push, deploy, publish, send, buy, or delete data.")


def work_order(project, state, index, task, host=None) -> list:
    """`agylite pipeline task <T>`: everything one session or subagent needs to do this one task."""
    from .loader import ContextLoader
    from ..paths import current_bundle
    lines = pipeline.order_lines(project, state, index, task)
    lead, security = pipeline.capabilities_for(project, state, index, task)
    try:
        loader = ContextLoader(project, None, current_bundle())
        sid = (prompt_hook.primary_skill_ids(loader, [lead], task["title"]) or [None])[0]
        path = prompt_hook._inline_skill(loader, sid)["path"] if sid else None
    except Exception:   # no bundle: name the command instead
        path = None
    lines.append(f"Skill: read {path} and follow it" if path else f"Skill: agylite context {lead} --request \"{task['id']}\"")
    lines.append("Scope: this task only. No push, deploy, publish or approval.")
    lines.append(f"Check: agylite verify --task {task['id']} (add --browser when a screen changed)")
    return lines + (["Review: security (sign-in, payment, permission or personal data)"] if security else [])


def _how(project, state, index, task, host) -> tuple[list, str | None]:
    """(how the main session does this task, the skill id to send with it or None when a subagent does the work)."""
    from ..adapters.hosts import subagent_tool
    tid, tool = task["id"], subagent_tool(host)
    stage = pipeline.task_stage(project, state, index, task)
    lead, security = pipeline.capabilities_for(project, state, index, task)
    out = [] if task["status"] in pipeline.STARTED else [f"1. agylite plan set-status {tid} IN_PROGRESS"]
    delegated = bool(stage.get("implementer") and tool)
    n = len(out) + 1
    if delegated:
        name = "agylite:implementer" if host == "claude-code" else "implementer (agents/implementer.md)"
        out.append(f"{n}. Give it to one fresh {name} subagent (`{tool}`), in the foreground, never two at a time. Its "
                   f"prompt: \"Do the work order printed by `agylite pipeline task {tid}`.\" plus what you know that it needs.")
        out.append(OWNER_SAID)
    else:
        out.append(f"{n}. Do the task here, in this session: this task only. Code for a later task waits until that task "
                   "is handed to you, also when the owner told you to work on your own.")
    reviewer = "the agylite:security-reviewer subagent" if security and tool else \
        "you, as a security review (agylite-security)" if security else "you"
    what = "all of the product's code, not only this diff," if stage.get("security_review") == "product" else "the diff"
    out.append(f"{n + 1}. Run `agylite verify --task {tid}` yourself (add --browser when a screen changed), then have {what} "
               f"reviewed once against the acceptance by {reviewer}.")
    out.append(f"{n + 2}. Not good: `agylite pipeline fix {tid} \"<what>\"` and send it back; after two rounds the command "
               "marks it BLOCKED, and you stop and tell the owner.")
    out.append(f"{n + 3}. Good: `agylite plan set-status {tid} READY_FOR_VERIFICATION`, then `agylite plan set-status {tid} "
               "VERIFIED --evidence <evidence file>`; it prints the next task.")
    return out, None if delegated else lead


def _run_lines(run) -> list:
    if not run:
        return []
    commit = (f"Commit each finished task on the branch {run['branch']} (`git add <its files>`, `git commit`); never push."
              if run.get("branch") else "This folder has no git repository, so nothing is committed.")
    return [pipeline.run_line(run), commit, STOP_RULES]


def step_text(project, state, index, host, *, session_id=None, max_chars=9600, with_skill=True) -> tuple[str, list]:
    """(the next step as text, the skill ids in it): the task, its acceptance and how to do it, within `max_chars`."""
    step = pipeline.next_step(project, state, index)
    lines = [f"Agylite pipeline: {step['why']}", f"Next: {step['step']}"]
    task = step["task"]
    if not task or task["status"] == "BLOCKED":
        if step["waiting"] == "approval":
            lines.append(f"Only the owner approves. When their message does, run `{step['command']}`; it prints what comes "
                         "next. Otherwise do what is missing, show the result, ask, and stop.")
        elif step["waiting"] == "questions":
            lines.append("Record what the owner's message answers; ask only for what is still open: "
                         f"`agylite project questions \"{prompt_hook._quote(state['pipeline']['pitch'])}\"` prints the questions.")
        else:
            lines.append(f"Command: {step['command']}")
        return "\n".join(lines) + "\n", []
    lines += pipeline.order_lines(project, state, index, task)[1:]
    how, lead = _how(project, state, index, task, host)
    lines += how + _run_lines(state["pipeline"].get("run"))
    skills = []
    if lead and with_skill:
        from .loader import ContextLoader
        from ..paths import current_bundle
        loader = ContextLoader(project, session_id, current_bundle())
        skills = prompt_hook.primary_skill_ids(loader, [lead], task["title"])[:1]
        text = prompt_hook._inline_skill(loader, skills[0]) if skills else None
        if text:
            whole = "\n".join([*lines, f"The skill {skills[0]} follows; follow it for this task.", text["text"].rstrip()]) + "\n"
            if len(whole) <= max_chars:
                if loader.cache:
                    loader.cache.save()
                return whole, skills
            lines.append(f"Before the first edit, read the whole skill {skills[0]} and follow it: {text['path']}")
        elif lead:
            lines.append(f"Before the first edit: agylite context {lead} --request \"{task['id']}\"")
    return "\n".join(lines)[:max_chars - 1] + "\n", skills


def _says(prompt, patterns) -> bool:
    text = " ".join(normalize(prompt).split()).strip(" .!?")
    return any(re.search(rx, text) for rx in patterns or [])


def prompt_text(prompt, own, project, cfg, *, session_id, host, budgets, transcript=None):
    """(text, skills, handled): what this prompt gets in a project with a pipeline. `handled` False means the prompt is
    routed as usual; its text (a run that ended because the owner wrote) then comes before the route."""
    state = pipeline.active_state(project)
    if state is None:
        return "", [], False
    index = plan_index.load_index(project, state)
    before = ""
    run = state["pipeline"].get("run")
    if run and pipeline.owns(run, {"session_id": session_id, "transcript_path": transcript}):
        pipeline.end_run(project, state, index, "the owner wrote a message")
        state = pstate.load_state(project)
        before = "The unattended run ended because the owner wrote; `agylite pipeline auto` starts a new one if they ask.\n"
    words = cfg.get("prompt_hook_pipeline") or {}
    step = pipeline.next_step(project, state, index)
    go_on = not own and _says(prompt, words.get("continue"))
    settling = step["stage"] in pipeline.REVIEWED_FIRST     # nothing is built yet: every message is about the scope or plan
    reply = step["waiting"] == "approval" and (_says(own or prompt, words.get("reply")))
    alone = _says(own or prompt, words.get("alone"))    # S7-6: told to work on its own, a session built the whole app at once
    if not (go_on or settling or reply or alone):
        return before, [], False
    if alone:
        before += ALONE
    text, skills = step_text(project, state, index, host, session_id=session_id,
                             max_chars=budgets["prompt_hook"]["max_chars"] - len(before))
    return before + text, skills, True


OWNER_SAID = ("   The owner asked for these subagents when they approved the plan. Do not do the work or the security review "
              "yourself instead, also not to save cost.")
ALONE = ("The owner wants you to work on without them: "
         "once what they approved is recorded, run `agylite pipeline auto` and follow it, one task at a time. It says where to stop.\n")
NEW_PRODUCT = ("New product: before any code, run `agylite pipeline start \"{pitch}\"` and do what it prints. It asks what has to "
               "be asked, writes the documents and the plan with the owner's approval, and then gives one task at a time. A "
               "small product goes through it too, with fewer stages. Skip it, and say so, only when the owner's own words "
               "ask for a quick prototype, a one-off script or no questions.")


def new_product_line(prompt, route, project) -> str:
    """For a whole new product in an empty project (S7-0: agents started coding at once, with no question and no plan);
    "" for everything else: a single request, a page or static site (one job for the design skill), a script, a project
    that already has a state or code."""
    from ..production import detect
    if "new-product" not in route.get("rules", []) or detect.classify(prompt)["type"] in (None, "static-site"):
        return ""
    from ..project.lifecycle import detect_stage
    if pstate.load_state(project) or detect_stage(project.root) != "new":
        return ""
    return NEW_PRODUCT.format(pitch=prompt_hook._quote(prompt))


def stop(stdin_text: str, host: str) -> str:
    """Stop hook: during an unattended run, hand the session its next task; in every other case print nothing."""
    from pathlib import Path

    from ..project.identity import detect
    data = json.loads(stdin_text or "")
    project = detect(Path(data["cwd"]) if data.get("cwd") else None)
    state = pipeline.active_state(project)
    if not state or not state["pipeline"].get("run"):
        return ""
    index = plan_index.load_index(project, state)
    result = pipeline.on_stop(project, state, index, data)
    if result is None:
        return ""
    kind, last = result
    if kind == "end":
        return json.dumps({"systemMessage": f"Agylite: the unattended run ended because {last['reason']}. Tasks finished: "
                                            f"{last['tasks']}. `agylite next` shows what comes next."})
    text, _ = step_text(project, pstate.load_state(project), index, host, session_id=data.get("session_id"), with_skill=True)
    return json.dumps({"decision": "block", "reason": text})
