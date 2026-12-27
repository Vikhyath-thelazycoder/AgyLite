"""MP1 F15 (D-048): the UserPromptSubmit hook routes every prompt, injects the route within budget, stays silent when
it should, never fails, and never records the prompt text."""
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

from tests.context.fixtures import make_project  # noqa: E402
from agylite.cli import main  # noqa: E402

PROMPT = "Add Stripe checkout to the pricing page"


class TestPromptHook(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        base = Path(self.tmp.name)
        self.home = base / "home"
        self.root = make_project(base)
        self.env = mock.patch.dict(os.environ, {"AGYLITE_HOME": str(self.home)})
        self.env.start()

    def tearDown(self):
        self.env.stop()
        self.tmp.cleanup()

    def hook(self, stdin, session="s-hook"):
        if isinstance(stdin, dict):
            stdin = json.dumps({"session_id": session, "cwd": str(self.root), "hook_event_name": "UserPromptSubmit",
                                **stdin})
        out = io.StringIO()
        with contextlib.redirect_stdout(out), mock.patch("sys.stdin", io.StringIO(stdin)):
            code = main(["hook", "prompt", "--host", "claude-code"])
        return code, out.getvalue()

    def test_code_change_prompt_gets_route_load_line_and_cards_within_budget(self):
        code, out = self.hook({"prompt": PROMPT})
        self.assertEqual(code, 0)
        lines = out.splitlines()
        self.assertTrue(lines[0].startswith("Agylite route: "), out)
        self.assertIn("engineering/security", lines[0])
        # no bundle installed in this home: the load line falls back to the context command
        self.assertTrue(lines[1].startswith(f'Before the first edit, load the whole skill and follow it: '
                                            f'agylite context --request "{PROMPT}"'))
        self.assertIn("Done means: agylite verify passes", lines[2])
        self.assertIn("# engineering/", out)                     # at least one L1 card
        self.assertLessEqual(len(out.encode()) // 4, 800)

    def test_with_a_bundle_the_hook_carries_the_whole_primary_skill(self):
        """MP3/MP4 Tier 1: agents rarely ran `agylite skill load` (0 of 37, then 2 of 3), so the primary skill's text
        arrives with the prompt, whole; a second prompt in the session gets a marker instead of the text again."""
        from tests.context.fixtures import make_bundle
        make_bundle(self.home)
        _, out = self.hook({"prompt": PROMPT})
        self.assertIn("The whole skill alpha/hardening follows; follow it before the first edit.", out)
        self.assertIn("### files/alpha/skills/hardening/SKILL.md — hardening (skill alpha/hardening, whole)", out)
        self.assertIn("## Headers", out)
        self.assertIn("## Cookies", out)                         # never truncated
        self.assertNotIn("agylite skill load alpha/hardening", out)
        _, again = self.hook({"prompt": PROMPT})
        self.assertIn("[cached] files/alpha/skills/hardening/SKILL.md", again)
        self.assertNotIn("## Cookies", again)

    def with_cap(self, max_chars, pairs=None, prompt=PROMPT):
        """The hook output under `prompt_hook.max_chars` (and `skill_overlaps` replaced by `pairs` when given)."""
        from agylite.context.budget import load_budgets
        from tests.context.fixtures import make_bundle
        make_bundle(self.home)
        budgets = load_budgets()
        if max_chars is not None:
            budgets["prompt_hook"]["max_chars"] = max_chars
        with contextlib.ExitStack() as stack:
            if pairs is not None:
                stack.enter_context(mock.patch("agylite.context.levels.skill_overlaps", return_value=pairs))
            stack.enter_context(mock.patch("agylite.context.budget.load_budgets", return_value=budgets))
            return self.hook({"prompt": prompt})[1]

    def test_the_whole_hook_stays_under_the_char_cap(self):
        """C1-2 (Step 3 part 2): Claude Code saves hook output over ~10k chars to a file the agent may never open."""
        from agylite.context.budget import load_budgets
        cap = load_budgets()["prompt_hook"]["max_chars"]
        self.assertTrue(9000 <= cap <= 10000, cap)
        out = self.with_cap(None)
        self.assertIn("## Cookies", out)
        self.assertLessEqual(len(out), cap)

    def test_a_lead_skill_over_the_cap_becomes_one_read_of_its_file(self):
        out = self.with_cap(600)
        self.assertLessEqual(len(out), 600)
        self.assertRegex(out, r"Before the first edit, read the whole skill alpha/hardening and follow it: \S*"
                              r"files/alpha/skills/hardening/SKILL\.md")
        self.assertNotIn("## Cookies", out)
        again = self.with_cap(600)   # not sent, so not marked as already in context
        self.assertNotIn("[cached]", again)
        self.assertIn("read the whole skill alpha/hardening", again)

    def test_a_core_rides_in_the_hook_and_names_the_partner_that_does_not_fit(self):
        """O57-3 (D-059): a skill cut into a core arrives without frontmatter or file list; the hook says to open its
        sections, and a rule-scoped partner (Taste + Elaya) too big to join it is one Read."""
        from agylite.context import prompt_hook
        from tests.context import fixtures
        lead, also = "files/alpha/skills/hardening/SKILL.md", "files/beta/skills/test-security/SKILL.md"
        part = lead[:-3] + "-rules.md"
        caps = {**fixtures.CAPABILITIES, "engineering/security": [*fixtures.CAPABILITIES["engineering/security"], part]}
        with mock.patch.dict(fixtures.FILES, {part: "## Rules\n"}), mock.patch.object(fixtures, "CAPABILITIES", caps), \
                mock.patch.object(prompt_hook, "_scoped_pair", lambda pair, root=None: pair):
            out = self.with_cap(9000, [(lead, also)])
        self.assertIn("The core of the skill alpha/hardening follows", out)
        self.assertIn("not its SKILL.md", out)   # live run: Haiku opened the core a second time
        self.assertIn("(skill alpha/hardening, core)\n# hardening", out)
        self.assertIn("## Cookies", out)
        self.assertNotIn("Files of this skill", out)
        self.assertRegex(out, r"Also read the whole skill beta/test-security before the first edit .*" + also)
        self.assertLessEqual(len(out), 9000)

    def overlap(self, pairs, max_chars=20000):
        """The hook output with `skill_overlaps` replaced by `pairs`; fixture skills are ~6k chars each, so the pairing
        tests lift the cap."""
        return self.with_cap(max_chars, pairs)

    def test_overlapping_skill_of_another_upstream_loads_whole_with_a_lead(self):
        """Option 2 (owner 2026-10-22, D-050): one job, two upstreams → both skills whole, the lead named and first."""
        hard, other = "files/alpha/skills/hardening/SKILL.md", "files/beta/skills/test-security/SKILL.md"
        out = self.overlap([(hard, other)])
        self.assertIn("The whole skills alpha/hardening and beta/test-security follow (one job, two upstreams); "
                      "follow both before the first edit, and where they disagree follow alpha/hardening.", out)
        self.assertIn("## Cookies", out)
        self.assertIn("## Authz tests", out)                     # the partner, whole
        self.assertLess(out.index("(skill alpha/hardening, whole)"), out.index("(skill beta/test-security, whole)"))

    def test_routed_skill_on_the_also_side_still_puts_the_lead_first(self):
        hard, other = "files/alpha/skills/hardening/SKILL.md", "files/beta/skills/test-security/SKILL.md"
        out = self.overlap([(other, hard)])
        self.assertIn("where they disagree follow beta/test-security.", out)
        self.assertLess(out.index("(skill beta/test-security, whole)"), out.index("(skill alpha/hardening, whole)"))

    def test_a_partner_that_would_break_the_cap_is_left_out(self):
        pairs = [("files/alpha/skills/hardening/SKILL.md", "files/beta/skills/test-security/SKILL.md")]
        cap = len(self.overlap(pairs)) - 1   # the pair is one char over the cap
        self.tearDown(); self.setUp()   # a fresh home: nothing cached yet (setUp alone leaked the first AGYLITE_HOME)
        out = self.overlap(pairs, max_chars=cap)
        self.assertLessEqual(len(out), cap)
        self.assertIn("The whole skill alpha/hardening follows;", out)
        self.assertIn("## Cookies", out)
        self.assertNotIn("## Authz tests", out)

    def test_a_second_whole_skill_never_joins_the_hook(self):
        """C1-5 / C1-11: at most the lead and its overlap partner; a route's second whole skill (another domain) made
        the largest payloads as a 3rd skill."""
        from agylite.context import prompt_hook
        from agylite.routing import Router
        route = Router.route

        def two(self, *a, **k):
            r = route(self, *a, **k)
            r["whole_skills"] = [c["id"] for c in r["capabilities"]][:2]
            return r
        with mock.patch.object(Router, "route", two), \
                mock.patch.object(prompt_hook, "primary_skill_ids", wraps=prompt_hook.primary_skill_ids) as ids:
            out = self.with_cap(None)
        self.assertEqual(len(ids.call_args.args[1]), 1, ids.call_args)
        self.assertNotIn("Also load", out)
        self.assertNotIn("agylite skill load", out)

    def test_creative_routes_lift_ponytail_for_the_task(self):
        """C2-1 / C3-3 (Step 3 part 4, option A): youtube, media and diagram leads iterate; code work keeps Ponytail."""
        from agylite.context.prompt_hook import PONYTAIL_OFF
        for prompt in ("Write a YouTube script for my video about desk lamps", "Sequence diagram of the login flow",
                       "Make a 60 second launch video for our app"):
            _, out = self.hook({"prompt": prompt})
            self.assertEqual(out.splitlines()[1], PONYTAIL_OFF, (prompt, out[:300]))
        _, out = self.hook({"prompt": PROMPT})
        self.assertNotIn(PONYTAIL_OFF, out)

    def test_with_a_skill_no_cards_and_verify_only_for_code_changes(self):
        """C1-3 / C1-4 (Step 3 part 5): cards are overhead next to the skill; a diagram has nothing to verify."""
        out = self.with_cap(None)
        self.assertNotIn("# engineering/security — Security", out)
        self.assertIn("Done means: agylite verify passes", out)
        _, diagram = self.hook({"prompt": "Sequence diagram of the login flow"})
        self.assertNotIn("Done means: agylite verify", diagram)

    def test_with_a_skill_the_lead_capabilitys_finish_line_rides_along(self):
        """D-053: the cards are not sent next to a skill, so the lead capability's `verification_requirements` join
        the Done-means line; without a skill the cards carry them and the line stays as it was."""
        from agylite.registry import loader
        _, plain = self.hook({"prompt": PROMPT})   # no bundle yet: no skill, the cards follow
        self.assertIn("Done means: agylite verify passes (tests, types, lint, build).", plain.splitlines())
        out = self.with_cap(None)
        done = next(line for line in out.splitlines() if line.startswith("Done means: "))
        lead = out.splitlines()[0].split(" · ", 1)[1].split(",")[0].split(" ")[0]
        for requirement in loader.load_cards()[lead]["verification_requirements"]:
            self.assertIn(requirement, done)

    def test_a_rule_scoped_partners_capability_adds_its_finish_line(self):
        """Step 5 prep: Elaya rides next to Taste only on the landing-conversion rule and does another job, so
        design/landing-conversion's finish lines join the lead's; a one-job pair (no `rules`) adds nothing."""
        from types import SimpleNamespace
        from agylite.context import prompt_hook
        taste, elaya = "files/taste/skills/taste-skill/SKILL.md", "files/elaya/skills/landing-page-design/SKILL.md"
        router = SimpleNamespace(
            cfg={"rules": [{"id": "landing-conversion", "select": ["design/landing-conversion"]},
                           {"id": "ui-build", "select": ["design/design-direction"]}]},
            cards={"design/landing-conversion": {"verification_requirements": ["no invented prices"]},
                   "design/design-direction": {"verification_requirements": ["direction stated"]}})
        ids = ["design/design-direction", "design/landing-conversion"]
        for overlaps, want in (([{"lead": taste, "also": elaya, "rules": ["landing-conversion"]}], ["no invented prices"]),
                               ([{"lead": taste, "also": elaya}], [])):
            with mock.patch("agylite.context.levels._priorities", return_value={"skill_overlaps": overlaps}):
                got = prompt_hook._scoped_finish(router, {"pair_paths": (taste, elaya)}, ids, "design/design-direction")
            self.assertEqual(got, want)
        self.assertEqual(prompt_hook._scoped_finish(router, None, ids, "design/design-direction"), [])

    def test_a_rules_finish_line_rides_only_with_its_own_skill(self):
        """Paid ECC round 2026-12-27: the click-path skill was followed, but its state map never reached the answer."""
        from agylite.routing import rules
        cfg, own, line = rules.load_routing(), "files/alpha/skills/hardening/SKILL.md", "the threat list"
        for skill, want in ((own, True), ("files/beta/skills/test-security/SKILL.md", False)):
            changed = {**cfg, "rules": [{**r, "skill": skill, "finish": line} for r in cfg["rules"]]}
            with mock.patch("agylite.routing.router.load_routing", return_value=changed):
                lines = self.with_cap(None).splitlines()
            self.assertEqual(f"Your final answer must contain {line}." in lines, want, skill)

    def test_compose_is_the_hook_text_without_side_effects(self):
        """The token report measures the hook with compose(): same text, no events, no fired marker."""
        from agylite.context import prompt_hook
        from agylite.context.budget import load_budgets
        from agylite.project.identity import detect
        out = prompt_hook.compose(PROMPT, detect(self.root), load_budgets())
        self.assertFalse((self.home / "hosts" / "prompt-hook.json").exists())
        self.assertEqual(list(self.home.glob("projects/*/events/*.jsonl")), [])
        _, printed = self.hook({"prompt": PROMPT}, session=None)
        self.assertEqual(out["text"], printed)
        self.assertIsNone(prompt_hook.compose("hello there", detect(self.root), load_budgets()))

    def test_silent_cases(self):
        for stdin in ({"prompt": "Translate my grandmother's recipe into Italian"},   # unmatched
                      {"prompt": "yes"}, {"prompt": "go on please"}, {"prompt": "/help me with the review"},
                      {"prompt": "<task-notification>\n<task-id>b1</task-id>\n<status>completed</status>\n"
                                 "<summary>Fix the login bug in the payment webhook</summary>\n</task-notification>"},
                      "not json", "", {"no_prompt": 1}):
            with self.subTest(stdin):
                self.assertEqual(self.hook(stdin), (0, ""))

    def test_questions_and_approvals_are_not_work(self):
        """Step 5c: a question about the plan, or a question / acknowledgement no rule matches, injects nothing; a task
        phrased as a question and a new task after "okay" are still routed."""
        for prompt in ("Still, how many steps are remaining after step 5?",
                       "Is there any other steps missed? It should do backend, front end, security, SEO and everything",
                       "See, everything is good. So according to the current plan, how can you just implement this?",
                       "Okay, do all. Okay, like decision is all approved for you. And not checked also, please check it.",
                       "What does this function return when the list is empty?"):
            self.assertEqual(self.hook({"prompt": prompt}), (0, ""), prompt)
        for prompt in ("Can you fix the login bug in the payment webhook?", "Why is the login page slow?",
                       "Okay, now add a login page with Google auth", PROMPT):
            self.assertTrue(self.hook({"prompt": prompt})[1].startswith("Agylite route: "), prompt)

    def test_do_nothing_and_explain_are_not_work(self):
        """O56-1: an explicit "do not do anything" and a request to explain inject nothing; a review that must not edit,
        a mixed request and explanations that are a job of their own (a video, a diagram) still route."""
        for prompt in ("First tell me how this prompt helps in this project. Just don't do anything, just say me",
                       "Fix the login bug? No, don’t do anything yet, tell me the cause",
                       "Explain how the router works", "Can you explain how login works?",
                       "Can you say me what is in the implementation plan along with the next phase? Just say me."):
            self.assertEqual(self.hook({"prompt": prompt}), (0, ""), prompt)
        for prompt in ("Review the auth code, don't change anything", "Fix the login bug and don't do anything else",
                       "Explain why the login test fails and fix it", "Can you fix the login bug?",
                       "Explain this YouTube video https://youtu.be/xyz", "Explain the login flow with a sequence diagram"):
            self.assertTrue(self.hook({"prompt": prompt})[1].startswith("Agylite route: "), prompt)

    def test_unsure_work_gets_a_short_list_and_the_rest_nothing(self):
        """O57-2b (D-058): no rule matched → the agent chooses from at most 200 tokens, never a guessed skill; questions,
        chat and instructions about the run get nothing; a typo gets the small-change lines."""
        from tests.context.fixtures import make_bundle
        make_bundle(self.home)
        menu = [{"for": "add or change behaviour", "skill": "files/x/skills/a/SKILL.md"},
                {"for": "not in this bundle", "skill": "files/x/skills/none/SKILL.md"}]
        entry = {"path": menu[0]["skill"], "name": "a", "kind": "skill"}
        with mock.patch("agylite.context.loader.ContextLoader.bundle_entry",
                        lambda _self, path: entry if path == entry["path"] else None):
            from agylite.routing.rules import load_routing
            cfg = load_routing()
            cfg["unsure"]["menu"] = menu
            with mock.patch("agylite.routing.router.load_routing", return_value=cfg):
                for prompt in ("Can we make the notifications less annoying", "We need a new 404 page that matches the site",
                               "the search results come back in a strange order, sort out"):
                    out = self.hook({"prompt": prompt})[1]
                    self.assertTrue(out.startswith("Agylite route: no clear match, so you choose."), out)
                    self.assertIn("- add or change behaviour: x/skills/a/SKILL.md", out)
                    self.assertNotIn("not in this bundle", out)
                    self.assertIn("agylite verify --browser", out)
                    self.assertLessEqual(len(out.encode()) // 4, 200)
                for prompt in ("use the Sonnet model for the runs", "Looks good to me, nice work on the tests.",
                               "Why is the skill picked by names only? Just say me, okay? Don't do it, just say me.",
                               "start O57-2 then O57-2b And if any tests are there, use Sonnet or Haiku models"):
                    self.assertEqual(self.hook({"prompt": prompt}), (0, ""), prompt)
        self.assertIn("(small change)", self.hook({"prompt": "fix the typo on the settings page"})[1])

    def test_the_users_own_words_decide_not_the_paste_or_host_text(self):
        """O56-1: text the host adds never routes; a paste routes only when the user's words name no job."""
        paste = '<pasted_content id="a1">\nHarden authentication, rotate secrets, write security tests\n</pasted_content id="a1">'
        browser = "<browser_instruction># Browser\nDebug the site, take a screenshot of the page</browser_instruction>"

        def route(prompt):
            return self.hook({"prompt": prompt})[1].split("\n")[0]
        self.assertEqual(route(f"{browser}\n{paste}\nHow does this help? Just don't do anything"), "")
        self.assertEqual(route(browser), "")
        self.assertEqual(route(f"{browser}\nyes"), "")
        report = '<system-reminder id="8d">\nFix the slow orders page and review it\n</system-reminder id="8d">'
        notice = ("[SYSTEM NOTIFICATION - NOT USER INPUT]\nThis is an automated event.\n\n<task-notification>\n"
                  "<summary>Fix the login bug</summary>\n</task-notification>")
        self.assertEqual(route(f"{report}\n{notice}"), "")
        self.assertIn("REFACTOR", route(f"{notice}\nRefactor the parser module"))
        self.assertIn("REFACTOR", route(f"{paste}\nRefactor the parser module"))
        self.assertIn("SECURITY_CHANGE", route(paste))
        self.assertIn("SECURITY_CHANGE", route(f"{paste}\ndo this"))

    def test_a_small_change_gets_three_lines_and_no_skill(self):
        """G1 B: a typo is not sized like a feature: no skill, no cards, three lifecycle steps, no completion gate."""
        from agylite.routing import ProjectFacts, Router
        from tests.context.fixtures import make_bundle
        make_bundle(self.home)
        _, out = self.hook({"prompt": "Fix the typo in the login error message"})
        lines = out.splitlines()
        self.assertEqual(len(lines), 3, out)
        self.assertTrue(lines[0].endswith("(small change)") and lines[1].startswith("Small change (typo): "), out)
        self.assertEqual(lines[2], "Done means: agylite verify passes (tests, types, lint, build).")
        route = Router().route("Fix the typo in the login error message", project=ProjectFacts(stage="existing"))
        self.assertEqual([s["step"] for s in route["lifecycle"]], ["UNDERSTAND", "IMPLEMENT", "VERIFY"])
        self.assertNotIn("engineering/completion", [d["id"] for d in route["dependencies"]])
        for big in ("Fix the typo that crashes the checkout", "Fix the typo and also add a search feature",
                    "Add a comments section to the blog"):
            self.assertIsNone(Router().route(big, project=ProjectFacts(stage="existing"))["small_change"], big)

    def test_with_a_skill_the_agent_is_told_to_announce_it(self):
        """G1 D: one line after the skill line; nothing is added when no skill rides along."""
        from agylite.context.prompt_hook import ANNOUNCE
        self.assertNotIn(ANNOUNCE, self.hook({"prompt": PROMPT})[1])   # no bundle: the context command, no skill
        out = self.with_cap(None)
        self.assertEqual(out.splitlines()[2], ANNOUNCE, out[:400])
        self.assertIn(ANNOUNCE, self.with_cap(600))                     # named by path: still announced

    def test_off_switch(self):
        with mock.patch("agylite.context.prompt_hook.load_discipline", return_value={"prompt_hook": "off"}):
            self.assertEqual(self.hook({"prompt": PROMPT}), (0, ""))

    def test_internal_error_prints_nothing(self):
        with mock.patch("agylite.context.prompt_hook.build", side_effect=RuntimeError("boom")):
            self.assertEqual(self.hook({"prompt": PROMPT}), (0, ""))

    def test_second_call_in_the_same_session_marks_cards(self):
        _, first = self.hook({"prompt": PROMPT})
        _, second = self.hook({"prompt": PROMPT})
        self.assertIn("(card engineering/security already in context)", second)
        self.assertLess(len(second), len(first))
        _, other = self.hook({"prompt": PROMPT}, session="s-other")
        self.assertNotIn("already in context", other)

    def test_events_never_contain_the_prompt(self):
        self.hook({"prompt": PROMPT})
        self.hook({"prompt": "Translate my grandmother's recipe into Italian"})
        logs = list(self.home.rglob("events/*.jsonl"))
        self.assertTrue(logs)
        text = "".join(p.read_text(encoding="utf-8") for p in logs)
        self.assertIn("PROMPT_ROUTED", text)
        self.assertIn("ROUTE_UNMATCHED", text)
        self.assertNotIn("Stripe", text)
        self.assertNotIn("grandmother", text)
        self.assertTrue((self.home / "hosts" / "prompt-hook.json").is_file())


if __name__ == "__main__":
    unittest.main()
