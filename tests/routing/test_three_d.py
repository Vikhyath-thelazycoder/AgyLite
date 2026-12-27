"""3D-3 (doc 27 §6, D-065): 3D web requests lead with the 3D guide, a new 3D page also loads Taste, look-alikes stay out."""
import os
import re
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
sys.path.insert(0, ROOT_DIR)

from tests.context.fixtures import make_project  # noqa: E402
from agylite.bundle import build as bundle_build  # noqa: E402
from agylite.context import levels, prompt_hook  # noqa: E402
from agylite.context.budget import load_budgets  # noqa: E402
from agylite.context.loader import ContextLoader  # noqa: E402
from agylite.project.identity import detect  # noqa: E402
from agylite.routing import ProjectFacts, Router  # noqa: E402

STAGING = Path(ROOT_DIR, ".staging", "upstream")
THREE_D = "design/three-d"

NEW_PAGES = [   # Taste leads the page, the guide the scene
    "build a 3d website with three.js",
    "create a 3D portfolio site",
    "build a landing page with a 3d globe",
    "I want a website where a 3D car rotates as you scroll",
    "website with 3d animations and three js",
]
SCENES = [   # the guide alone
    "add a water shader with caustics and fresnel to my landing page",
    "add particles and shadow mapping to the r3f scene",
    "make an immersive webgl hero with bloom and volumetric fog",
    "make a 3d product viewer",
    "fix the three.js scene, shadows are flickering",
    "the 3d scene is slow on phones",
    "add a 3D model of the shoe to the product page",
    "make the page 3d",
    "add bloom to the scene",
    "The 3D orchard at the top of our page is very slow and makes laptops loud. Make it fast, but it has to look the same as it does now.",
    "our 3d bottle is laggy",
    "the 3D bridge on my homepage flickers, fix it",
]
LOOK_ALIKES = [
    "3D printing shop website",
    "3D video in Remotion",
    "CSS 3D card flip",
    "bloom filter in Python",
    "water bill page",
    "add 3D Secure to the checkout page",
    "landing page for our 3D game studio",
    "landing page for a 3D artist",
    "sell 3D models on our website",
    "make a poster of a water scene",
    "add a 3d tilt effect to product cards",
    "render a 3d bar chart in the report",
    "add shadows to the cards",
    "the 3D printing section on our page is slow",
    "fix the 3D chart on our page",
    "add the 3D artists on our site to the team list",
    "set the scene for our story",
    "add three.js to the list of technologies on the about page",
]


class TestThreeDRoutes(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.router = Router()

    def test_3d_work_leads_with_the_guide(self):
        for stage in ("new", "existing"):
            for request in NEW_PAGES + SCENES:
                with self.subTest(request, stage=stage):
                    route = self.router.route(request, project=ProjectFacts(stage=stage))
                    # either side of the Taste + guide pair may be the routed primary; the hook test covers what loads
                    leads = (THREE_D, "design/design-direction") if request in NEW_PAGES else (THREE_D,)
                    self.assertIn(route["whole_skills"][0], leads)
                    self.assertFalse(route["unsure"])
                    self.assertEqual("three-d-page" in route["rules"], request in NEW_PAGES)
                    self.assertEqual(route["browser"], "required")

    def test_look_alikes_stay_out(self):
        for stage in ("new", "existing"):
            for request in LOOK_ALIKES:
                with self.subTest(request, stage=stage):
                    route = self.router.route(request, project=ProjectFacts(stage=stage))
                    self.assertFalse({"three-d", "three-d-page"} & set(route["rules"]))
                    self.assertTrue(route["unsure"] or THREE_D not in [c["id"] for c in route["capabilities"]])


@unittest.skipUnless(STAGING.is_dir(), "staged upstreams needed")
class TestThreeDSkills(unittest.TestCase):
    def test_the_hook_sends_the_guide_and_the_named_skills_load(self):
        """On a bundle built from this checkout: what the agent really gets."""
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp) / "home"
            with mock.patch.dict(os.environ, {"AGYLITE_HOME": str(home)}):
                project = detect(make_project(Path(tmp)), home=home)
                bundle_build.build(home, STAGING)
                budgets = load_budgets()
                for request in NEW_PAGES:
                    page = prompt_hook.compose(request, project, budgets)
                    self.assertEqual(sorted(page["skills"]), ["agylite/design-three-d", "taste/design-taste-frontend"])
                    self.assertIn("where they disagree follow taste/design-taste-frontend", page["text"])
                    self.assertIn("frame time is measured", page["text"])
                scene = prompt_hook.compose(SCENES[4], project, budgets)
                self.assertEqual((scene["skills"], scene["reads"]), (["agylite/design-three-d"], []))
                self.assertIn("# 3D on the web", scene["text"])
                self.assertIn(str(Path(ROOT_DIR, "capabilities", "design", "three-d")), scene["text"])
                loader = ContextLoader(project, None, home / "bundles" / "current")
                taste = levels.find_skill(loader, "taste/design-taste-frontend")
                self.assertIn("agylite/design-three-d", loader.source(taste).read_text(encoding="utf-8"))
                guide = Path(ROOT_DIR, "capabilities", "design", "three-d", "GUIDE.md").read_text(encoding="utf-8")
                for name in set(re.findall(r"`(threejs/threejs-[\w-]+)`", guide)):
                    self.assertIsNotNone(levels.find_skill(loader, name), name)


if __name__ == "__main__":
    unittest.main()
