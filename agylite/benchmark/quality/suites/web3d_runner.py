"""web-3d: a new page with a live three.js scene and a slow scene to repair, against the 13 original three.js skills.

`web-3d/measure.mjs` opens the result in a real browser: errors on WebGPU and WebGL 2, frame time, the page without 3D,
reduced motion, a phone; for the repair also whether it still looks the same. `checks` is the share that passes. The new
pages then go to design-taste's blind judge, one call per run with all arms side by side."""
import json
import shutil
import subprocess
from pathlib import Path

from .. import harness
from . import HERE, addy_style, design_runner, load_suite, taste_runner

METRICS = {"checks": False, "judge_overall": False}
SUITE = HERE / "web-3d"
RUBRIC = """

For these pages the first screen is a live 3D scene. "fold-1440-a" and "-b" are the same screen two seconds apart,
"fold-1440-webgl" is the same screen on the older graphics path, "fold-390" is a phone. Count the scene under design and
creativity: does the water read as water with reflections, the fog as fog, the lantern as a light source; is the boat
recognisable; is the light believable; is the text over the scene readable."""


def cells(cfg):
    return [{k: t[k] for k in ("task", "kind", "prompt", "fixture") if k in t} for t in cfg["tasks"]]


def three_package(version: str) -> Path:
    """The three npm package, fetched once into the benchmark cache."""
    from ....paths import agylite_home
    home = agylite_home() / "benchmarks" / "cache" / f"three-{version}"
    if not (home / "package" / "package.json").is_file():
        home.mkdir(parents=True, exist_ok=True)
        subprocess.run(["npm", "pack", f"three@{version}", "--silent"], cwd=home, check=True, capture_output=True, timeout=300)
        subprocess.run(["tar", "xzf", f"three-{version}.tgz"], cwd=home, check=True, capture_output=True)
    return home / "package"


def workspace(cell, label: str, three: Path) -> Path:
    fixture = SUITE / "fixtures" / cell["fixture"] if cell.get("fixture") else None
    ws = addy_style.materialize(fixture, sorted(p.name for p in fixture.iterdir()), label) if fixture else harness.fresh_workspace(label)
    shutil.copytree(three, ws / "node_modules" / "three")
    return ws


def measure(ws: Path, cell, out: Path, three: Path) -> dict:
    from ....paths import agylite_home
    from ....runtimes import browser
    page = ws / "index.html" if (ws / "index.html").is_file() else taste_runner.find_page(ws)
    if page is None:
        return {"checks": {}, "facts": {"note": "no HTML page produced"}}
    out.mkdir(parents=True, exist_ok=True)
    cmd = ["node", str(SUITE / "measure.mjs"), "--dir", str(ws), "--entry", page.relative_to(ws).as_posix(), "--three", str(three),
           "--playwright", str(browser.runtime_dir(agylite_home())), "--out", str(out), "--kind", cell["kind"]]
    if cell.get("fixture"):
        cmd += ["--reference", str(SUITE / "fixtures" / cell["fixture"])]
    p = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
    if p.returncode:   # the instrument failed, not the page: the cell is recorded as an error and can be run again
        raise RuntimeError(f"measure.mjs: {p.stderr[-300:]}")
    return json.loads(p.stdout.strip().splitlines()[-1])


def share(checks: dict):
    counted = [v for v in checks.values() if v is not None]
    return round(sum(counted) / len(counted), 4) if counted else 0.0


def run_cell(cell, ctx):
    cfg = load_suite("web-3d")
    three = three_package(cfg["three"])
    ws = workspace(cell, ctx["label"], three)
    if ctx["arm"] == "baseline":
        arm = harness.ArmSetup("baseline")
    elif ctx["arm"] == "upstream":
        arm = harness.ArmSetup("upstream", project_skills=tuple(
            map(str, design_runner.upstream_skills(cfg, ctx["run_dir"] / "upstream-skills"))))
    else:
        arm = harness.agylite_arm(ctx["run_dir"], ctx.get("python"))
    rec = harness.run_session(cell["prompt"], ws, arm, model=ctx["model"], allowed_tools=taste_runner.TOOLS,
                              timeout=cfg["timeout_s"], out_dir=ctx["run_dir"] / "traces", label=ctx["label"])
    rec.pop("_trace", None)
    out = ctx["run_dir"] / "pages" / ctx["label"]
    shutil.copytree(ws, out / "page", ignore=lambda d, names: [n for n in names if n.startswith(".") or n == "node_modules"],
                    dirs_exist_ok=True)
    if rec.get("error"):   # cut off: never scored
        rec["metrics"] = {}
        return rec
    got = measure(ws, cell, out / "shots", three)
    rec["metrics"] = {"checks": share(got["checks"]), "judge_overall": None}
    rec["checks"], rec["facts"] = got["checks"], got["facts"]
    if cell["kind"] == "page" and got["checks"]:
        rec["shots"] = str(out / "shots")
    return rec


def finalize(records, ctx):
    return taste_runner.finalize(records, ctx, {c["task"]: c["prompt"] for c in cells(load_suite("web-3d"))}, RUBRIC)
