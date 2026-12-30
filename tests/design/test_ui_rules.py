"""D-067: the owner's UI rules (four font sizes, 8px grid, glass, ambient light) fail `agylite design check`, reach every
design route, and their own recipe passes them."""
import os
import re
import sys
import tempfile
import unittest
from pathlib import Path

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
sys.path.insert(0, ROOT_DIR)

from agylite.bundle.transforms import split  # noqa: E402
from agylite.context.budget import load_budgets  # noqa: E402
from agylite.context.prompt_hook import compose  # noqa: E402
from agylite.design import tokens  # noqa: E402
from agylite.project.identity import detect  # noqa: E402

RECIPE = Path(ROOT_DIR) / "skills/agylite-design/references/ui-rules.md"
LIGHT = ".g{backdrop-filter:blur(24px)} body::before{background:radial-gradient(red,transparent)}"
NAMES = ("font sizes", "off-grid spacing", "missing glass", "missing ambient")


class TestUiRules(unittest.TestCase):
    def check(self, **files):
        with tempfile.TemporaryDirectory() as tmp:
            for name, text in files.items():
                (Path(tmp) / name.replace("__", ".")).write_text(text, encoding="utf-8")
            return {c["check"]: c for c in tokens.check(Path(tmp))["checks"]}

    def status(self, **files):
        found = self.check(**files)
        return tuple(found[n]["status"] if n in found else None for n in NAMES)

    def test_each_rule_fails_on_its_own(self):
        four = "".join(f".t{s}{{font-size:{s}px}}" for s in (14, 16, 24, 48))
        self.assertEqual(self.status(a__css=four + ".p{padding:8px 1.5rem;gap:4px;margin:0 auto -16px}" + LIGHT), ("PASS",) * 4)
        self.assertEqual(self.status(a__css=four + ".x{font-size:18px}" + LIGHT)[0], "FAIL")
        self.assertEqual(self.check(a__css=".p{padding:8px 13px}" + LIGHT)["off-grid spacing"]["values"], ["13px in a.css"])
        self.assertEqual(self.status(a__css=".p{padding:8px}"), ("PASS", "PASS", "FAIL", "FAIL"))
        self.assertEqual(self.status(a__css=".p{padding:8px;backdrop-filter:blur(8px)}")[2:], ("PASS", "FAIL"))   # no light

    def test_a_token_is_one_size_and_media_queries_add_none(self):
        css = (":root{--d:72px;--b:1rem} @media (max-width:600px){:root{--d:40px} h1{font-size:33px}}"
               "h1{font-size:var(--d)} p{font:400 var(--b)/1.5 Inter} li{font-size:16px} em{font-size:inherit}")
        self.assertEqual(self.check(a__css=css)["font sizes"]["values"], ["16px", "72px"])

    def test_tailwind_and_react_native_values_are_read(self):
        tw = self.check(a__css='@import "tailwindcss";', b__tsx='<h1 className="text-5xl md:text-7xl p-3 gap-4 -mt-[10px]">')
        self.assertEqual(tw["font sizes"]["values"], ["48px"])
        self.assertEqual(tw["off-grid spacing"]["values"], ["10px in b.tsx", "12px in b.tsx"])
        rn = self.check(a__tsx="const s = { title: { fontSize: 17, paddingTop: 12, margin: 8 } }")
        self.assertEqual((rn["font sizes"]["values"], rn["off-grid spacing"]["values"]), (["17px"], ["12px in a.tsx"]))

    def test_scripts_without_a_ui_are_not_judged(self):
        self.assertEqual(self.status(a__js="export const port = 3000;"), (None,) * 4)

    def test_design_md_can_allow_an_exception(self):
        md = "---\ndesign_check_overrides: {type_sizes: 5, off_grid_spacing: 1, missing_glass: 1, missing_ambient_light: 1}\n---\n"
        css = "".join(f".t{s}{{font-size:{s}px}}" for s in (12, 14, 16, 24, 48)) + ".p{gap:12px}"
        self.assertEqual(self.status(a__css=css), ("FAIL",) * 4)
        self.assertEqual(self.status(a__css=css, DESIGN__md=md), ("PASS",) * 4)

    def test_the_recipe_passes_its_own_rules(self):
        css = "\n".join(re.findall(r"```css\n(.*?)```", RECIPE.read_text(encoding="utf-8"), re.S))
        use = "h1{font-size:var(--text-display)} h2{font-size:var(--text-heading)} p{font-size:var(--text-body)}"
        self.assertEqual(self.status(a__css=css + use + "small{font-size:var(--text-small)}"), ("PASS",) * 4)

    def test_every_design_route_gets_the_rules(self):
        core = (split.CORES / "taste.md").read_text(encoding="utf-8")
        for rule in ("8px grid", "Four font sizes", "Layered glass", "Ambient light", "Hierarchy"):
            self.assertIn(rule, core)
        self.assertNotIn("five sizes", core)
        out = compose("Add a design system with tokens", detect(Path(ROOT_DIR)), load_budgets())["text"]
        self.assertIn(tokens.ui_rules(), out)
        out = compose("fix the login bug in the api", detect(Path(ROOT_DIR)), load_budgets())["text"]
        self.assertNotIn(tokens.ui_rules(), out)


if __name__ == "__main__":
    unittest.main()
