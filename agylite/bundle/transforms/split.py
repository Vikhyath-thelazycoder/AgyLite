"""O57-3 (D-059): core plus sections for the largest lead skills.

A split SKILL.md becomes a short hand-written core (`cores/<name>.md`, small enough to ride in the prompt hook) and
`SKILL-<part>.md` files in the same folder, so relative links still resolve. The parts joined in order are the original
body byte for byte: nothing is deleted. The core is written against one upstream version, so a changed upstream file or
a missing heading fails the build (RewriteDrift) until someone reviews the core.
"""
import re
from pathlib import Path

from ...context.sections import frontmatter
from ..store import git_blob_sha1
from .rewrites import RewriteDrift

CORES = Path(__file__).parent / "cores"
# Room for the hook's own lines (route, finish line, partner) inside `prompt_hook.max_chars` (9,600).
CORE_MAX_CHARS = 8000

# (repo, source path): core file, audited upstream blob the core was written from, [(part, the heading it starts at)];
# the first part starts right after the frontmatter.
SPLITS = {
    ("taste", "skills/taste-skill/SKILL.md"): ("taste.md", "433d92105c76671250013e0312d82cb413f552bc", [
        ("overview", None), ("decide", "## The run"), ("build", "### 6. Build it, still"), ("finish", "### 7. Gate"),
        ("rules", "## House rules"), ("special-cases", "## Special cases")]),
    ("cfsecurity", "skills/security-audit/SKILL.md"): ("cfsecurity.md", "92178dad304d3f63e37582a297026a7874e12c62", [
        ("execution-safety", None), ("audit-setup", "## Full audit setup"), ("audit-planning", "## Full audit planning"),
        ("principles", "## Core principles")]),
    ("archify", "archify/SKILL.md"): ("archify.md", "fe0448d8f02ab7ce81903d8ec50ef51cd9582346", [
        ("authoring", None), ("types", "## Type router"), ("delivery", "## Delivery")]),
    ("beyondseo", "SKILL.md"): ("beyondseo.md", "9d8c402d4412655baa81e210dc6bd6cf8208ba19", [
        ("run", None), ("audit", "## Understand and inspect"), ("report", "## Explain and improve"),
        ("reputation", "## Build reputation"), ("apply", "## Apply an authorised website goal")]),
    ("gstack", "ship/SKILL.md.tmpl"): ("gstack-ship.md", "6adf2d0aebcb0b0eb7ae7baf17597b987a7644ea", [
        ("control", None), ("prepare", "## Step 0: Detect the base branch"), ("release", "## Step 11.5: Bind the reviews"),
        ("verify", "## Step 16: Verification Gate"), ("push", "## Step 17: Push")]),
    # Step 6 skills over the skill-text target (D-064)
    ("lastmile", "plugin/skills/ship/SKILL.md"): ("lastmile-ship.md", "7ea9857a1b95637c03e1fa29ef4591087bd84100", [
        ("start", None), ("plan", "## 0. Where you stand"), ("sweep", "## 1. Rejection sweep"), ("build", "## 2. Version bump"),
        ("listing", "## 5. Store listing"), ("submit", "## 6. Upload and submit")]),
    ("ecc", "skills/kubernetes-patterns/SKILL.md"): ("ecc-kubernetes.md", "fdd0eba6883e14a1f82688acf9ef5a96ddc6180f", [
        ("deployment", None), ("probes", "## Probes — Liveness, Readiness, Startup"), ("network", "## Services and Ingress"),
        ("config", "## ConfigMaps and Secrets"), ("access", "## RBAC — Roles and ServiceAccounts"),
        ("scaling", "## Horizontal Pod Autoscaler (HPA)"), ("debug", "## kubectl Debugging Cheatsheet"),
        ("checks", "## Anti-Patterns")]),
    ("ecc", "skills/mysql-patterns/SKILL.md"): ("ecc-mysql.md", "d9043b49989034ac8d0a8f562d561a98452bfb38", [
        ("schema", None), ("queries", "## Query Patterns"), ("transactions", "## Transactions"),
        ("pools", "## Connection Pools"), ("operate", "## Diagnostics")]),
    ("ecc", "skills/deployment-patterns/SKILL.md"): ("ecc-deployment.md", "b9d279f8a99889b6f36db99b17b762374474dc99", [
        ("strategies", None), ("docker", "## Docker"), ("pipeline", "## CI/CD Pipeline"), ("health", "## Health Checks"),
        ("rollback", "## Rollback Strategy")]),
    ("addy", "skills/observability-and-instrumentation/SKILL.md"): (
        "addy-observability.md", "84d9cb373467fe0e15236e190833ecc90f840c38", [
            ("questions", None), ("logs", "### 3. Structured logging"), ("metrics", "### 4. Metrics"),
            ("alerts", "### 6. Alerting"), ("verify", "### 7. Verify the telemetry itself")]),
    ("addy", "skills/ci-cd-and-automation/SKILL.md"): ("addy-ci-cd.md", "118456fcb10225c030769a4fee7815b9c536b0ce", [
        ("pipeline", None), ("failures", "## Feeding CI Failures Back to Agents"), ("deploy", "## Deployment Strategies"),
        ("settings", "## Environment Management"), ("speed", "## CI Optimization")]),
    ("pgaiguide", "skills/design-postgres-tables/SKILL.md"): ("pgaiguide-tables.md", "20d8acb9f56761475793f9f041a14c898aafd60a", [
        ("types", None), ("constraints", "## Table Types"), ("indexes", "## Indexing"), ("workloads", "## Special Considerations"),
        ("jsonb", "## Generated Columns"), ("examples", "## Examples")]),
    ("pgaiguide", "skills/pgvector-semantic-search/SKILL.md"): (
        "pgaiguide-pgvector.md", "7188e436a949233ca6839b1ddabe7aeec358acd6", [
            ("setup", None), ("indexes", "## HNSW Index"), ("memory", "## Quantization Strategies"),
            ("filters", "## Filtering Best Practices"), ("operate", "## Bulk Loading")]),
}


def check_source(repo, path, source: bytes):
    """Raise RewriteDrift when the upstream file is not the one its core was written from."""
    core, blob, _parts = SPLITS[(repo, path)]
    if git_blob_sha1(source) != blob:
        raise RewriteDrift(f"{repo}:{path}: upstream changed, so review cores/{core} against it and update its blob")


def cut(repo, path, text: str) -> list:
    """[(part, text)]: the body cut at the listed headings, in order, nothing dropped."""
    body = text[frontmatter(text)[1]:]
    parts = SPLITS[(repo, path)][2]
    starts = [0]
    for _part, heading in parts[1:]:
        found = [m.start() for m in re.finditer(r"^" + re.escape(heading) + r"$", body, re.M)]
        if len(found) != 1 or found[0] <= starts[-1]:
            raise RewriteDrift(f"{repo}:{path}: heading not found exactly once, in order: {heading}")
        starts.append(found[0])
    return [(part, body[a:b]) for (part, _h), a, b in zip(parts, starts, starts[1:] + [len(body)])]


def apply(repo, path, source: bytes, dest: str, out: bytes) -> list:
    """[(destination, bytes)]: the file itself, or its core (first) and its section files."""
    if (repo, path) not in SPLITS:
        return [(dest, out)]
    check_source(repo, path, source)
    text = out.decode("utf-8")
    core = (CORES / SPLITS[(repo, path)][0]).read_text(encoding="utf-8")
    stem = dest[: -len(".md")]
    return [(dest, (text[:frontmatter(text)[1]] + core).encode("utf-8"))] + [
        (f"{stem}-{part}.md", chunk.encode("utf-8")) for part, chunk in cut(repo, path, text)]
