"""`agylite diagnose`: what went wrong in one session, read from the project's event log. Local and read-only.

One host session has several ids in the log: the prompt hook writes the host's own id, while every start, resume or
context reset gives commands a new `s-…` id. The parts are joined by time (`window`).
"""
import json
from datetime import datetime

STUCK = 3            # failures of one check in a row, with no passing run between them
REAL_PROMPT = 40     # characters; shorter prompts ("status?", "yes, do it") say nothing about routing
REPEAT_GAP_S = 5     # the same prompt within seconds is a hook that fired twice, not a person repeating it
NOT_CODE = ("PLAN_CHANGE", "DOCUMENTATION_CHANGE", "RESEARCH_CHANGE", "MEDIA_CHANGE", "YOUTUBE_CHANGE", "SEO_CHANGE")
LEVELS = ("problem", "warning", "note")
VERIFY = ("VERIFICATION_PASSED", "VERIFICATION_FAILED")
LIMITS = "The log holds what Agylite ran, not the conversation, the edits, or tests and commands run without it."


def _is_prompt(e):
    return bool(e.get("session_id")) and (e["event"] == "PROMPT_ROUTED"
                                          or (e["event"] == "ROUTE_UNMATCHED" and e.get("host") != "cli"))


def _start(events, sid):
    """Index where a prompting session begins: its host's last start before its first prompt, else that prompt."""
    first = next(i for i, e in enumerate(events) if _is_prompt(e) and e["session_id"] == sid)
    for i in range(first - 1, -1, -1):
        if _is_prompt(events[i]):
            break
        if events[i]["event"] == "SESSION_STARTED" and events[i].get("host") == events[first].get("host"):
            return i
    return first


def window(events, session_id=None):
    """(session id, its events, True when another session was prompting at the same time)."""
    prompts = [i for i, e in enumerate(events) if _is_prompt(e)]
    starts = [i for i, e in enumerate(events) if e["event"] == "SESSION_STARTED" and e.get("session_id")]
    if not session_id:
        if prompts and (not starts or starts[-1] < prompts[-1]
                        or events[starts[-1]].get("host") == events[prompts[-1]].get("host")):
            session_id = events[prompts[-1]]["session_id"]
        elif starts:
            session_id = events[starts[-1]]["session_id"]
        else:
            return None, events, False
    prompting = {events[i]["session_id"] for i in prompts}
    if session_id not in prompting:
        return session_id, [e for e in events if e.get("session_id") == session_id], False
    begin = _start(events, session_id)
    last = max(i for i in prompts if events[i]["session_id"] == session_id)
    host = events[last].get("host")
    later = [i for i in starts if i > last and events[i].get("host") != host]
    later += [_start(events, s) for s in prompting - {session_id}]
    end = min([i for i in later if i > last], default=len(events))
    part = events[begin:end]
    others = prompting - {session_id}
    mine = [e for e in part if e.get("session_id") and e["session_id"] not in others]
    return session_id, mine, any(_is_prompt(e) and e["session_id"] in others for e in part)


def evidence_reader(project):
    """rel path → {check name: first diagnosis line} for the checks that did not pass; {} when it cannot be read."""
    from ..isolation.guard import guard_for

    def causes(rel):
        try:
            record = json.loads(guard_for(project).check(project.root / rel).read_text(encoding="utf-8"))
            return {c["name"]: str((c.get("diagnosis") or [""])[0])[:200] for c in record["checks"]
                    if c["result"] != "PASSED"}
        except (OSError, ValueError, KeyError, TypeError, AttributeError, PermissionError):
            return {}
    return causes


def _seconds(a, b):
    return (datetime.fromisoformat(b["ts"]) - datetime.fromisoformat(a["ts"])).total_seconds()


def _verification(events, causes):
    out, streak, worst = [], {}, {}
    runs = [e for e in events if e["event"] in VERIFY]
    for e in runs:
        if e["event"] == "VERIFICATION_PASSED":
            streak = {}
            continue
        if e["details"].get("result", "FAILED") != "FAILED":   # BLOCKED or NOT_TESTED is not a failing check
            continue
        for name in e["details"].get("failed") or []:
            streak[name] = streak.get(name, 0) + 1
            if streak[name] >= max(STUCK, worst.get(name, (0,))[0]):
                worst[name] = (streak[name], e["ts"])
    for name, (n, ts) in worst.items():
        out.append(("warning", ts, f"The check `{name}` failed {n} times in a row.",
                    "Stop changing code and find the cause first: `agylite skill load pocock/diagnosing-bugs`."))
    if runs and runs[-1]["event"] == "VERIFICATION_FAILED":
        d = runs[-1]["details"]
        result, rel = d.get("result", "FAILED"), d.get("evidence")
        why = causes(rel) if rel else {}
        names = "; ".join(f"`{n}`" + (f": {why[n]}" if why.get(n) else "") for n in d.get("failed") or [])
        what, step = {
            "BLOCKED": ("The last verification could not run every check", "Install what is missing, then run"),
            "NOT_TESTED": ("The last verification found nothing to run", "Give the project a test command, then run"),
        }.get(result, ("The last verification failed", "Fix it, then run"))
        out.append(("problem" if result == "FAILED" else "warning", runs[-1]["ts"], f"{what}{': ' + names if names else ''}.",
                    f"{step} `agylite verify`." + (f" Evidence: {rel}" if rel else "")))
    started = [e for e in events if e["event"] == "VERIFICATION_STARTED"]
    if len(started) > len(runs):
        out.append(("warning", started[-1]["ts"], f"{len(started) - len(runs)} verification(s) started but never recorded a result.",
                    "It was stopped, it crashed, or it is still running. Run `agylite verify` again."))
    changes = [e for e in events if e["event"] == "PROMPT_ROUTED" and e["details"].get("change_type") not in NOT_CODE]
    if changes and not started and not runs:
        out.append(("note", changes[-1]["ts"], f"{len(changes)} prompt(s) routed as a change, but no `agylite verify` was recorded.",
                    "Run `agylite verify`, unless the work was tested another way."))
    return out


def _tasks(events):
    last = {}
    for e in events:
        d = e["details"]
        if str(d.get("item", "")).startswith("T-") and d.get("to"):
            last[d["item"]] = (d["to"], e["ts"])
    say = {"BLOCKED": ("warning", "was blocked when the session ended"), "IN_PROGRESS": ("warning", "was still in progress when the session ended"),
           "READY_FOR_VERIFICATION": ("warning", "was still unverified when the session ended")}
    return [(say[to][0], ts, f"Task {item} {say[to][1]}.", "See `agylite next`.")
            for item, (to, ts) in last.items() if to in say]


def _prompts(events):
    out, seen, repeats, unmatched = [], {}, {}, []
    for e in events:
        d = e["details"]
        sha = d.get("prompt_sha256")
        if not _is_prompt(e) or not sha or d.get("length", 0) < REAL_PROMPT:
            continue
        if sha in seen and _seconds(seen[sha], e) <= REPEAT_GAP_S:
            continue
        if sha in seen:
            repeats[sha] = (repeats.get(sha, (1,))[0] + 1, e["ts"])
        seen[sha] = e
        if e["event"] == "ROUTE_UNMATCHED":
            unmatched.append(e)
    for n, ts in repeats.values():
        out.append(("warning", ts, f"The same prompt was sent {n} times.",
                    "The first answer may have missed the point. Say what was wrong with it instead of repeating the prompt."))
    if unmatched:
        out.append(("note", unmatched[-1]["ts"], f"{len(unmatched)} longer prompt(s) matched no skill.",
                    "If one needed a skill, find it with `agylite skills search \"<words>\"`."))
    return out


def _tools(events):
    out, last = [], {}
    for e in events:
        d = e["details"]
        if e["event"] == "RUNTIME_USED" and d.get("command"):
            last[d["command"]] = e
        elif e["event"] == "ISOLATION_VIOLATION_BLOCKED":
            out.append(("problem", e["ts"], f"Agylite blocked access outside the project: {d.get('path')} ({d.get('reason')}).",
                        "Check why the work needed that path."))
        elif e["event"] == "RISK_DETECTED":
            out.append(("problem", e["ts"], f"Risky action: {d.get('title') or d.get('rule')} ({d.get('reason')}).",
                        "Check what ran before going on."))
    for command, e in last.items():
        code = e["details"].get("exit_code")
        if code not in (0, None):
            out.append(("warning", e["ts"], f"`agylite {command}` ended with exit code {code} the last time it ran.",
                        "Either it failed or it left findings open. Run it again and read its output."))
    return out


def diagnose(events, causes=lambda rel: {}) -> dict:
    found = _verification(events, causes) + _tasks(events) + _prompts(events) + _tools(events)
    found.sort(key=lambda f: (LEVELS.index(f[0]), f[1]))
    count = lambda *names: sum(e["event"] in names for e in events)
    return {"from": events[0]["ts"] if events else None, "to": events[-1]["ts"] if events else None,
            "prompts": sum(map(_is_prompt, events)), "verifications": count(*VERIFY),
            "verifications_passed": count("VERIFICATION_PASSED"),
            "findings": [dict(zip(("level", "at", "what", "next"), f)) for f in found], "limits": LIMITS}


def _local(ts, fmt="%Y-%m-%d %H:%M"):
    return datetime.fromisoformat(ts).astimezone().strftime(fmt)


def render(report) -> str:
    r = report
    if not r["from"]:
        return "Agylite diagnose: no events recorded" + (f" for session {r['session_id']}" if r.get("session_id") else "") + "."
    lines = [f"Agylite diagnose ({'session ' + r['session_id'] if r.get('session_id') else 'whole log, no session id'}): {_local(r['from'])} to {_local(r['to'])}, "
             f"{r['prompts']} prompt(s), {r['verifications']} verification(s), {r['verifications_passed']} passed"]
    if r.get("overlap"):
        lines.append("Another session ran in this project at the same time; its commands may be mixed in.")
    for f in r["findings"]:
        lines += [f"- {f['level'].upper()} {_local(f['at'])}: {f['what']}", f"  Next: {f['next']}"]
    if any(f["level"] != "note" for f in r["findings"]):
        lines.append("To warn later sessions about one of these: `agylite pitfalls add \"<what goes wrong; what to do instead>\"`.")
    if not r["findings"]:
        lines.append("Nothing in the log points to a problem.")
    return "\n".join(lines + [r["limits"]])
