"""The production requirement catalogue (plan PP1): load, validate, select and render module pages.

config/production/profiles.yaml holds types, facets, markets, phases and the module matrix;
config/production/requirements.yaml holds one entry per rule, grouped by module with per-module defaults.
"""
import datetime
import re
from pathlib import Path

import yaml

from ..paths import repo_root

CONFIG_DIR = Path("config/production")
# shortcut: pages live here until PP4 adds the engineering/production-readiness capability; then point this at its references/
PAGES_DIR = CONFIG_DIR / "rules"
STALE_DAYS = 183  # laws move: a `checked` date older than this is a warning
REQUIRED = ("id", "title", "rule", "test", "phase", "blocker", "sources")
OPTIONAL = ("types", "facets", "markets", "refs", "decision", "question", "confirm", "checked", "example")
INHERITED = ("phase", "blocker", "types", "facets", "markets", "confirm", "checked")
CELLS = {"●": "always", "○": "facet", "◐": "named", "M": "market", "–": "na"}
SOURCE = re.compile(r"^(A§(?P<a>[0-9]+(?:\.[0-9]+)?a?)|B#(?P<b>[0-9]+)|C:(?P<c>[a-z0-9-]+))$")
REF = re.compile(r"^(A(0[1-9]|10)|API([1-9]|10)|LLM(0[1-9]|10)|ASVS-V([1-9]|1[0-7])|MASVS-[A-Z]+)$")
# stack and provider names belong in `example` only (gaps doc §6: the rules stay stack-neutral)
STACK_NAMES = ("Supabase", "Cloudflare", "Cashfree", "Razorpay", "Stripe", "Gemini", "Sarvam", "Vercel", "Netlify",
               "ZeptoMail", "PostHog", "GA4", "Turnstile", "Durable Object", "Redis", "Next.js", "Firebase",
               "Postgres", "Hotjar", "Gitleaks", "Semgrep", "Trivy", "ZAP", "Nuclei", "Dependabot", "SafeLine")


class CatalogueError(ValueError):
    pass


def _yaml(path: Path):
    try:
        return yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    except (OSError, yaml.YAMLError) as exc:
        raise CatalogueError(f"{path}: {exc}") from exc


def load(root: Path | None = None):
    """{profiles, rules (defaults merged, `module` set), c_sources, b_covered_by}."""
    base = (root or repo_root()) / CONFIG_DIR
    profiles, req = _yaml(base / "profiles.yaml"), _yaml(base / "requirements.yaml")
    rules = []
    for module, body in (req.get("modules") or {}).items():
        defaults = body.get("defaults") or {}
        for raw in body.get("rules") or []:
            rule = {k: defaults[k] for k in INHERITED if k in defaults}
            rule.update(raw)
            rule["module"] = module
            rules.append(rule)
    return {"profiles": profiles, "rules": rules, "c_sources": req.get("c_sources") or {},
            "b_covered_by": req.get("b_covered_by") or []}


def matrix(profiles):
    """{module: {type: cell kind}} from the matrix strings."""
    types = profiles["matrix_types"]
    out = {}
    for module, spec in profiles["modules"].items():
        cells = spec["matrix"].split()
        if len(cells) != len(types) or any(c not in CELLS for c in cells):
            raise CatalogueError(f"{module}: matrix must have {len(types)} cells from {' '.join(CELLS)}")
        out[module] = {t: CELLS[c] for t, c in zip(types, cells)}
    return out


def _type_terms(rule):
    """(restrict-to types or None, added ◐ types)."""
    terms = rule.get("types") or []
    added = {t[1:] for t in terms if t.startswith("+")}
    plain = {t for t in terms if not t.startswith("+")}
    return (plain or None), added


def _expand(markets, known):
    markets = set(markets or ())
    return (set(known) - {"global"}) | markets if "global" in markets else markets


def _rule_for_type(rule, kind, t):
    restrict, added = _type_terms(rule)
    if kind == "named":
        return t in added or (restrict is not None and t in restrict)
    return restrict is None or t in restrict


def _cell_on(kind, spec, facets, markets):
    if kind == "always" or kind == "named":
        return True
    if kind == "facet":
        return bool(set(spec.get("facets") or ()) & facets)
    if kind == "market":
        return bool(set(spec.get("markets") or ()) & markets)
    return False


def select(product, cat=None, root: Path | None = None):
    """select(product) → {"rules": [...], "not_applicable": [{module, reason, recheck}]}.

    product: {type, also: [...], facets: [...], markets: [...]}; `global` in markets means every market."""
    cat = cat or load(root)
    profiles = cat["profiles"]
    grid = matrix(profiles)
    types = [product["type"], *(product.get("also") or [])]
    facets = set(product.get("facets") or ())
    markets = _expand(product.get("markets"), profiles["markets"])
    live = {}
    for module, spec in profiles["modules"].items():
        live[module] = [(t, grid[module][t]) for t in types if _cell_on(grid[module][t], spec, facets, markets)]
    chosen = []
    for rule in cat["rules"]:
        if rule.get("facets") and not set(rule["facets"]) & facets:
            continue
        if rule.get("markets") and not _expand(rule["markets"], profiles["markets"]) & markets:
            continue
        if any(_rule_for_type(rule, kind, t) for t, kind in live[rule["module"]]):
            chosen.append(rule)
    used = {r["module"] for r in chosen}
    na = [{"module": m, **profiles["modules"][m]["na"]} for m in profiles["modules"] if m not in used]
    return {"rules": chosen, "not_applicable": na}


def problems(cat=None, root: Path | None = None, today: datetime.date | None = None):
    """(errors, warnings) for `agylite validate` check production-catalogue."""
    try:
        cat = cat or load(root)
        profiles = cat["profiles"]
        grid = matrix(profiles)
    except (CatalogueError, KeyError, TypeError) as exc:
        return [str(exc)], []
    errors, warnings = [], []
    phases = {p["id"] for p in profiles.get("phases") or []}
    types, facets, markets = set(profiles["types"]), set(profiles["facets"]), set(profiles["markets"])
    modules = profiles["modules"]
    if set(profiles["matrix_types"]) != types:
        errors.append("matrix_types must list every type once")
    for module, spec in modules.items():
        if "na" not in spec or not {"reason", "recheck"} <= set(spec["na"]):
            errors.append(f"{module}: `na` needs reason and recheck")
        unknown = set(spec.get("facets") or ()) - facets | set(spec.get("markets") or ()) - markets
        if unknown:
            errors.append(f"{module}: unknown facets or markets {sorted(unknown)}")
        kinds = set(grid[module].values())
        if "facet" in kinds and not spec.get("facets"):
            errors.append(f"{module}: ○ cells but no `facets`")
        if "market" in kinds and not spec.get("markets"):
            errors.append(f"{module}: M cells but no `markets`")
    seen = set()
    today = today or datetime.date.today()
    for rule in cat["rules"]:
        rid, module = rule.get("id", "?"), rule["module"]
        if rid in seen:
            errors.append(f"{rid}: duplicate id")
        seen.add(rid)
        if module not in modules:
            errors.append(f"{rid}: module {module} not in profiles.yaml")
        if not re.fullmatch(re.escape(module) + r"-\d{2,3}", rid):
            errors.append(f"{rid}: id must be {module}-<nn>")
        missing = [f for f in REQUIRED if rule.get(f) in (None, "", [])]
        if missing:
            errors.append(f"{rid}: missing {', '.join(missing)}")
        extra = set(rule) - set(REQUIRED) - set(OPTIONAL) - {"module"}
        if extra:
            errors.append(f"{rid}: unknown fields {sorted(extra)}")
        if not isinstance(rule.get("blocker"), bool):
            errors.append(f"{rid}: blocker must be true or false")
        if rule.get("phase") not in phases:
            errors.append(f"{rid}: unknown phase {rule.get('phase')!r}")
        named = {t.lstrip("+") for t in rule.get("types") or []}
        restrict, added = _type_terms(rule)
        if restrict and added:
            errors.append(f"{rid}: types mixes restrict and +added names")
        for label, values, known in (("types", named, types), ("facets", rule.get("facets"), facets),
                                     ("markets", rule.get("markets"), markets)):
            if set(values or ()) - known:
                errors.append(f"{rid}: unknown {label} {sorted(set(values) - known)}")
        for src in rule.get("sources") or []:
            m = SOURCE.match(str(src))
            if not m:
                errors.append(f"{rid}: bad source {src!r} (A§<section>, B#<n>, C:<key>)")
            elif m["b"] and not 1 <= int(m["b"]) <= 103:
                errors.append(f"{rid}: B item {m['b']} outside 1–103")
            elif m["c"] and m["c"] not in cat["c_sources"]:
                errors.append(f"{rid}: C source {m['c']!r} not in c_sources")
        for ref in rule.get("refs") or []:
            if not REF.match(str(ref)):
                errors.append(f"{rid}: bad ref {ref!r}")
        if bool(rule.get("decision")) != bool(rule.get("question")):
            errors.append(f"{rid}: decision and question go together")
        if rule.get("confirm") and not rule.get("checked"):
            errors.append(f"{rid}: confirm rows need a checked date")
        if rule.get("checked"):
            try:
                checked = rule["checked"] if isinstance(rule["checked"], datetime.date) \
                    else datetime.date.fromisoformat(str(rule["checked"]))
            except ValueError:
                errors.append(f"{rid}: checked {rule['checked']!r} is not a date")
            else:
                if (today - checked).days > STALE_DAYS:
                    warnings.append(f"{rid}: checked {checked} is older than {STALE_DAYS} days; re-check the law")
        text = " ".join(str(rule.get(f, "")) for f in ("title", "rule", "test"))
        stack = [n for n in STACK_NAMES if n in text]
        if stack:
            errors.append(f"{rid}: stack names {stack} outside `example`")
    for module, cells in grid.items():
        if module not in modules:
            continue
        own = [r for r in cat["rules"] if r["module"] == module]
        for t, kind in cells.items():
            if kind != "na" and not any(_rule_for_type(r, kind, t) for r in own):
                errors.append(f"{module} × {t}: cell is {kind} but no rule applies")
    for entry in cat["b_covered_by"]:
        if entry.get("module") not in modules:
            errors.append(f"b_covered_by {entry.get('items')}: unknown module {entry.get('module')}")
    errors += [f"{p}: stale or missing (run `agylite registry cards`)" for p in stale_pages(cat, root)]
    return errors, warnings


def b_items(cat):
    """B item numbers cited by rules, and those mapped in b_covered_by."""
    cited = {int(m["b"]) for r in cat["rules"] for s in r.get("sources") or [] if (m := SOURCE.match(str(s))) and m["b"]}
    mapped = set()
    for entry in cat["b_covered_by"]:
        for part in str(entry["items"]).split(","):
            lo, _, hi = part.strip().partition("-")
            mapped |= set(range(int(lo), int(hi or lo) + 1))
    return cited, mapped


def _applies_line(module, spec, grid):
    groups = {}
    for t, kind in grid[module].items():
        groups.setdefault(kind, []).append(t)
    label = {"always": "always", "facet": f"with facet {', '.join(spec.get('facets') or [])}",
             "named": "only rules that name the type", "market": f"market {', '.join(spec.get('markets') or [])}",
             "na": "not applicable"}
    return "; ".join(f"{label[k]}: {', '.join(v)}" for k, v in groups.items())


def render_pages(cat):
    """{MODULE: markdown} — one agent-facing page per module."""
    profiles = cat["profiles"]
    grid = matrix(profiles)
    phase_title = {p["id"]: p["title"] for p in profiles["phases"]}
    pages = {}
    for module, spec in profiles["modules"].items():
        lines = [f"<!-- Generated from config/production/requirements.yaml by `agylite registry cards`. Do not edit. -->",
                 f"# {module} — {spec['title']}", "",
                 f"Applies — {_applies_line(module, spec, grid)}.",
                 f"Not applicable when: {spec['na']['reason']}; recheck if {spec['na']['recheck']}.", ""]
        for r in (x for x in cat["rules"] if x["module"] == module):
            lines += [f"## {r.get('id')} — {r.get('title')}{' (blocker)' if r.get('blocker') else ''}", "",
                      str(r.get("rule")), "", f"- Test: {r.get('test')}",
                      f"- Phase: {phase_title.get(r.get('phase'), r.get('phase'))}"]
            scope = [f"{k} {', '.join(r[k])}" for k in ("types", "facets", "markets") if r.get(k)]
            if scope:
                lines.append(f"- Only for: {'; '.join(scope)}")
            if r.get("decision"):
                lines.append(f"- Decision ({r['decision']}): {r['question']}")
            if r.get("refs"):
                lines.append(f"- Refs: {', '.join(r['refs'])}")
            if r.get("confirm"):
                lines.append(f"- Confirm against the current official text (checked {r.get('checked')}); not legal advice")
            if r.get("example"):
                lines.append(f"- Example: {r['example']}")
            lines += [f"- Sources: {', '.join(r.get('sources') or [])}", ""]
        pages[module] = "\n".join(lines).rstrip() + "\n"
    return pages


def stale_pages(cat=None, root: Path | None = None):
    cat = cat or load(root)
    base = (root or repo_root()) / PAGES_DIR
    want = {f"{m}.md": text for m, text in render_pages(cat).items()}
    have = {p.name for p in base.glob("*.md")} if base.is_dir() else set()
    bad = [str(PAGES_DIR / n) for n, text in want.items()
           if not (base / n).is_file() or (base / n).read_text(encoding="utf-8") != text]
    return bad + [str(PAGES_DIR / n) for n in sorted(have - set(want))]


def write_pages(root: Path | None = None):
    """Render every module page; remove pages of removed modules; return the changed file names."""
    base = (root or repo_root()) / PAGES_DIR
    base.mkdir(parents=True, exist_ok=True)
    want = {f"{m}.md": text for m, text in render_pages(load(root)).items()}
    changed = []
    for name, text in want.items():
        path = base / name
        if not path.is_file() or path.read_text(encoding="utf-8") != text:
            path.write_text(text, encoding="utf-8")
            changed.append(name)
    for path in base.glob("*.md"):
        if path.name not in want:
            path.unlink()
            changed.append(path.name)
    return changed
