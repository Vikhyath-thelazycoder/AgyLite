"""Fetch the pinned upstream snapshots (D-023: the one explicit, user-initiated network step).

Blobless clone + sparse checkout of only the paths the bundle needs (bundled files, renderer inputs,
license/notice files), so the download is a fraction of the full upstream working trees.
"""
import json
import subprocess
import time
from pathlib import Path

from ..paths import repo_root
from .rules import (BUNDLED, classify, compile_rules, evidence_dir, load_capabilities,
                    load_rules, load_yaml, read_inventory)


RETRY_WAITS = (2, 5)   # seconds before the second and third try of a step that uses the network


class FetchError(RuntimeError):
    pass


def _git(*args, cwd=None, stdin=None, waits=()):
    for wait in (*waits, None):
        run = subprocess.run(["git", *args], cwd=cwd, input=stdin, capture_output=True, text=True)
        if run.returncode == 0:
            return run.stdout.strip()
        if wait is not None:
            time.sleep(wait)
    raise FetchError(f"git {args[0]} failed (exit {run.returncode}): {run.stderr.strip() or 'no message from git'}")


def needed_paths(evidence: Path):
    """{repo: [paths]} the build reads: bundled files, gstack renderer inputs, license/notice files."""
    rules_doc = load_rules()
    compile_rules(rules_doc, load_capabilities())
    licenses = json.loads((repo_root() / "third_party" / "licenses.json").read_text(encoding="utf-8"))
    needed = {}
    for repo, rr in rules_doc["repos"].items():
        inventory = {p for p, _, _ in read_inventory(evidence, repo)}
        paths = {p for p in inventory if classify(rr, p)["decision"] in BUNDLED}
        paths |= {i for p in paths for i in classify(rr, p).get("inputs", []) if i in inventory}   # generator inputs
        if repo == "gstack":  # generated SKILL.md / sections next to bundled templates are renderer inputs
            paths |= {p[: -len(".tmpl")] for p in paths if p.endswith(".tmpl") and p[: -len(".tmpl")] in inventory}
        paths |= set(licenses.get(repo, {}).get("license_files", []))
        paths |= {p for p in (".claude-plugin/plugin.json",) if p in inventory}   # license metadata (no LICENSE file)
        paths |= {p for p in inventory if p.rsplit("/", 1)[-1] == "SKILL.md"}   # skill catalog input (Plan B search)
        needed[repo] = sorted(paths)
    return needed


def drift(staging: Path, evidence: Path | None = None) -> list:
    """C1-7: [(name, checked-out sha or None)] for pinned upstreams whose staging checkout is not at the pin; a build
    from such staging fails the audited-hash check. `agylite bundle fetch` checks every pin out again."""
    pins = load_yaml((evidence or evidence_dir()) / "upstream-staging-snapshot.yaml")["snapshots"]
    out = []
    for name, meta in sorted(pins.items()):
        if not (staging / name / ".git").is_dir():
            out.append((name, None))
            continue
        head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=staging / name, capture_output=True, text=True).stdout.strip()
        if head != meta["head"]:
            out.append((name, head or None))
    return out


def fetch(staging: Path, evidence: Path | None = None, log=print):
    """Clone (blobless, sparse) or update each pinned upstream and check out its exact commit."""
    evidence = evidence or evidence_dir()
    pins = load_yaml(evidence / "upstream-staging-snapshot.yaml")["snapshots"]
    needed = needed_paths(evidence)
    staging.mkdir(parents=True, exist_ok=True)
    for name, meta in sorted(pins.items()):
        target, sha = staging / name, meta["head"]
        if not (target / ".git").is_dir():
            log(f"  cloning {meta['repo']} …")
            _git("clone", "--quiet", "--filter=blob:none", "--no-checkout", "--sparse",
                 f"https://github.com/{meta['repo']}.git", str(target), waits=RETRY_WAITS)
        _git("sparse-checkout", "set", "--no-cone", "--stdin", cwd=target,
             stdin="".join(f"/{p}\n" for p in needed.get(name, [])))
        try:
            _git("cat-file", "-e", f"{sha}^{{commit}}", cwd=target)
        except FetchError:
            _git("fetch", "--quiet", "origin", sha, cwd=target, waits=RETRY_WAITS)
        _git("checkout", "--quiet", "--detach", sha, cwd=target, waits=RETRY_WAITS)   # blobless: downloads the files
        head = _git("rev-parse", "HEAD", cwd=target)
        if head != sha:
            raise FetchError(f"{name}: checked out {head}, expected pinned {sha}")
        log(f"  {name:11} @ {sha[:7]}  ({len(needed.get(name, []))} paths)")
    return staging
