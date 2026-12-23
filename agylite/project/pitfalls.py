"""Project pitfalls: `<project>/.agylite/pitfalls.yaml`, mistakes made in this project that a later session must not
repeat (gap programme G2 E). Agylite never writes one by itself: the agent or the user does. Session start shows them.
"""
import re
from datetime import date

from ..events.log import emit
from ..events.redact import redact_text
from ..isolation.locks import project_lock
from .state import SCHEMA_VERSION, checked, read_yaml, write_yaml

PITFALLS_FILE = "pitfalls.yaml"
MAX_CHARS = 200     # one entry: what goes wrong and what to do instead, not the story
START_CHARS = 600   # all entries at session start, where about 1,000 bytes are free for state


def load(project) -> list:
    path = checked(project, project.state_dir / PITFALLS_FILE)
    return (read_yaml(path) or {}).get("pitfalls") or []


def _save(project, rows):
    path = checked(project, project.state_dir / PITFALLS_FILE, "write")
    path.parent.mkdir(parents=True, exist_ok=True)
    write_yaml(path, {"schema_version": SCHEMA_VERSION, "pitfalls": rows})


def add(project, text) -> tuple:
    """(entry, True when it is new); the same text twice stays one entry."""
    text = redact_text(" ".join(text.split()))
    if not text:
        raise ValueError("say what goes wrong and what to do instead")
    if len(text) > MAX_CHARS:
        raise ValueError(f"{len(text)} characters; the limit is {MAX_CHARS}. Keep what goes wrong and what to do instead")
    with project_lock(project, "pitfalls"):
        rows = load(project)
        same = next((r for r in rows if r["text"].casefold() == text.casefold()), None)
        if same:
            return same, False
        nums = [int(m.group(1)) for r in rows if (m := re.match(r"PF-(\d+)$", r["id"]))]
        entry = {"id": f"PF-{max(nums, default=0) + 1:03d}", "date": date.today().isoformat(), "text": text}
        _save(project, rows + [entry])
    emit(project, "STATE_UPDATED", details={"change": "pitfall_added", "pitfall": entry["id"]})
    return entry, True


def remove(project, pitfall_id) -> bool:
    with project_lock(project, "pitfalls"):
        rows = load(project)
        kept = [r for r in rows if r["id"] != pitfall_id]
        if len(kept) == len(rows):
            return False
        _save(project, kept)
    emit(project, "STATE_UPDATED", details={"change": "pitfall_removed", "pitfall": pitfall_id})
    return True


def start_lines(rows) -> list:
    """Session-start lines, newest first, within START_CHARS; the first line says how many are left out."""
    shown, used = [], 0
    for r in reversed(rows):
        line = f"  {r['id']}: {r['text']}"
        used += len(line)
        if used > START_CHARS:
            break
        shown.append(line)
    if not shown:
        return []
    count = f"newest {len(shown)} of {len(rows)}, all: " if len(shown) < len(rows) else ""
    return [f"pitfalls in this project, do not repeat them ({count}`agylite pitfalls list`):"] + shown
