"""`agylite skills list`: the installed skills by area, led by the skill the router would pick."""
import contextlib
import io
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
sys.path.insert(0, ROOT_DIR)

from agylite.cli import main  # noqa: E402
from agylite.context import levels  # noqa: E402
from agylite.registry.loader import load_cards  # noqa: E402
from tests.context.fixtures import make_bundle  # noqa: E402


class TestSkillsList(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.bundle = make_bundle(Path(tmp.name))

    def run_list(self, *argv, bundle=True):
        out, err = io.StringIO(), io.StringIO()
        with mock.patch("agylite.paths.current_bundle", return_value=self.bundle if bundle else None), \
                contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = main(["skills", *argv])
        return code, out.getvalue(), err.getvalue()

    def test_every_capability_is_listed_once(self):
        code, out, err = self.run_list("list", "--json")
        self.assertEqual(code, 0, err)
        ids = [c["id"] for a in json.loads(out) for c in a["capabilities"]]
        self.assertEqual(sorted(ids), sorted(load_cards()))

    def test_overview_names_the_lead_and_the_gaps(self):
        code, out, _ = self.run_list("list")
        self.assertEqual(code, 0)
        self.assertRegex(out, r"security +alpha/hardening  \+1 more")
        self.assertRegex(out, r"backend +no skill; 1 guide file")
        self.assertRegex(out, r"code-search +no skill; an Agylite command does it")

    def test_one_area_or_capability_in_detail(self):
        code, out, _ = self.run_list("list", "Codebase")
        self.assertIn("* beta/impact: impact guidance", out)
        self.assertNotIn("alpha/", out)
        self.assertEqual(self.run_list("list", "engineering/backend")[1], self.run_list("list", "backend")[1])

    def test_a_skill_that_never_leads_says_so(self):
        with mock.patch.object(levels, "route_excluded", return_value=["files/alpha/skills/security-review/SKILL.md"]):
            self.assertIn("- alpha/security-review (only when asked for by name)", self.run_list("list", "engineering")[1])

    def test_errors(self):
        code, _, err = self.run_list("list", "cooking")
        self.assertEqual(code, 2)
        self.assertIn("areas: engineering, codebase", err)
        self.assertEqual(self.run_list("list", bundle=False)[0], 1)
        self.assertEqual(self.run_list("search")[0], 2)


if __name__ == "__main__":
    unittest.main()
