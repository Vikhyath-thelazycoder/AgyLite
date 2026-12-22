"""The whole test suite, once, in parallel (O57-5). `scripts/validate` and CI use it; alone: `python -m agylite.diagnostics.suite`.

One process per test file, so no file can change the result of another (a leaked AGYLITE_HOME hid a failing test until
2026-12-22). A second run on the same checkout waits for the first: two at once overloaded the owner's machine.
"""
import os
import re
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from ..isolation.locks import project_lock
from ..paths import repo_root
from ..project.identity import detect

MAX_WORKERS = 4   # tests start processes of their own; six workers next to `validate` meant a load of about 40


def _run_file(root: Path, path: Path) -> tuple[str, int, int, str]:
    """(module, tests run, tests skipped, output when it failed)."""
    module = ".".join(path.relative_to(root).with_suffix("").parts)
    p = subprocess.run([sys.executable, "-m", "unittest", module], capture_output=True, text=True, cwd=root)
    summary = p.stderr[p.stderr.rfind("\nRan "):]   # the last one: a failure message may quote another run's output
    ran, skipped = re.search(r"^Ran (\d+) test", summary, re.M), re.search(r"skipped=(\d+)", summary)
    count = int(ran[1]) if ran else 0
    failed = p.returncode != 0 or not count   # a file that runs nothing is a broken file, not a pass
    return module, count, int(skipped[1]) if skipped else 0, (p.stdout + p.stderr or "no tests ran") if failed else ""


def run(root: Path) -> tuple[bool, str]:
    """(passed, report)."""
    files = sorted((root / "tests").rglob("test_*.py"))
    with project_lock(detect(root), "test-suite", timeout=1800):
        start = time.monotonic()
        with ThreadPoolExecutor(min(MAX_WORKERS, os.cpu_count() or 1)) as pool:
            results = list(pool.map(lambda f: _run_file(root, f), files))
        seconds = time.monotonic() - start
    failures = [(m, out) for m, _n, _s, out in results if out]
    lines = [f"── {m}\n{out.strip()[-4000:]}" for m, out in failures]
    lines.append(f"{sum(r[1] for r in results)} tests in {len(files)} files, {sum(r[2] for r in results)} skipped, "
                 f"{len(failures)} files failed, {seconds:.0f} s")
    return bool(files) and not failures, "\n".join(lines)


if __name__ == "__main__":
    ok, report = run(repo_root())
    print(report)
    sys.exit(not ok)
