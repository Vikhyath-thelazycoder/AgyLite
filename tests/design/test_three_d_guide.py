"""3D-2 (D-065): the 3D guide stays small, its links resolve and all 18 techniques have a full recipe. The code samples
run in a real browser with `node tools/three-d/check-samples.mjs`, which needs three.js from npm, so not in this suite."""
import re
import unittest
from pathlib import Path

from agylite.bundle.transforms import rewrites
from agylite.context.sections import est_tokens

BASE = Path(__file__).resolve().parents[2] / "capabilities" / "design" / "three-d"


class ThreeDGuide(unittest.TestCase):
    def setUp(self):
        self.guide = (BASE / "GUIDE.md").read_text(encoding="utf-8")
        self.recipes = {p.name: p.read_text(encoding="utf-8") for p in (BASE / "references").glob("*.md")}

    def test_guide_fits_the_skill_budget(self):
        self.assertLessEqual(est_tokens(len(self.guide.encode("utf-8"))), 2500)

    def test_the_gaps_of_the_paid_3d_round_stay_closed(self):
        """R1-2 (2026-12-27), W1-W3: hung browser checks, a bad reflection or hull, a "from" price that was not the lowest."""
        for needed in ("30-second limit", "the reflection is dimmer than its source", '"from" price is the lowest'):
            self.assertIn(needed, self.guide)
        self.assertIn("Do not add `--virtual-time-budget`", self.recipes["performance-and-fallback.md"])
        repair = self.recipes["performance-and-fallback.md"].split("Two checks end every speed repair")[1]      # W4, W5
        for needed in ("Math.min(devicePixelRatio, 2)", "Repeated shapes have few segments"):
            self.assertIn(needed, repair)

    def test_every_recipe_file_is_linked_and_exists(self):
        self.assertEqual({Path(x).name for x in re.findall(r"\]\((references/[^)]+)\)", self.guide)}, set(self.recipes))

    def test_all_18_techniques_have_a_recipe(self):
        numbers = set()
        for head in re.findall(r"^## (\d[^.]*(?:, [^.]*)*)\. ", "\n".join(self.recipes.values()), re.M):
            numbers |= {int(n) for n in re.findall(r"\d+", head)}
        self.assertEqual(numbers, set(range(1, 19)))

    def test_each_recipe_has_code_cost_a_cheaper_version_and_the_usual_mistake(self):
        for name, text in self.recipes.items():
            for part in re.split(r"^(?=## \d)", text, flags=re.M)[1:]:
                for needed in ("```js", "**Cost:**", "Cheaper", "Usual mistake"):
                    if (part[:6], needed) != ("## 11.", "Cheaper"):      # instancing is itself the cheaper version
                        self.assertIn(needed, part, f"{name}: {part[:40]}")

    def test_named_three_js_skills_are_bundled(self):
        bundled = {path.split("/")[1] for repo, path in rewrites.REWRITES if repo == "threejs"}
        named = set(re.findall(r"threejs-[a-z-]+", self.guide + "".join(self.recipes.values())))
        self.assertLessEqual(named, bundled)


if __name__ == "__main__":
    unittest.main()
