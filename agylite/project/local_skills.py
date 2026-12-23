"""A project's own skills and routes (Step 6 G): `<project>/.agylite/skills/<name>/SKILL.md` and, next to the folders,
`routes.yaml`, which says which requests they belong to. The prompt hook names the file for a matching request, on top
of Agylite's own route. `agylite validate`, run in the project, checks the folder.

Routes hold plain phrases only: a pattern from a cloned repository could hang the hook.
"""
from ..diagnostics.skill_quality import _frontmatter
from ..routing.classify import extract_urls, find_phrases, normalize
from .state import checked, read_yaml

FOLDER = "skills"
ROUTES_FILE = "routes.yaml"
KEYS = {"skill", "any", "unless"}
MAX_BYTES = 10000   # about 2,500 tokens, the same target as Agylite's own skills
MAX_NAMED = 2       # skills named for one prompt


def folder(project):
    return project.state_dir / FOLDER


def _read(project) -> tuple:
    """(usable routes, problems)."""
    path = folder(project) / ROUTES_FILE
    if not path.is_file():
        return [], []
    try:
        data = read_yaml(checked(project, path))
    except Exception as exc:   # YAML errors, encoding, a link out of the project
        return [], [f"{ROUTES_FILE} cannot be read: {str(exc).splitlines()[0]}"]
    rows = data.get("routes") if isinstance(data, dict) else None
    if not isinstance(rows, list):
        return [], [f"{ROUTES_FILE} needs a list called `routes`"]
    good, problems = [], []
    for n, row in enumerate(rows, 1):
        def phrases(key):
            return isinstance(row.get(key), list) and all(isinstance(p, str) and p.strip() for p in row[key])
        if not isinstance(row, dict) or not isinstance(row.get("skill"), str):
            problems.append(f"route {n}: needs `skill`")
        elif set(row) - KEYS:
            problems.append(f"route {n} ({row['skill']}): unknown {', '.join(sorted(map(str, set(row) - KEYS)))}; "
                            "a route has skill, any and unless")
        elif not phrases("any") or not row["any"] or ("unless" in row and not phrases("unless")):
            problems.append(f"route {n} ({row['skill']}): `any` (and `unless`) must be lists of phrases")
        else:
            good.append(row)
    return good, problems


def _skill_file(project, name):
    """The project's own SKILL.md called `name`, or None; a name is one folder, never a path."""
    if "/" in name or "\\" in name or name.startswith("."):
        return None
    path = folder(project) / name / "SKILL.md"
    try:
        checked(project, path)
    except PermissionError:
        return None
    return path if path.is_file() else None


def _installed(loader, sid) -> bool:
    from ..context.levels import find_skill
    try:
        return find_skill(loader, sid) is not None
    except Exception:   # no bundle installed
        return False


def hook_lines(project, prompt, loader) -> list:
    """What the prompt hook says for a request one of the project's routes matches."""
    if not folder(project).is_dir():
        return []
    routes, problems = _read(project)
    text = normalize(extract_urls(prompt)[0])
    out = []
    for name in dict.fromkeys(r["skill"] for r in routes
                              if find_phrases(text, r["any"]) and not find_phrases(text, r.get("unless") or [])):
        if len(out) == MAX_NAMED:
            break
        own = _skill_file(project, name)
        if own:
            out.append(f"This project has its own skill for this: before the first edit, read {own} and follow it. Where it "
                       "disagrees with another skill, the project's skill wins; security, browser and release checks stay.")
        elif _installed(loader, name):
            out.append(f"This project uses {name} for this: before the first edit, run `agylite skill load {name}`.")
        else:
            problems.append(name)
    if problems:
        out.append(f"Tell the user: .agylite/{FOLDER}/ has {len(problems)} problem(s); `agylite validate --no-unittest` lists them.")
    return out


def check(project, loader) -> tuple:
    """(problems, warnings, number of own skills) for `agylite validate`."""
    from ..events import injection
    base = folder(project)
    if not base.is_dir():
        return [], [], 0
    routes, problems = _read(project)
    warnings, names = [], sorted(p.name for p in base.iterdir() if p.is_dir() and not p.name.startswith("."))
    routed = {r["skill"] for r in routes}
    for name in names:
        path = _skill_file(project, name)
        if path is None:
            problems.append(f"{name}: no SKILL.md inside the project")
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        head = _frontmatter(text)
        if head.get("name", "").strip() != name or not head.get("description", "").strip():
            problems.append(f"{name}: SKILL.md must start with a header holding `name: {name}` and a `description`")
        if len(text.encode()) > MAX_BYTES:
            problems.append(f"{name}: {len(text.encode()):,} bytes; the limit is {MAX_BYTES:,}. Move detail to files it names")
        if name not in routed:
            problems.append(f"{name}: no route in {ROUTES_FILE}, so no request loads it")
        warnings += [f"{name}: {f['what']}: \"{f['quote']}\"" for f in injection.check(text, loader.bundle_dir)["findings"]]
    problems += [f"{ROUTES_FILE}: {s} is neither a folder here nor an installed skill"
                 for s in sorted(routed - set(names)) if not _installed(loader, s)]
    return problems, warnings, len(names)
