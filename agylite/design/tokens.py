"""Design-token checks (P14, spec §27 inspectable anti-slop criteria, A-1: local tests instead of screenshot review).

Scans the project's style sources (CSS/SCSS/LESS, JS/TS theme and component files, Tailwind config) for literal colors,
corner radii and font families, and checks them against limits (config/design.yaml). A design that keeps to one
accent, one grey family, a small radius scale and few font families reads as intentional; drift shows up as counts.
The owner's UI rules (D-067) are checked here too: four font sizes, the 8px grid, a glass layer and ambient light.
Results are PASS / WARN / FAIL with the values found and where, so they can be recorded as evidence.
"""
import colorsys
import os
import re
from pathlib import Path

import yaml

from ..codebase.structural import SKIP_DIRS
from ..paths import repo_root

STYLE_EXT = {".css", ".scss", ".sass", ".less", ".ts", ".tsx", ".js", ".jsx", ".vue", ".svelte", ".html", ".mjs"}
MAX_FILES = 5000
MAX_BYTES = 256 * 1024
HEX = re.compile(r"(?<![\w&])#([0-9a-fA-F]{6}|[0-9a-fA-F]{3})\b")
RGB = re.compile(r"rgba?\(\s*(\d{1,3})[\s,]+(\d{1,3})[\s,]+(\d{1,3})")
RADIUS = re.compile(r"(?:border-radius|borderRadius|rounded)\s*[:=]\s*['\"]?([0-9.]+(?:px|rem|em|%)?)")
FONT = re.compile(r"(?:font-family|fontFamily)\s*[:=]\s*['\"\[]?\s*['\"]?([A-Za-z][\w \-]+)")
FONT_SIZE = re.compile(r"(?<![\w-])(?:font-size|fontSize)\s*:\s*['\"`]?((?:clamp|min|max|calc)\([^;{}\n]*\)|[^;,{}\n\"'`]+)")
FONT_SHORT = re.compile(r"(?<![\w-])font\s*:[^;{}\n]*?(?<![\w.])([\d.]+(?:px|rem)|var\(--[\w-]+\))(?=\s*/|\s)")
VAR_DEF = re.compile(r"(--[\w-]+)\s*:\s*([^;{}\n]+)")
VAR_REF = re.compile(r"var\(\s*(--[\w-]+)")
# shortcut: one nested level, so sizes set only inside a media query are not counted; the page itself is Taste inspect's job
MEDIA = re.compile(r"@(?:media|container)[^{]*\{(?:[^{}]*\{[^{}]*\})*[^{}]*\}")
SPACING = re.compile(r"(?<![\w-])(?:--(?!letter|word)[\w-]*(?:space|spacing|gap|pad)[\w-]*|(?:padding|margin)(?:-[a-z-]+|[A-Z]\w*)?"
                     r"|(?:row-|column-)?gap|rowGap|columnGap)\s*:\s*['\"`]?([^;,{}\n\"'`]+)")
LENGTH = re.compile(r"(?<![\w.#-])-?(\d*\.?\d+)(px|rem)?(?![\w.%])")
TW_SIZE = re.compile(r"(?<![\w:/-])text-(xs|sm|base|lg|[2-9]?xl|\[[\d.]+(?:px|rem)\])(?![\w-])")   # `md:text-…` is the same role, wider
TW_SPACE = re.compile(r"(?<![\w/-])-?(?:[pm][trblxyse]?|gap(?:-[xy])?|space-[xy])-(\d+(?:\.5)?|\[[\d.]+(?:px|rem)\])(?![\w.-])")
TW_PX = {"xs": 12, "sm": 14, "base": 16, "lg": 18, "xl": 20, "2xl": 24, "3xl": 30, "4xl": 36, "5xl": 48, "6xl": 60,
         "7xl": 72, "8xl": 96, "9xl": 128}
GLASS = re.compile(r"backdrop-filter\s*:\s*(?!none)|backdropFilter\s*:|\bbackdrop-blur|glassEffect")
AMBIENT = re.compile(r"radial-gradient\(|\bbg-radial\b|(?<!backdrop-)\bfilter\s*:\s*['\"]?blur\(|(?<!backdrop-)\bblur-[23]xl\b")
GENERIC_FONTS = {"sans-serif", "serif", "monospace", "system-ui", "inherit", "ui-sans-serif", "ui-monospace",
                 "ui-serif", "cursive", "initial", "var"}


def load_limits(root: Path | None = None) -> dict:
    with open((root or repo_root()) / "config" / "design.yaml", encoding="utf-8") as f:
        return (yaml.safe_load(f) or {})["limits"]


def ui_rules(root: Path | None = None) -> str:
    """The owner's UI rules in one line (D-067), for the prompt hook and the drawn sheet."""
    with open((root or repo_root()) / "config" / "design.yaml", encoding="utf-8") as f:
        return (yaml.safe_load(f) or {})["ui_rules"]


def _rgb_hex(h: str):
    h = h if len(h) == 6 else "".join(c * 2 for c in h)
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def classify_color(rgb, limits) -> str:
    r, g, b = (c / 255 for c in rgb)
    hue, light, sat = colorsys.rgb_to_hls(r, g, b)
    if light <= 0.06 or light >= 0.96:
        return "neutral-extreme"   # near black / near white: not counted
    if sat < limits["grey_max_saturation"]:
        return "grey"
    return "accent"


def _hue_bucket(rgb, size) -> int:
    h, _l, _s = colorsys.rgb_to_hls(*(c / 255 for c in rgb))
    return int(h * 360 // size)


def _files(root: Path):
    n = 0
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS and not d.startswith("."))
        for name in sorted(filenames):
            p = Path(dirpath) / name
            if p.suffix.lower() in STYLE_EXT or name.startswith("tailwind.config"):
                if "test" in name or "spec" in name or p.is_symlink():
                    continue
                yield p
                n += 1
                if n >= MAX_FILES:
                    return


def _px(value: str) -> float | None:
    """`16px`, `1rem` or a bare number (React Native, Tailwind brackets) in px; None for anything relative."""
    m = LENGTH.fullmatch(value.strip().strip("[]"))
    return float(m.group(1)) * (16 if m.group(2) == "rem" else 1) if m else None


def _on_grid(px: float) -> bool:
    return px <= 1 or px == 4 or px % 8 == 0   # 1px is the screen-reader-only helper, 4px the half step in a component


def _ui_rules(texts: dict, found: dict):
    """The values the owner's UI rules are measured on. A size token counts once however often a media query changes it."""
    tokens = {}
    for text in texts.values():
        for name, value in VAR_DEF.findall(text):
            tokens.setdefault(name, value.strip())
    tailwind = any("tailwind" in t for t in texts.values())

    def size(raw):
        for _ in range(5):   # a token may name another token
            ref = VAR_REF.match(raw)
            if not ref:
                break
            raw = tokens.get(ref.group(1), "")
        px = _px(raw)
        return f"{px:g}px" if px else raw if raw.startswith(("clamp(", "min(", "max(", "calc(")) else None

    for rel, text in texts.items():
        base = MEDIA.sub(" ", text)
        sizes = [size(m.group(1).strip()) for rx in (FONT_SIZE, FONT_SHORT) for m in rx.finditer(base)]
        spaces = [_px(v) for m in SPACING.finditer(text) for v in m.group(1).split("(")[0].split()]
        if tailwind:
            sizes += [f"{TW_PX.get(v) or _px(v):g}px" for v in TW_SIZE.findall(text)]
            spaces += [_px(v) if v.startswith("[") else float(v) * 4 for v in TW_SPACE.findall(text)]
        for s in filter(None, sizes):
            found["sizes"].setdefault(s, set()).add(rel)
        for px in spaces:
            if px is not None:
                found["spacing"].setdefault(px, set()).add(rel)
        found["glass"] |= bool(GLASS.search(text))
        found["ambient"] |= bool(AMBIENT.search(text))


def scan(root: Path):
    found = {"colors": {}, "radii": {}, "fonts": {}, "sizes": {}, "spacing": {}, "glass": False, "ambient": False}
    texts = {}
    for p in _files(root):
        try:
            text = p.read_bytes()[:MAX_BYTES].decode("utf-8", errors="ignore")
        except OSError:
            continue
        rel = p.relative_to(root).as_posix()
        texts[rel] = text
        for m in HEX.finditer(text):
            found["colors"].setdefault(_rgb_hex(m.group(1)), set()).add(rel)
        for m in RGB.finditer(text):
            rgb = tuple(min(int(x), 255) for x in m.groups())
            found["colors"].setdefault(rgb, set()).add(rel)
        for m in RADIUS.finditer(text):
            v = m.group(1)
            if v not in ("0", "0px"):
                found["radii"].setdefault(v, set()).add(rel)
        for m in FONT.finditer(text):
            fam = m.group(1).strip().strip("'\"").lower()
            if fam and fam.split()[0] not in GENERIC_FONTS and not fam.startswith("var"):
                found["fonts"].setdefault(fam, set()).add(rel)
    _ui_rules(texts, found)
    return found


def design_md_overrides(root: Path) -> dict:
    """`design_check_overrides` from DESIGN.md front matter (MP4 §2.3): integer limits an approved design needs."""
    path = Path(root) / "DESIGN.md"
    text = path.read_text(encoding="utf-8") if path.is_file() else ""
    if not text.startswith("---"):
        return {}
    try:
        fm = yaml.safe_load(text.split("---", 2)[1]) or {}
    except yaml.YAMLError:
        return {}
    raw = fm.get("design_check_overrides") or {}
    return {k: v for k, v in raw.items() if isinstance(v, int) and not isinstance(v, bool)} if isinstance(raw, dict) else {}


def check(root: Path, limits=None) -> dict:
    limits = dict(limits or load_limits())
    applied = {k: v for k, v in design_md_overrides(root).items() if k in limits and v > limits[k]}   # raise only
    limits.update(applied)
    found = scan(root)
    accents, greys = {}, {}
    for rgb, where in found["colors"].items():
        kind = classify_color(rgb, limits)
        if kind == "accent":
            accents.setdefault(_hue_bucket(rgb, limits["hue_bucket_degrees"]), []).append(("#%02x%02x%02x" % rgb, where))
        elif kind == "grey":   # pure neutrals (no tint) fit any family; tinted greys define the families
            tinted = colorsys.rgb_to_hls(*(c / 255 for c in rgb))[2] > 0.02
            key = _hue_bucket(rgb, limits["hue_bucket_degrees"]) if tinted else None
            greys.setdefault(key, []).append("#%02x%02x%02x" % rgb)

    def result(name, count, limit, values, why, strict=False):
        status = "PASS" if count <= limit else ("WARN" if count <= limit * 2 and not strict else "FAIL")
        return {"check": name, "status": status, "count": count, "limit": limit, "values": values[:12], "why": why}

    checks = [
        result("accent hues", len(accents), limits["accent_hues"],
               [v[0][0] for v in accents.values()], "One deliberate accent (two at most) reads as a brand, not a palette"),
        result("grey families", len([k for k in greys if k is not None]) or (1 if greys else 0), limits["grey_families"],
               [v[0] for v in greys.values()], "Mixing cool and warm greys reads as unintentional"),
        result("corner radii", len(found["radii"]), limits["radius_values"], sorted(found["radii"]),
               "Radii should come from a small scale"),
        result("font families", len(found["fonts"]), limits["font_families"], sorted(found["fonts"]),
               "Display + body (+ mono) is enough"),
    ]
    if found["sizes"] or found["spacing"]:   # the owner's UI rules need a UI: scripts alone set neither
        off_grid = sorted(px for px in found["spacing"] if not _on_grid(px))
        checks += [
            result("font sizes", len(found["sizes"]), limits["type_sizes"], sorted(found["sizes"]),
                   "Four sizes in the whole app: display, heading, body, small", strict=True),
            result("off-grid spacing", len(off_grid), limits["off_grid_spacing"],
                   [f"{px:g}px in {min(found['spacing'][px])}" for px in off_grid],
                   "Paddings, margins and gaps are 4px or a multiple of 8px", strict=True),
            result("missing glass", int(not found["glass"]), limits["missing_glass"], [],
                   "Panels float as layered glass (`agylite design rules` has the CSS)", strict=True),
            result("missing ambient", int(not found["ambient"]), limits["missing_ambient_light"], [],
                   "Soft light sits behind the whole page (`agylite design rules` has the CSS)", strict=True),
        ]
    status = "FAIL" if any(c["status"] == "FAIL" for c in checks) else (
        "WARN" if any(c["status"] == "WARN" for c in checks) else "PASS")
    return {"status": status, "checks": checks, "design_md": (root / "DESIGN.md").is_file(),
            "colors_found": len(found["colors"]), "overrides": applied}
