"""UserPromptSubmit hook (MP1 F15, D-048): route every prompt and hand the agent its route with the prompt.

The pilot (AUDIT_REPORT §9) showed the agent often never called Agylite on small, clear tasks (0 calls in the TDD
case), so the SessionStart suggestion alone left it equal to no skill. The hook routes deterministically (no model
call, no network) and prints the route, the load command and the routed L1 cards within `prompt_hook.max_tokens`.
It never blocks a prompt: any error prints nothing.
"""
import fnmatch
import hashlib
import json
import os
import re
from pathlib import Path

from ..paths import agylite_home, current_bundle, repo_root
from ..routing.classify import normalize
from ..yamlcache import safe_load
from .sections import est_tokens, nbytes

LOAD_REQUEST_CHARS = 200
PONYTAIL_OFF = ("Ponytail lite is off for this task (creative work): its least-code rules and closing lines do not "
                "apply; do every iteration and quality step the skill asks for, and keep refining until it says stop.")


def load_discipline(root: Path | None = None) -> dict:
    path = (root or repo_root()) / "config" / "discipline.yaml"
    return safe_load(path.read_text(encoding="utf-8")) if path.is_file() else {}


# O56-1: what the host adds around the user's words (seen in real hook input, 2026-12-22); never the request.
# The closing tag may repeat the opening tag's id; a background task's notice may start with a heading.
_HOST_TEXT = re.compile(r"<(browser_instruction|system-reminder|ide_selection|ide_opened_file)\b([^>]*)>.*?</\1(?:\2)?>"
                        r"|(?:\[SYSTEM NOTIFICATION\b[^<]*)?<task-notification>.*?</task-notification>", re.S)
_PASTE = re.compile(r"<pasted_content(?P<id>[^>]*)>.*?</pasted_content(?P=id)>", re.S)


def split_prompt(prompt: str) -> tuple[str, str]:
    """(the request without host text, the user's own words outside pasted blocks; "" when nothing was pasted)."""
    text = _HOST_TEXT.sub(" ", prompt).strip()
    own = _PASTE.sub(" ", text).strip()
    return text, "" if own == text else own


def is_followup(prompt: str, cfg: dict) -> bool:
    """A short follow-up (`yes`, `go on`, ≤ N words) carries no new task; the earlier route still applies."""
    words = prompt.split()
    hook = cfg.get("prompt_hook_followups") or {}
    if len(words) <= int(hook.get("max_words", 3)):
        return True
    return prompt.strip().lower().strip(".!? ") in {w.lower() for w in hook.get("phrases") or []}


def is_conversation(prompt: str, cfg: dict, strong) -> bool:
    """Step 5c: a question about the plan, or a question or acknowledgement no routing rule matches, is not a new
    task, so nothing is injected. `strong()` gives the domains routing rules matched (called only when needed).
    O56-1: "do not do anything" is never a task; "can you tell me …" and "explain …" are questions."""
    conv = cfg.get("prompt_hook_conversation") or {}
    text = normalize(prompt)

    def has(key):
        return any(re.search(rx, text) for rx in conv.get(key) or [])
    if not conv:
        return False
    if has("answer_only"):
        return True
    explain = has("explain_patterns") and not has("explain_and_do")
    if not explain and has("task_patterns"):
        return False
    first = text.split(" ", 1)[0].strip(",.!:;")
    question = explain or text.endswith("?") or first in (conv.get("question_words") or [])
    if question and any(re.search(rx, text) for rx in conv.get("about_the_plan") or []):
        return True
    if explain:   # explaining code changes nothing; research, a video, a diagram or a codebase tour is still a job
        return not set(strong()) & set(conv.get("explain_routes") or [])
    return (question or first in (conv.get("acknowledgements") or [])) and not strong()


ANNOUNCE = "Say which skill you are using, and make a todo per step."   # G1 D (Superpowers: announce, a todo per item)
SMALL = ("Small change ({what}): read what it touches, make the edit, run `agylite verify`. No plan task, no new test "
         "and no skill to load. If it touches more than one file or changes behaviour, stop and say so.")


# O56-3: the author of a page or a text is a poor judge of it; two rounds is the cap, so the review cannot loop.
FRESH = ("People will see this: before you call it done, one fresh subagent{via} critiques the result against the request; "
         "fix what holds up, two rounds at most.")
VAGUE = "The request names no change: first list the 3 to 5 changes you will make, then make only those."


def _quote(text: str) -> str:
    return text[:LOAD_REQUEST_CHARS].replace("\\", "\\\\").replace('"', '\\"').replace("\n", " ")


def build(prompt: str, session_id: str | None, cwd: str | None, host: str, *, budgets: dict, root=None,
          transcript=None) -> str:
    """The text to inject for one prompt ("" when nothing should be injected)."""
    from ..events import emit
    from ..project.identity import detect

    cfg = load_discipline(root)
    if str(cfg.get("prompt_hook", "on")).lower() in ("off", "false") or not prompt.strip():
        return ""
    # S5-5: a background task's completion arrives as a <task-notification> prompt; it is not the user's work
    prompt, own = split_prompt(prompt)
    if not prompt or prompt.startswith(("/", "<task-notification>")):
        return ""
    project = detect(Path(cwd) if cwd else None)
    from .pipeline_hook import prompt_text   # Step 7: in a project with a pipeline "continue" means its next task
    before, skills, handled = prompt_text(prompt, own, project, cfg, session_id=session_id, host=host, budgets=budgets,
                                          transcript=transcript)
    if handled:
        emit(project, "PROMPT_ROUTED", session_id=session_id, host=host, est_tokens=est_tokens(nbytes(before)),
             details={"length": len(prompt), "change_type": "PIPELINE", "skills": skills})
        _mark_fired(host)
        return before
    return before + _routed(prompt, own, project, cfg, session_id, host, budgets, root)


def _routed(prompt, own, project, cfg, session_id, host, budgets, root) -> str:
    """The route of a prompt that is not about the pipeline."""
    from ..events import emit
    if not own and is_followup(prompt, cfg):
        return ""

    def strong(text=None):
        """What the routing rules (not stray tags) matched: domains and capability ids; empty when none did."""
        from ..cli import _facts
        from ..routing import Router
        route = Router(root).route(text or own or prompt, project=_facts(project))
        if not route["method"].startswith("rules"):
            return []
        return route["domains"] + [c["id"] for c in route["capabilities"]]
    if is_conversation(own or prompt, cfg, strong):
        return ""
    if own and strong(own):   # the user's words say what the job is; the paste is material for it
        prompt = own
    meta = {"prompt_sha256": hashlib.sha256(prompt.encode()).hexdigest()[:16], "length": len(prompt)}
    hook = compose(prompt, project, budgets, root=root, session_id=session_id, host=host)
    if hook is None:
        emit(project, "ROUTE_UNMATCHED", session_id=session_id, host=host, details=meta)
        return ""
    emit(project, "PROMPT_ROUTED", session_id=session_id, host=host, capabilities=hook["ids"],
         est_tokens=est_tokens(nbytes(hook["text"])),
         details={**meta, "change_type": hook["change_type"], "cards": hook["cards"], "cached_cards": hook["cached"],
                  "skills": hook["skills"], **({"choice": hook["choice"]} if hook.get("choice") else {})})
    _mark_fired(host)
    return hook["text"]


def review_lines(route, host=None) -> list:
    """Step 4b (plan 4b.2 B, C, F, cost rule): the merged-review, spec-review and suggestion lines for a route."""
    from ..adapters.hosts import subagent_tool
    tool = subagent_tool(host) if host else None
    known = host is not None
    out = []
    merge = route.get("review_merge")
    if merge:
        if tool or not known:
            via = f" (`{tool}`)" if tool else ""
            out.append(f"Reviewers: {', '.join(merge['reviewers'])} (the first leads). Run them in parallel as fresh "
                       f"subagents{via}, merge their reports with {merge['merge']} into one ranked list, then resolve "
                       f"every finding with `agylite skill load {merge['resolve']}`: kept (with the reason), fixed, or "
                       "asked. A host without a subagent tool runs the lead review only and says so.")
        else:
            out.append(f"This host has no subagent tool: do the {merge['reviewers'][0]} review only and tell the user "
                       "the other reviewers need a fresh context (a review in the same context is not independent).")
    if route.get("vague"):
        out.append(VAGUE)
    if route.get("fresh_review") and (tool or not known):
        out.append(FRESH.format(via=f" (`{tool}`)" if tool else ""))
    out += [s["note"] for s in route.get("suggest") or []]
    return out


def compose(prompt: str, project, budgets: dict, *, root=None, session_id=None, host=None):
    """The hook's text for one routed prompt, with no events and no fired marker (the token report measures it);
    None when the route is unmatched. With a session, the cards sent are recorded in its context cache."""
    from ..routing import Router
    from .loader import ContextLoader
    from ..project import conventions, local_skills
    from ..cli import _facts   # the same project facts `agylite route` uses
    from ..design.tokens import ui_rules
    router = Router(root)
    route = router.route(prompt, project=_facts(project))
    unsure = route.get("unsure")
    loader = ContextLoader(project, session_id, current_bundle())
    own = local_skills.hook_lines(project, prompt, loader)   # Step 6 G: the project's own routes come on top

    def own_only():
        return own and {"text": "\n".join(["Agylite route: this project's own rules", *own]) + "\n", "ids": [], "cards": [],
                        "change_type": route["change_type"], "cached": [], "skills": [], "reads": []} or None
    if route["unmatched"] and not route.get("small_change") and not (unsure and unsure["work"]):
        return own_only()
    ids = [c["id"] for c in route["capabilities"]]
    deps = [d["id"] for d in route["dependencies"]]
    from .pipeline_hook import new_product_line
    start = new_product_line(prompt, route, project)
    if start:   # Step 7: the skill would start the coding; the pipeline sends it with the first task
        return {"text": "\n".join([f"Agylite route: {route['change_type']} · {', '.join(ids)}", start, *own]) + "\n", "ids": ids,
                "change_type": route["change_type"], "cards": [], "cached": [], "skills": [], "reads": []}
    if route.get("small_change"):   # G1 B: three lines, no skill and no cards
        text = "\n".join([f"Agylite route: {' · '.join(filter(None, [route['change_type'], ', '.join(ids)]))} (small change)",
                          SMALL.format(what=route["small_change"]), *own,
                          "Done means: agylite verify passes (tests, types, lint, build)."]) + "\n"
        return {"text": text, "ids": ids, "change_type": route["change_type"], "cards": [], "cached": [], "skills": [],
                "reads": []}
    if unsure:
        if own:   # the project already named the skill, so there is nothing to choose
            return own_only()
        menu = _skill_menu(loader, router, unsure, prompt)
        if menu or not unsure["work"]:
            more = "".join(line + "\n" for line in review_lines(route, host))
            return menu and {"text": menu[0] + more, "ids": [], "change_type": route["change_type"], "cards": [], "cached": [],
                             "skills": [], "choice": menu[1], "reads": [], "one_of": menu[2]}
        if route["unmatched"]:   # no bundle, so nothing to choose from
            return None
    limit = budgets["prompt_hook"]["max_tokens"]
    # C1-2 (Step 3 part 2): Claude Code saves hook output over ≈ 10,000 chars to a file the agent may never open, so
    # the whole hook stays within `prompt_hook.max_chars`: lead skill first, its partner if it still fits, cards last.
    cap = budgets["prompt_hook"]["max_chars"]
    code_change = route["change_type"] in ((router.cfg.get("change_type_adds") or {}).get("types") or [])
    lead_cid = ((route.get("whole_skills") or ids)[:1] or [None])[0]
    exempt = lead_cid and any(fnmatch.fnmatchcase(lead_cid, g)
                              for g in load_discipline(root).get("ponytail_exempt") or [])
    if code_change:   # Step 6 H
        own += conventions.hook_lines(project, loader)
    # C1-5 / C1-11: one skill leads; only its overlap partner joins it (a 3rd skill made the largest payloads).
    skills = primary_skill_ids(loader, (route.get("whole_skills") or ids)[:1], prompt, route.get("skill_hints"))
    # MP3/MP4 Tier 1: agents rarely ran the load command (0 of 37 sessions, then 2 of 3), so the first skill's text
    # arrives with the prompt, whole; the session cache turns it into a one-line marker on later prompts.
    lead = _inline_skill(loader, skills[0]) if skills else None
    # Option 2 (D-050): when another upstream has a skill for the same job, it rides along whole and one side leads.
    pair = _overlap_partner(loader, skills[0], root, route.get("rules")) if lead else None

    finish = list((router.cards.get(lead_cid) or {}).get("verification_requirements") or []) if lead else []
    # What the matched rule's own skill must show in the answer. Its own line: inside "Done means" agents skipped it.
    show = [f"Your final answer must contain {r['finish']}." for r in router.cfg.get("rules") or []
            if lead and r.get("finish") and r["id"] in (route.get("rules") or []) and r["skill"] == lead["key"]]
    partner_finish = _scoped_finish(router, _scoped_pair(pair, root), ids, lead_cid, root)

    def head(inline, pair, both=None):
        out = [f"Agylite route: {route['change_type']} · {', '.join(ids)}" + (" (+deps)" if deps else "")]
        if exempt:
            out.append(PONYTAIL_OFF)
        if pair:
            out.append(f"The whole skills {pair['lead']} and {pair['other']} follow (one job, two upstreams); follow "
                       f"both before the first edit, and where they disagree follow {pair['lead']}.")
        elif inline:
            out.append(f"The core of the skill {skills[0]} follows; follow it before the first edit, and open the section "
                       "files it names when you reach them (not its SKILL.md: that is the text below)." if inline["core"] else
                       f"The whole skill {skills[0]} follows; follow it before the first edit.")
            if both:   # Step 4: the lead's partner (another job) does not fit, so it is one Read
                out.append(f"Also read the whole skill {both['partner']} before the first edit and follow both; where they "
                           f"disagree follow {both['lead']}: {both['source']}")
        elif lead and both:   # Step 4: the lead is too big to ride along; its partner is named next to it
            first, second = (lead["path"], both["source"]) if both["lead"] == skills[0] else (both["source"], lead["path"])
            out.append(f"Before the first edit, read the whole skills {both['lead']} and {both['other']} (one task, two "
                       f"jobs) and follow both; where they disagree follow {both['lead']}: {first} and {second}")
        elif lead:   # too big to ride along: one Read of the file, not a CLI call agents skip
            out.append(f"Before the first edit, read the whole skill {skills[0]} and follow it: {lead['path']}")
        elif skills:
            out.append(f"Before the first edit, load the whole skill and follow it: agylite skill load {skills[0]}")
        else:
            out.append("Before the first edit, load the whole skill and follow it: "
                       f'agylite context --request "{_quote(prompt)}" ' + " ".join(ids))
        if skills:
            out.append(ANNOUNCE)
        if "engineering/production-readiness" in ids:   # PP4: one product line and the command, never the catalogue
            out.append(production_line(project))
        sent = skills[:1] + [p["partner"] for p in (pair, both) if p]
        if any(c.startswith("design/") for c in ids) and not any(s.startswith("taste/") for s in sent):
            out.append(ui_rules(root))   # D-067: Taste's core carries them itself
        out += review_lines(route, host) + own
        # D-053 (owner 2026-11-14): with a skill in hand the cards are not sent (C1-3), so the lead capability's
        # finish line rides here; without a skill the cards below carry their own.
        done = ((["agylite verify passes (tests, types, lint, build)"] if code_change else []) + finish
                + (partner_finish if pair or both else []))
        if done:   # C1-4: a diagram, script or static page has no tests, types or build to verify
            out.append("Done means: " + " · ".join(done) + ".")
        return out + show

    def size(lines, texts=()):
        return len("\n".join(list(lines) + [t.rstrip() for t in texts]) + "\n")

    lead_pair = pair
    if pair and size(head(lead, pair), [lead["text"], pair["text"]]) > cap:
        loader.forget(pair["path"])
        pair = None
    both = None if pair else _scoped_pair(lead_pair, root)
    inline = lead if lead and size(head(lead, None, both), [lead["text"]]) <= cap else None
    if lead and not inline:
        loader.forget(lead["key"])
    lines = head(inline, pair, both)
    texts = ([] if not inline else [inline["text"], pair["text"]] if pair else [inline["text"]])
    if pair and pair["lead"] != skills[0]:
        texts.reverse()   # the leading skill comes first
    used = est_tokens(nbytes("\n".join(lines)))
    left = cap - size(lines, texts)   # cards fit both their token budget and what the skills leave of the cap
    cards, cached = [], []
    caps_dir = (root or repo_root()) / "capabilities"
    # C1-3: cards describe capabilities (use when, loads, related); with the skill itself in hand they are overhead.
    for cid in ([] if lead else ids):
        path = caps_dir / cid / "CARD.md"
        display = f"capabilities/{cid}/CARD.md"
        if not path.is_file():
            continue
        stat = path.stat()
        if loader.cached(display, stat=stat, sections=["all"]):
            text = f"(card {cid} already in context)"
            if used + est_tokens(nbytes(text)) > limit or len(text) + 1 > left:
                break
            cached.append(cid)
        else:
            text = path.read_text(encoding="utf-8").rstrip()
            if used + est_tokens(nbytes(text)) > limit or len(text) + 1 > left:
                break
            loader.record(display, level="L1", stat=stat, sections=["all"], sent_bytes=nbytes(text))
            cards.append(cid)
        lines.append(text)
        used += est_tokens(nbytes(text))
        left -= len(text) + 1
    lines += [t.rstrip() for t in texts]
    if loader.cache:
        loader.cache.save()
    return {"text": "\n".join(lines) + "\n", "ids": ids, "change_type": route["change_type"], "cards": cards,
            "cached": cached, "skills": skills + ([pair["partner"]] if pair else [both["partner"]] if both else []),
            "reads": ([lead["path"]] if lead and not inline else []) + ([both["source"]] if both else [])}


def skill_text_bytes(out) -> int:
    """O57-6: what one prompt costs in skill text: the hook, the files it tells the agent to read (`reads`), and for a
    menu the largest skill offered (the agent reads one or none). Files a skill names itself are read on demand: not
    counted."""
    if out is None:
        return 0
    return nbytes(out["text"]) + sum(map(os.path.getsize, out["reads"])) + max(
        map(os.path.getsize, out.get("one_of") or []), default=0)


def skill_text_ceiling(out, budgets) -> int:
    """The most tokens of skill text this prompt may cost (`skill_text` in config/budgets.yaml)."""
    cfg = budgets["skill_text"]
    keys = ["menu"] if out.get("one_of") else out["skills"]
    return max([cfg["value"], *(cfg["ceilings"][k] for k in keys if k in cfg["ceilings"])])


MENU_HEAD = ("Agylite route: no clear match, so you choose. If this is work, read the one skill below that fits before the "
             "first edit and say which; if none fits, or it is a question or chat, use none.")
MENU_DONE = "Done means: `agylite verify` passes; for UI changes `agylite verify --browser`."


def _skill_menu(loader, router, unsure, prompt):
    """O57-2b: (text, [skill ids], [their files]) for a prompt no rule matched, within `unsure.max_tokens`; None when
    it is not work or no bundle is installed. The skills the prompt's own words hint at come first, then the everyday jobs."""
    from . import levels
    if not unsure["work"]:
        return None
    cfg = router.cfg["unsure"]
    try:
        offers = [(router.cards[cid]["description"].split(";")[0].split(" (")[0], levels.find_skill(loader, sid))
                  for cid in unsure["hints"][:1] for sid in primary_skill_ids(loader, [cid], prompt)]
        offers += [(m["for"], loader.bundle_entry(m["skill"])) for m in cfg["menu"]]
    except Exception:   # no bundle or an unreadable index: today's route applies
        return None
    root, lines, ids, files = None, [], [], []
    for what, entry in offers:
        if not entry or levels.skill_id(entry) in ids:
            continue
        if root is None:
            root = str(loader.source(entry))[:-len(entry["path"])]
            lines.append(f"Skills are in {root}files/")
        line = f"- {what}: {entry['path'].removeprefix('files/')}"
        if est_tokens(nbytes("\n".join([MENU_HEAD, *lines, line, MENU_DONE]) + "\n")) > cfg["max_tokens"]:
            break
        lines.append(line)
        ids.append(levels.skill_id(entry))
        files.append(str(loader.source(entry)))
    return ("\n".join([MENU_HEAD, *lines, MENU_DONE]) + "\n", ids, files) if ids else None


def production_line(project) -> str:
    """PP4: the stored product in one line and the next production command."""
    from ..production.detect import line
    from ..project.state import load_state
    try:
        product = (load_state(project) or {}).get("product")
    except Exception:   # no readable state: say so rather than block the prompt
        product = None
    if product and product.get("type"):
        return (f"Production rules for this product ({line(product)}): `agylite production plan --write` (or "
                "`--refresh`) writes them, `agylite production status` lists open blockers.")
    return ('Production rules: no product stored yet; run `agylite product detect "<the pitch>"`, confirm it with the '
            "user, then `agylite production plan --write`.")


def primary_skill_ids(loader, cids, query, hints=None) -> list:
    """Plan B: the skill ids (`<upstream>/<name>`) of these capabilities' primary skills, from the bundle index. A
    route's skill hint (D-050) leads the capability's sources_priority."""
    from . import levels
    hints = hints or {}
    try:
        prios = levels.source_priorities()
        out = []
        for cid in cids:
            prio = ([hints[cid]] if cid in hints else []) + list(prios.get(cid, ()))
            entry = levels.primary_skill(levels.capability_entries(loader, cid, prio), query, prio)
            if entry is not None and entry["kind"] == "skill":
                out.append(levels.skill_id(entry))
        return out
    except Exception:   # no bundle yet: fall back to the context command
        return []


def _inline_skill(loader, sid: str):
    """{key, path, text}: one skill's whole text (or its cached marker) for the hook; None when it is not bundled."""
    from . import levels
    try:
        entry = levels.find_skill(loader, sid)
        if entry is None:
            return None
        return {"key": entry["path"], "path": str(loader.source(entry)), "core": levels.is_core(loader, entry),
                "text": levels.whole_skill(loader, entry, level="L2")[0]}
    except Exception:   # no bundle or an unreadable file: fall back to the load command
        return None


def _scoped_pair(pair, root=None):
    """Step 4: a rule-scoped pair (Taste + Elaya) is named by path when its lead is too big to inline; the D-050 pairs
    keep their old behaviour (the lead alone), so the measured engineering suites do not change."""
    from . import levels
    if not pair:
        return None
    scoped = {(o["lead"], o["also"]) for o in levels._priorities(root).get("skill_overlaps") or [] if o.get("rules")}
    return pair if pair["pair_paths"] in scoped else None


def _scoped_finish(router, pair, ids, lead_cid, root=None) -> list:
    """A rule-scoped partner (Elaya next to Taste) does another job than the lead, so the finish lines of the routed
    capability its rule selects (design/landing-conversion) ride along too. D-050 pairs are one job: nothing added."""
    from . import levels
    if not pair:
        return []
    rules = {r for o in levels._priorities(root).get("skill_overlaps") or []
             if (o["lead"], o["also"]) == pair["pair_paths"] for r in o.get("rules") or []}
    cids = [c for r in router.cfg.get("rules") or [] if r["id"] in rules for c in r["select"] if c in ids and c != lead_cid]
    return [line for c in dict.fromkeys(cids) for line in router.cards[c].get("verification_requirements") or []]


def _overlap_partner(loader, sid: str, root=None, rules=None):
    """Option 2 (D-050): {lead, other, partner, path, text} when skill `sid` is one side of a `skill_overlaps` pair
    (`other` is the skill shown after `lead`'s name, `path` the partner's bundle path); else None."""
    from . import levels
    try:
        entry = levels.find_skill(loader, sid)
        pair = levels.overlap_pair(loader, entry, levels.skill_overlaps(root, rules)) if entry else None
        if pair is None:
            return None
        lead, also = pair
        partner = also if lead["path"] == entry["path"] else lead
        return {"lead": levels.skill_id(lead), "other": levels.skill_id(also), "partner": levels.skill_id(partner),
                "path": partner["path"], "source": str(loader.source(partner)),
                "pair_paths": (lead["path"], also["path"]),
                "text": levels.whole_skill(loader, partner, level="L2")[0]}
    except Exception:   # no bundle or an unreadable file: the first skill alone
        return None


def _mark_fired(host: str):
    """`agylite doctor` reports when the hook last fired (one small file, no event-log scan)."""
    from datetime import datetime, timezone

    from ..isolation import atomic
    atomic.write_text(agylite_home() / "hosts" / "prompt-hook.json",
                      json.dumps({"host": host, "last_fired": datetime.now(timezone.utc).isoformat()}))


def run(stdin_text: str, host: str) -> str:
    """Hook entry: parse Claude Code's UserPromptSubmit input (`prompt`, `session_id`, `cwd`); never raise."""
    try:
        data = json.loads(stdin_text or "")
        if not isinstance(data, dict) or not isinstance(data.get("prompt"), str):
            return ""
        from .budget import load_budgets
        return build(data["prompt"], data.get("session_id"), data.get("cwd"), host, budgets=load_budgets(),
                     transcript=data.get("transcript_path"))
    except Exception:   # the hook must never break or block a prompt
        return ""
