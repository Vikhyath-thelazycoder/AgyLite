"""How this codebase is written (Step 6 H): `<project>/.agylite/conventions.md`. `agylite conventions learn` counts what
the files already do and writes one line per clear habit between two markers; lines a person adds outside the markers
stay. The prompt hook sends the file once per session, with a code change. No model call, and no code is copied.
"""
import re
import subprocess
from collections import Counter
from pathlib import PurePosixPath

from ..codebase.structural import TEST_DIRS, is_runnable_test, scan
from ..events.injection import INVISIBLE, TAGS
from ..events.log import emit
from ..isolation import atomic
from ..isolation.locks import project_lock
from .state import checked

CONVENTIONS_FILE = "conventions.md"
START, END = "<!-- agylite:learned -->", "<!-- /agylite:learned -->"
SHARE = 0.8        # a habit is what at least this share does …
MIN_SEEN = 5       # … out of at least this many
SAMPLE = 200       # files read per language
SEND_CHARS = 900   # sent with the route
LANGS = {"Python": (".py",), "JavaScript/TypeScript": (".js", ".jsx", ".mjs", ".cjs", ".ts", ".tsx", ".mts", ".cts"),
         "Vue": (".vue",), "Svelte": (".svelte",), "Go": (".go",), "Ruby": (".rb",), "Java": (".java",),
         "Kotlin": (".kt", ".kts"), "Rust": (".rs",), "PHP": (".php",), "C#": (".cs",), "Swift": (".swift",),
         "Dart": (".dart",)}
# Names of one word fit every style, so they say nothing.
STYLES = (("snake_case", r"[a-z0-9]+(?:_[a-z0-9]+)+"), ("kebab-case", r"[a-z0-9]+(?:-[a-z0-9]+)+"),
          ("PascalCase", r"(?:[A-Z][a-z0-9]+){2,}"), ("camelCase", r"[a-z][a-z0-9]*(?:[A-Z][a-z0-9]*)+"))
LOCKFILES = {"pnpm-lock.yaml": "pnpm", "yarn.lock": "yarn", "package-lock.json": "npm", "bun.lock": "bun", "bun.lockb": "bun",
             "uv.lock": "uv", "poetry.lock": "Poetry", "Pipfile.lock": "Pipenv"}
TOOLS = (("Prettier", (".prettierrc*", "prettier.config.*")), ("ESLint", (".eslintrc*", "eslint.config.*")),
         ("Biome", ("biome.json*",)), ("Ruff", ("ruff.toml", ".ruff.toml")), ("RuboCop", (".rubocop.yml",)),
         ("golangci-lint", (".golangci.*",)), ("EditorConfig", (".editorconfig",)))
COMMIT = re.compile(r"(?:feat|fix|docs|chore|refactor|test|perf|build|ci|style|revert)(?:\([^)]+\))?!?: ")


def _habit(counter) -> tuple | None:
    """(value, count, total) when one value is a clear majority."""
    total = sum(counter.values())
    if total < MIN_SEEN:
        return None
    value, n = counter.most_common(1)[0]
    return (value, n, total) if n / total >= SHARE else None


def _indent(text):
    for line in text.splitlines():
        m = re.match(r"(\t+| {2,8})(?=[^\s*])", line)
        if m:
            return "tabs" if m.group(1)[0] == "\t" else f"{len(m.group(1))} spaces"
    return None


def _test_shape(path):
    """`test_*.py`, `*.test.ts`, …: the fixed part of a test's file name."""
    name = PurePosixPath(path).name
    for rx, shape in ((r"test_.+(\.\w+)$", "test_*{}"), (r".+(\.(?:test|spec)\.\w+)$", "*{}"),
                      (r".+((?:_test|_spec|Tests?)\.\w+)$", "*{}")):
        m = re.match(rx, name)
        if m:
            return shape.format(m.group(1))
    return None


def measure(root) -> list:
    """The lines to write, one per clear habit."""
    files, _ = scan(root)
    out = []
    tests = [f for f in files if is_runnable_test(f)]
    code = [f for f in files if f not in set(tests)]
    for lang, exts in LANGS.items():
        mine = [f for f in code if PurePosixPath(f).suffix.lower() in exts]
        if len(mine) < MIN_SEEN:
            continue
        styles = Counter(s for f in mine for s, rx in STYLES if re.fullmatch(rx, PurePosixPath(f).name.split(".")[0]))
        if h := _habit(styles):
            out.append(f"{lang} file names: {h[0]} ({h[1]} of {h[2]})")
        step = max(1, len(mine) // SAMPLE)
        indents, quotes, semis = Counter(), Counter(), Counter()
        for f in mine[::step][:SAMPLE]:
            try:
                with open(root / f, encoding="utf-8", errors="replace") as fh:
                    text = fh.read(20000)
            except OSError:
                continue
            if i := _indent(text):
                indents[i] += 1
            single, double = len(re.findall(r"'[^'\"\n]*'", text)), len(re.findall(r'"[^\'"\n]*"', text))
            if single != double:
                quotes["single" if single > double else "double"] += 1
            if lang.startswith("JavaScript"):
                ends = [ln.rstrip()[-1] for ln in text.splitlines() if re.match(r"\s*(?:import|const|let|return)\b.*[;\w)'\"]$", ln.rstrip())]
                if ends:
                    semis["with" if ends.count(";") * 2 > len(ends) else "without"] += 1
        style = [f"{h[0]} to indent" for h in [_habit(indents)] if h]
        if lang in ("Python", "JavaScript/TypeScript"):
            style += [f"{h[0]} quotes" for h in [_habit(quotes)] if h]
        style += [f"{h[0]} semicolons" for h in [_habit(semis)] if h]
        if style:
            out.append(f"{lang} style: {', '.join(style)}")
    shapes = Counter(filter(None, map(_test_shape, tests)))
    if h := _habit(shapes):
        tops = Counter(PurePosixPath(f).parts[0] if len(PurePosixPath(f).parts) > 1 else "." for f in tests)
        beside = sum(any(PurePosixPath(c).parent == PurePosixPath(t).parent for c in code) for t in tests)
        top = _habit(tops)
        where = (f"under {top[0]}/" if top and top[0] in TEST_DIRS else   # test helpers there are not the code under test
                 "next to the code they test" if beside / len(tests) >= SHARE else "")
        out.append(f"Tests are named {h[0]}" + (f", {where}" if where else "") + f" ({h[1]} of {h[2]})")
    tools = [name for name, globs in TOOLS if any(next(root.glob(g), None) for g in globs)]
    try:
        pyproject = (root / "pyproject.toml").read_text(encoding="utf-8", errors="replace")
    except OSError:
        pyproject = ""
    tools += [n for n, key in (("Ruff", "[tool.ruff"), ("Black", "[tool.black"), ("mypy", "[tool.mypy")) if key in pyproject and n not in tools]
    if tools:
        out.append(f"Set up in this project: {', '.join(tools)}; their settings win over the lines above")
    locks = [tool for name, tool in LOCKFILES.items() if (root / name).is_file()]
    if locks:
        out.append(f"Packages: {', '.join(dict.fromkeys(locks))} (from the lock file)")
    try:
        log = subprocess.run(["git", "-C", str(root), "log", "-n", "100", "--no-merges", "--format=%s"], capture_output=True,
                             encoding="utf-8", errors="replace", timeout=10).stdout.splitlines()
    except (OSError, subprocess.TimeoutExpired):
        log = []
    if (h := _habit(Counter(bool(COMMIT.match(s)) for s in log))) and h[0]:
        out.append(f"Commit messages: `type(scope): summary` ({h[1]} of the last {h[2]})")
    return out


def path_of(project, mode="read"):
    return checked(project, project.state_dir / CONVENTIONS_FILE, mode)


def learn(project) -> list:
    """Measure and write; what a person wrote outside the markers stays as it is."""
    lines = measure(project.root)
    block = "\n".join([START, *(f"- {ln}" for ln in lines), END])
    with project_lock(project, "conventions"):
        path = path_of(project, "write")
        old = path.read_text(encoding="utf-8") if path.is_file() else None
        if old is None:
            new = (f"# Conventions\n\nMeasured by `agylite conventions learn`, which replaces only the lines between the "
                   f"markers.\n\n{block}\n\nYour own rules, one per line:\n")
        elif old.count(START) == 1 and old.count(END) == 1 and old.index(START) < old.index(END):
            new = old[:old.index(START)] + block + old[old.index(END) + len(END):]
        else:
            raise ValueError(f"{path} has no single pair of {START} and {END} markers; add them where the measured lines belong")
        if new != old:
            path.parent.mkdir(parents=True, exist_ok=True)
            atomic.write_text(path, new)
    emit(project, "STATE_UPDATED", details={"change": "conventions_learned", "lines": len(lines)})
    return lines


def rules(text) -> list:
    """The list items of the file: a person's own first, since they win, then the measured ones."""
    text = TAGS.sub("", INVISIBLE.sub("", text))
    learned = text[text.index(START):text.index(END)] if START in text and END in text[text.index(START):] else ""

    def items(part):
        return [" ".join(m.group(1).split()) for m in re.finditer(r"^\s*[-*] (.+)$", part, re.M)]
    return items(text.replace(learned, "") if learned else text) + items(learned)


def hook_lines(project, loader) -> list:
    """The conventions for a code change, once per session (again after the file changed)."""
    path = project.state_dir / CONVENTIONS_FILE
    if not path.is_file():
        return []
    try:
        stat, found = path.stat(), rules(path_of(project).read_text(encoding="utf-8", errors="replace"))
    except OSError:
        return []
    key = f".agylite/{CONVENTIONS_FILE}"
    if not found or loader.cached(key, stat=stat, sections=["all"]):
        return []
    out = ["How this project is written (.agylite/conventions.md); match it unless the task says otherwise:"]
    for n, rule in enumerate(found):
        if len("\n".join(out)) + len(rule) + 3 > SEND_CHARS:
            out.append(f"- {len(found) - n} more in {path}")
            break
        out.append(f"- {rule}")
    loader.record(key, level="L1", stat=stat, sections=["all"])
    return out
