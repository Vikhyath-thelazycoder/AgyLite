"""O56-2 and O56-3: the testing cap in L0, the fresh review of visible work and the vague follow-up."""
import os
import sys
import unittest

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
sys.path.insert(0, ROOT_DIR)

from tests.context.test_budgets import Env  # noqa: E402
from agylite.context import levels  # noqa: E402
from agylite.context.prompt_hook import FRESH, VAGUE, review_lines  # noqa: E402
from agylite.routing import ProjectFacts, Router  # noqa: E402


class TestReviewRounds(unittest.TestCase):
    def lines(self, text, host="claude-code"):
        return "\n".join(review_lines(Router().route(text, project=ProjectFacts(stage="existing")), host))

    def test_visible_work_gets_one_fresh_review_capped_at_two_rounds(self):
        self.assertIn("two rounds at most", FRESH)
        for text in ("Build a landing page for the bakery", "Rewrite the README"):
            self.assertIn("one fresh subagent (`Agent`)", self.lines(text), text)
            self.assertNotIn("fresh subagent", self.lines(text, "cursor"), text)   # no subagent tool there

    def test_small_edits_diagrams_and_code_get_none(self):
        for text in ("Change the button colour to blue", "Fix the typo in the README", "Draw a diagram of the login flow",
                     "Fix the login bug", "Refactor the payment module"):
            self.assertNotIn("fresh subagent", self.lines(text), text)

    def test_a_vague_follow_up_names_its_changes_first(self):
        for text in ("make it better", "polish it", "do another round"):
            self.assertIn(VAGUE, self.lines(text), text)
        for text in ("Make the search faster", "Improve the spacing in the table", "is it better now?"):
            self.assertNotIn(VAGUE, self.lines(text), text)


class TestTestingCap(Env):
    def test_every_host_gets_the_cap_and_only_unhooked_hosts_the_habits(self):
        for host, habits in (("claude-code", False), ("cli", True)):
            text = levels.bootstrap(project=self.project, session_id="s", host=host, bundle_dir=self.bundle,
                                    budgets=self.budgets)["text"]
            self.assertIn("`--all` once at the end; more only for security, data or release work", text)
            self.assertEqual("habits: say which skill" in text, habits, host)


if __name__ == "__main__":
    unittest.main()
