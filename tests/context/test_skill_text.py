"""O57-6: how much skill text one prompt costs (hook + files the agent is told to read), held to config/budgets.yaml."""
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
sys.path.insert(0, ROOT_DIR)

from tests.context.fixtures import make_bundle, make_project  # noqa: E402
from agylite.bundle import build as bundle_build  # noqa: E402
from agylite.context import prompt_hook  # noqa: E402
from agylite.context.budget import load_budgets  # noqa: E402
from agylite.project.identity import detect  # noqa: E402
from agylite.yamlcache import safe_load  # noqa: E402

STAGING = Path(ROOT_DIR, ".staging", "upstream")


class TestSkillText(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name) / "home"
        self.project = detect(make_project(Path(tmp.name)), home=self.home)
        self.budgets = load_budgets()
        env = mock.patch.dict(os.environ, {"AGYLITE_HOME": str(self.home)})
        env.start()
        self.addCleanup(env.stop)

    def test_named_files_and_the_largest_offer_count(self):
        bundle = make_bundle(self.home)
        out = prompt_hook.compose("Fix the payment webhook security.", self.project, self.budgets)
        skill = bundle / "files/alpha/skills/security-review/SKILL.md"
        self.assertEqual([Path(p).resolve() for p in out["reads"]], [skill.resolve()])   # too big to ride in the hook
        self.assertIn(out["reads"][0], out["text"])
        self.assertEqual(prompt_hook.skill_text_bytes(out), len(out["text"].encode()) + skill.stat().st_size)
        small = bundle / "files/beta/skills/impact/SKILL.md"
        menu = {"text": "menu\n", "skills": [], "reads": [], "one_of": [str(small), str(skill)]}
        self.assertEqual(prompt_hook.skill_text_bytes(menu), 5 + skill.stat().st_size)
        self.assertEqual(prompt_hook.skill_text_bytes(None), 0)

    def over(self):
        rows = []
        for sc in safe_load(Path(ROOT_DIR, "tests/routing/scenarios.yaml").read_text(encoding="utf-8"))["scenarios"]:
            out = prompt_hook.compose(sc["request"], self.project, self.budgets)
            if out is None:
                continue
            tokens, ceiling = prompt_hook.skill_text_bytes(out) // 4, prompt_hook.skill_text_ceiling(out, self.budgets)
            if tokens > ceiling:
                rows.append(f"{sc['id']}: {tokens} > {ceiling} ({', '.join(out['skills']) or 'menu'})")
        return rows

    @unittest.skipUnless(STAGING.is_dir(), "staged upstreams needed")
    def test_no_scenario_costs_more_than_its_ceiling(self):
        """Measured on a bundle built from this checkout, not on the installed one (which may be an older release)."""
        bundle_build.build(self.home, STAGING)
        self.assertEqual(self.over(), [], "skill text grew: shrink it, or raise its ceiling with a reason")
        bundle = (self.home / "bundles" / "current").resolve()
        skill = bundle / next(p for p in json.loads((bundle / "index.json").read_text(encoding="utf-8"))["files"]
                              if p.endswith("addy/skills/security-and-hardening/SKILL.md"))
        skill.write_text(skill.read_text(encoding="utf-8") + "more words " * 100, encoding="utf-8")
        self.assertTrue(any("security-and-hardening" in row for row in self.over()), "a grown skill must be reported")


if __name__ == "__main__":
    unittest.main()
