"""Load, validate and match `config/routing.yaml` (v2) rules (spec §15 deterministic match)."""
import fnmatch
import re
from dataclasses import dataclass, field
from pathlib import Path

from ..paths import repo_root
from ..yamlcache import safe_load
from .classify import CHANGE_TYPES, find_phrases

PROJECT_STAGES = ("new", "existing", "unknown")
RULE_KEYS = {"id", "description", "any", "regex", "require_any", "unless", "project", "select", "suppress",
             "pipeline", "explicit", "weight", "requires_urls", "url_hosts", "skill", "only", "only_domains", "change_type",
             "stack", "stack_unless", "unless_regex", "finish"}   # Step 4b: project stack tags every one of `stack` / none of `stack_unless`


@dataclass
class RuleHit:
    rule: str
    select: list
    weight: int
    matched: list
    suppress: list = field(default_factory=list)
    pipeline: list = field(default_factory=list)
    explicit: bool = False
    skill: str | None = None   # D-050: the bundle path of the skill this rule means, for its first `select`
    only: bool = False          # C3-5: when it matches, the route keeps only what `only` rules select
    change_type: str | None = None   # C3-5: the change type the rule decides (beats the keyword order)
    only_domains: list = field(default_factory=list)   # like `only`, but keeps every capability of these domains


def load_routing(root: Path | None = None):
    return safe_load(((root or repo_root()) / "config" / "routing.yaml").read_text(encoding="utf-8")) or {}


def load_hierarchy(root: Path | None = None):
    """{role: level} from config/priorities.yaml conflict_hierarchy (level 1 wins)."""
    data = safe_load(((root or repo_root()) / "config" / "priorities.yaml").read_text(encoding="utf-8")) or {}
    return {e["source"]: e["level"] for e in data.get("conflict_hierarchy") or []}


def _glob_match(path: str, pattern: str) -> bool:
    path = path.replace("\\", "/").lstrip("./")
    if fnmatch.fnmatchcase(path, pattern):
        return True
    # `**/x` also matches `x` at the top level.
    return pattern.startswith("**/") and fnmatch.fnmatchcase(path, pattern[3:])


def validate_routing(cfg, cards, hierarchy):
    """Problems with a routing config against the capability cards and the conflict hierarchy."""
    p = []
    if cfg.get("version") != 2:
        return [f"config/routing.yaml version must be 2, got {cfg.get('version')!r}"]
    domains = {cid.split("/", 1)[0] for cid in cards}
    ct = cfg.get("change_types") or {}
    listed = [e.get("type") for e in ct.get("order") or []]
    if sorted(listed) != sorted(CHANGE_TYPES):
        p.append(f"change_types.order must list each spec §54 type once; missing {sorted(set(CHANGE_TYPES) - set(listed))}, "
                 f"unknown {sorted(set(listed) - set(CHANGE_TYPES))}")
    for e in ct.get("order") or []:
        if not e.get("keywords"):
            p.append(f"change type {e.get('type')}: keywords must be non-empty")
    for rx in ct.get("ignore") or []:
        try:
            re.compile(rx)
        except re.error as exc:
            p.append(f"change_types.ignore: bad regex {rx!r}: {exc}")
    for dom, t in (ct.get("default_by_domain") or {}).items():
        if dom not in domains or t not in CHANGE_TYPES:
            p.append(f"change_types.default_by_domain: {dom} → {t} is not a known domain/type")
    if ct.get("fallback") not in CHANGE_TYPES:
        p.append("change_types.fallback must be a spec §54 type")
    p += [f"url_only: unknown capability {c}" for c in cfg.get("url_only") or [] if c not in cards]
    merge = cfg.get("review_merge") or {}
    p += [f"review_merge.partners: unknown capability {c}" for c in merge.get("partners") or {} if c not in cards]
    p += [f"suggest: unknown capability {s.get('capability')}" for s in cfg.get("suggest") or [] if s.get("capability") not in cards]
    fresh = cfg.get("fresh_review") or {}
    rule_ids = {r.get("id") for r in cfg.get("rules") or []}
    p += [f"fresh_review: unknown change type {t}" for t in fresh.get("change_types") or [] if t not in CHANGE_TYPES]
    p += [f"fresh_review: unknown rule {r}" for r in fresh.get("unless_rules") or [] if r not in rule_ids]
    for rx in cfg.get("vague_followup") or []:
        try:
            re.compile(rx)
        except re.error as exc:
            p.append(f"vague_followup: bad regex {rx!r}: {exc}")
    small = cfg.get("small_change")
    if small is not None and not (small.get("any") and small.get("steps")):
        p.append("small_change needs `any` (phrases) and `steps` (lifecycle step names)")
    adds = cfg.get("change_type_adds") or {}
    p += [f"change_type_adds: unknown change type {t}" for t in adds.get("types") or [] if t not in CHANGE_TYPES]
    p += [f"change_type_adds: unknown capability {c}" for c in adds.get("add") or [] if c not in cards]
    for r in cfg.get("roles") or []:
        if r.get("role") not in hierarchy:
            p.append(f"roles: {r.get('match')} → unknown hierarchy role {r.get('role')!r}")
    if not any(r.get("match") == "*" for r in cfg.get("roles") or []):
        p.append("roles: needs a final catch-all `*` entry")
    unsure = cfg.get("unsure") or {}
    p += [f"unsure.protected: unknown capability {c}" for c in unsure.get("protected") or [] if c not in cards]
    p += [f"unsure.menu: {m} needs `for` and a bundle path files/…/SKILL.md" for m in unsure.get("menu") or []
          if not m.get("for") or not re.fullmatch(r"files/.+/SKILL\.md", str(m.get("skill")))]
    seen = set()
    for rule in cfg.get("rules") or []:
        rid = rule.get("id")
        if not rid or rid in seen:
            p.append(f"rule {rid!r}: id missing or duplicated")
        seen.add(rid)
        unknown = set(rule) - RULE_KEYS
        if unknown:
            p.append(f"rule {rid}: unknown keys {sorted(unknown)}")
        if not rule.get("any") and not rule.get("regex") and not rule.get("url_hosts"):
            p.append(f"rule {rid}: needs `any` keywords, `regex` or `url_hosts`")
        if "url_hosts" in rule and not (isinstance(rule["url_hosts"], list) and all(
                isinstance(h, str) and h and "/" not in h for h in rule["url_hosts"])):
            p.append(f"rule {rid}: url_hosts must be a list of host names")
        if "requires_urls" in rule and not isinstance(rule["requires_urls"], bool):
            p.append(f"rule {rid}: requires_urls must be true or false")
        for rx in (rule.get("regex") or []) + (rule.get("unless_regex") or []):
            try:
                re.compile(rx)
            except re.error as exc:
                p.append(f"rule {rid}: bad regex {rx!r}: {exc}")
        if not rule.get("select"):
            p.append(f"rule {rid}: select must be non-empty")
        if "skill" in rule and not (isinstance(rule["skill"], str) and rule["skill"].startswith("files/")
                                    and rule["skill"].endswith("/SKILL.md")):
            p.append(f"rule {rid}: skill must be a bundle path files/…/SKILL.md")
        if "finish" in rule and not ("skill" in rule and isinstance(rule["finish"], str) and rule["finish"].strip()):
            p.append(f"rule {rid}: finish is one line of text for the rule's own skill")
        if "change_type" in rule and rule["change_type"] not in CHANGE_TYPES:
            p.append(f"rule {rid}: change_type must be a spec §54 type")
        for cid in rule.get("select") or []:
            card = cards.get(cid)
            if card is None:
                p.append(f"rule {rid}: selects unknown capability {cid}")
                continue
            mode = card["activation_conditions"]["mode"]
            if mode in ("fallback", "explicit") and not rule.get("explicit"):
                p.append(f"rule {rid}: {cid} is {mode}-only; the rule must be `explicit: true`")
            if mode == "internal":
                p.append(f"rule {rid}: {cid} is internal and is reached through dependencies, never routed")
            if not card["enabled"] or card.get("runtime_status") == "DISABLED_BY_POLICY":
                p.append(f"rule {rid}: {cid} is disabled by policy and can never be routed (D-035)")
        for dom in rule.get("only_domains") or []:
            if dom not in domains:
                p.append(f"rule {rid}: only_domains names unknown domain {dom}")
        for target in rule.get("suppress") or []:
            if target not in cards and target not in domains:
                p.append(f"rule {rid}: suppresses unknown domain/capability {target}")
        for dom in rule.get("pipeline") or []:
            if dom not in domains:
                p.append(f"rule {rid}: pipeline names unknown domain {dom}")
        for stage in rule.get("project") or []:
            if stage not in PROJECT_STAGES:
                p.append(f"rule {rid}: project stage {stage!r} not in {PROJECT_STAGES}")
        if not isinstance(rule.get("weight", 1), int) or rule.get("weight", 1) < 1:
            p.append(f"rule {rid}: weight must be a positive integer")
    for i, entry in enumerate(cfg.get("paths") or []):
        if not entry.get("glob") or not entry.get("select"):
            p.append(f"paths[{i}]: needs glob and select")
        p += [f"paths[{i}]: unknown capability {c}" for c in entry.get("select") or [] if c not in cards]
    proj = cfg.get("project") or {}
    p += [f"project.existing_adds: unknown capability {c}" for c in proj.get("existing_adds") or [] if c not in cards]
    p += [f"project.new_forbids_domains: unknown domain {d}" for d in proj.get("new_forbids_domains") or []
          if d not in domains]
    p += [f"project.existing_change_types: unknown type {t}" for t in proj.get("existing_change_types") or []
          if t not in CHANGE_TYPES]
    return p


def url_host(url: str) -> str:
    host = re.sub(r"^https?://", "", url, flags=re.I).split("/", 1)[0].split("?", 1)[0].split(":", 1)[0].lower()
    return host[4:] if host.startswith("www.") else host


def host_matches(host: str, wanted) -> bool:
    return any(host == h or host.endswith("." + h) for h in wanted)


def match_rules(text: str, cfg, stage: str, has_urls=False, urls=(), stack=()):
    """Every rule whose conditions hold for normalized `text`, the project stage and (MP4 §2.5 `requires_urls`) whether
    the request carries URLs. MP5 §1.5 `url_hosts`: a URL on one of these hosts (or a subdomain) matches the rule like
    a keyword does (URLs are masked out of `text`, so a host never matches as a word)."""
    hits = []
    hosts = [url_host(u) for u in urls]
    for rule in cfg.get("rules") or []:
        if rule.get("project") and stage not in rule["project"]:
            continue
        if rule.get("requires_urls") and not has_urls:
            continue
        if not set(rule.get("stack") or ()) <= set(stack) or set(rule.get("stack_unless") or ()) & set(stack):
            continue
        matched = find_phrases(text, rule.get("any") or [])
        matched += [f"/{rx}/" for rx in rule.get("regex") or [] if re.search(rx, text)]
        matched += sorted({f"url:{h}" for h in hosts if host_matches(h, rule.get("url_hosts") or ())})
        if not matched:
            continue
        if rule.get("require_any") and not find_phrases(text, rule["require_any"]):
            continue
        if rule.get("unless") and find_phrases(text, rule["unless"]):
            continue
        if any(re.search(rx, text) for rx in rule.get("unless_regex") or []):
            continue
        hits.append(RuleHit(rule=rule["id"], select=list(rule["select"]), weight=rule.get("weight", 1),
                            matched=matched, suppress=list(rule.get("suppress") or []),
                            pipeline=list(rule.get("pipeline") or []), explicit=bool(rule.get("explicit")),
                            skill=rule.get("skill"), only=bool(rule.get("only")),
                            change_type=rule.get("change_type"),
                            only_domains=list(rule.get("only_domains") or [])))
    return hits


def match_paths(paths, cfg):
    hits = []
    for entry in cfg.get("paths") or []:
        matched = sorted({p for p in paths for g in entry["glob"] if _glob_match(p, g)})
        if matched:
            hits.append(RuleHit(rule=f"path:{entry['glob'][0]}", select=list(entry["select"]), weight=3,
                                matched=matched[:5]))
    return hits


def role_of(cid: str, roles):
    for r in roles:
        if fnmatch.fnmatchcase(cid, r["match"]):
            return r["role"]
    return "domain-specialists"
