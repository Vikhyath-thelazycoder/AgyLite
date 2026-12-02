"""Product detector (plan PP2): request words and repository markers → product type, facets and markets.

Deterministic and offline; the signals live in config/production/profiles.yaml (`words`, `markers`, `covers`,
`not_words`). What it cannot tell goes in `unknown`, which the intake turns into one question (gaps doc §2.4).
"""
import json
import re
from pathlib import Path

from ..routing.classify import normalize, phrase_pattern
from . import catalogue

# Primary type when several match: the type whose rules are widest comes first (a web app with mobile apps → web-app).
PRIMARY_ORDER = ("marketplace", "ecommerce", "web-app", "content-site", "mobile-app", "api-service", "static-site",
                 "browser-extension", "cli-or-library")
MONEY_TYPES = {"web-app", "content-site", "mobile-app", "api-service"}   # who pays is unclear unless a facet says so
NO_MARKET_TYPES = {"cli-or-library"}                                     # no market module applies
PAY_FACETS = {"payments-one-time", "subscriptions"}
FREE_WORDS = ("free", "no payments", "non profit", "nonprofit", "internal tool", "open source")


def _text(s: str) -> str:
    return normalize(s or "").replace("-", " ")


def _matches(text, phrases, ignore):
    """The phrases found in text, longest first; a span used by a longer phrase (or an ignored one) is not reused."""
    taken = [False] * len(text)
    found = []
    for phrase in sorted({*phrases, *ignore}, key=len, reverse=True):
        p = _text(phrase)
        rx = re.compile(re.escape(p)) if not re.search(r"\w", p) else phrase_pattern(p)
        for m in rx.finditer(text):
            if any(taken[m.start():m.end()]):
                continue
            taken[m.start():m.end()] = [True] * (m.end() - m.start())
            if phrase in phrases:
                found.append(phrase)
    return found


def _package_deps(root: Path):
    try:
        data = json.loads((root / "package.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return set()
    return {*(data.get("dependencies") or {}), *(data.get("devDependencies") or {})}


def _marker_hit(root: Path, marker: str, deps) -> bool:
    if marker.endswith("/"):
        return (root / marker).is_dir()
    if "*" in marker:
        return any(root.glob(marker))
    name, sep, needle = marker.partition(":")
    path = root / name
    if not sep:
        return path.is_file()
    if name == "package.json":
        return needle in deps
    try:
        return needle.lower() in path.read_text(encoding="utf-8", errors="ignore").lower()
    except OSError:
        return False


def classify(request: str = "", root: Path | None = None, profiles=None):
    """{type, also, facets, markets, confidence, evidence, unknown}; type is None when nothing matched."""
    profiles = profiles or catalogue.load()["profiles"]
    text = _text(request)
    ignore = profiles.get("not_words") or []
    deps = _package_deps(root) if root else set()
    evidence, hits = [], {}
    for field in ("types", "facets", "markets"):
        group = profiles[field]
        words = {w: name for name, spec in group.items() for w in spec.get("words") or []}
        found = _matches(text, set(words), ignore)
        exact = {w: name for name, spec in group.items() for w in spec.get("exact_words") or []}
        found += [w for w in exact if re.search(rf"(?<![\w-]){re.escape(w)}(?![\w-])", request or "")]
        words.update(exact)
        for w in found:
            hits.setdefault(field, {}).setdefault(words[w], 0)
            hits[field][words[w]] += 1
            evidence.append({"field": field[:-1], "value": words[w], "signal": w, "source": "request"})
        if root:
            for name, spec in group.items():
                for marker in spec.get("markers") or []:
                    if _marker_hit(root, marker, deps):
                        hits.setdefault(field, {}).setdefault(name, 0)
                        hits[field][name] += 1
                        evidence.append({"field": field[:-1], "value": name, "signal": marker, "source": "repo"})
    types = [t for t in PRIMARY_ORDER if t in hits.get("types", {})]
    covered = {c for t in types for c in profiles["types"][t].get("covers") or []}
    primary = types[0] if types else None
    also = [t for t in types[1:] if t not in covered]
    facets = [f for f in profiles["facets"] if f in hits.get("facets", {})]
    markets = [m for m in profiles["markets"] if m in hits.get("markets", {})]
    unknown = []
    if not primary:
        unknown.append("type")
    if not markets and not ({primary, *also} <= NO_MARKET_TYPES):
        unknown.append("markets")
    if ({primary, *also} & MONEY_TYPES and not {primary, *also} & {"ecommerce", "marketplace"}
            and not PAY_FACETS & set(facets) and not _matches(text, set(FREE_WORDS), ())):
        unknown.append("payments")
    score = hits.get("types", {}).get(primary, 0)
    confidence = "high" if score >= 2 and not unknown else "medium" if score else "low"
    return {"type": primary, "also": also, "facets": facets, "markets": markets, "confidence": confidence,
            "evidence": evidence, "unknown": unknown}


def check(product, profiles):
    """Problems with a user-given product (unknown names); [] when valid."""
    out = []
    for field, key in (("types", "type"), ("types", "also"), ("facets", "facets"), ("markets", "markets")):
        values = product.get(key)
        values = [values] if isinstance(values, str) else values or []
        out += [f"unknown {key} {v!r} (one of: {', '.join(profiles[field])})" for v in values if v not in profiles[field]]
    if not product.get("type"):
        out.append("a product needs a type (--type)")
    return out


def line(product) -> str:
    """One line for the session start: `ecommerce +mobile-app · IN, US · accounts, payments-one-time`."""
    if not product or not product.get("type"):
        return ""
    parts = [" ".join([product["type"], *(f"+{t}" for t in product.get("also") or [])]),
             ", ".join(product.get("markets") or []) or "market ?",
             ", ".join(product.get("facets") or []) or "no facets"]
    if product.get("unknown"):
        parts.append(f"unknown: {', '.join(product['unknown'])} (`agylite product set …`)")
    return " · ".join(parts)
