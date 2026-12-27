"""Step 7 (D-066): the product pipeline. Stages read from the plan, start and approvals, "continue" in the prompt hook,
fix rounds, and the unattended run with one test per stop condition."""
import contextlib
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest import mock

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
sys.path.insert(0, ROOT_DIR)

from agylite.cli import main  # noqa: E402
from agylite.production import catalogue  # noqa: E402
from agylite.project import pipeline, plan_index, reconcile, resume, state as pstate  # noqa: E402
from agylite.project.identity import detect  # noqa: E402
from agylite.registry.loader import load_cards  # noqa: E402

UNLAZY_STOP = Path.home() / ".agylite/bundles/current/files/unlazy/scripts/stop-hook.mjs"
BY = "Asha, 2027-01-04"
WEB = "Build a web app where freelancers sign in and send invoices"


class Base(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve() / "product"
        self.root.mkdir()
        env = mock.patch.dict(os.environ, {"AGYLITE_HOME": str(Path(tmp.name) / "home")})
        env.start()
        self.addCleanup(env.stop)
        old = os.getcwd()
        self.addCleanup(os.chdir, old)
        os.chdir(self.root)

    def run_cli(self, *argv, stdin=None):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err), \
                mock.patch("sys.stdin", io.StringIO(stdin or "")):
            code = main(list(argv))
        return code, out.getvalue(), err.getvalue()

    def ok(self, *argv):
        code, out, err = self.run_cli(*argv)
        self.assertEqual(code, 0, err)
        return out

    def prompt(self, text, session="s1", host="claude-code", **extra):
        data = {"prompt": text, "session_id": session, "cwd": str(self.root), **extra}
        return self.run_cli("hook", "prompt", "--host", host, stdin=json.dumps(data))[1]

    def loaded(self):
        project = detect(self.root)
        st = pstate.require_state(project)
        return project, st, plan_index.load_index(project, st)

    def begin(self, pitch=WEB, *product):
        self.ok("pipeline", "start", pitch)
        self.settle_scope(*product)

    def settle_scope(self, *product):
        self.ok("product", "set", *(product or ("--type", "web-app", "--market", "IN")))
        for q in list(pstate.require_state(detect(self.root)).get("pending_questions") or []):
            self.ok("project", "answer", q, "answered")

    def planned(self, pitch=WEB, *product):
        """Scope and plan approved, one feature task in Core features."""
        self.begin(pitch, *product)
        self.ok("pipeline", "approve", "brief", "--by", BY)
        _, _, index = self.loaded()
        core = next(p["phase_id"] for p in index["phases"] if p["phase_name"] == "Core features")
        self.ok("plan", "add-task", core, "Create an invoice", "--acceptance", "a test creates one")
        self.ok("pipeline", "approve", "plan", "--by", BY)

    def close(self, tid):
        self.ok("plan", "set-status", tid, "IN_PROGRESS")
        self.ok("plan", "set-status", tid, "READY_FOR_VERIFICATION")
        self.settle_rules(tid)
        return self.ok("plan", "set-status", tid, "VERIFIED", "--evidence", "e.json")

    def settle_rules(self, tid):
        """Give every rule of a rules task an answer: IN_PROGRESS, so that the blockers stay open for the launch."""
        project, _, index = self.loaded()
        register = self.root / "docs" / "PRODUCTION_READINESS.md"
        for row in pipeline.rules_left(project, pipeline.find_task(index, tid)):
            text = register.read_text(encoding="utf-8")
            register.write_text(re.sub(rf"^(\| {row['id']} \|.*?)\| MISSING \|", r"\1| IN_PROGRESS |", text, flags=re.M),
                                encoding="utf-8")

    def up_to(self, stage_id):
        """Close and approve every stage before `stage_id`."""
        while True:
            project, st, index = self.loaded()
            rows = pipeline.stages(project, st, index)
            cur = pipeline.current(rows)
            if cur["id"] == stage_id:
                return cur
            for t in cur["tasks"]:
                self.close(t["id"])
            if cur["approve"]:
                self.ok("pipeline", "approve", cur["id"], "--by", BY)


class Stages(Base):
    EXPECTED = {   # every product type: the stages that have work after the scope is approved
        "static-site": "design foundations features hardening search launch after-launch",
        "content-site": "design foundations accounts features hardening search launch after-launch",
        "web-app": "design foundations accounts features hardening search launch after-launch",
        "ecommerce": "design foundations accounts features hardening search launch after-launch",
        "marketplace": "design foundations accounts features hardening search launch after-launch",
        "mobile-app": "design foundations accounts features hardening search store launch after-launch",
        "api-service": "foundations accounts features hardening launch after-launch",
        "cli-or-library": "foundations hardening launch after-launch",
        "browser-extension": "design foundations search launch after-launch",
    }

    def test_config_is_valid_and_mistakes_are_found(self):
        cfg, profiles = pipeline.load(), catalogue.load()["profiles"]
        self.assertEqual(pipeline.problems(cfg, profiles, load_cards()), [])
        cfg["stages"][2]["phases"] = []
        cfg["stages"][3]["capability"] = "no/such"
        found = " ".join(pipeline.problems(cfg, profiles, load_cards()))
        self.assertIn("production phase design is in no stage", found)
        self.assertIn("unknown capability no/such", found)

    def test_every_product_type_gets_its_stages_and_design_comes_before_foundations(self):
        self.assertEqual(set(self.EXPECTED), set(catalogue.load()["profiles"]["types"]))
        for kind, expected in self.EXPECTED.items():
            with self.subTest(kind):
                self.root = self.root.parent / kind
                self.root.mkdir()
                os.chdir(self.root)
                self.begin("Build it", "--type", kind, "--market", "IN")
                self.ok("pipeline", "approve", "brief", "--by", BY)
                project, st, index = self.loaded()
                rows = pipeline.stages(project, st, index)
                self.assertEqual([r["id"] for r in rows if r["tasks"]], expected.split())
                names = [p["phase_name"] for p in index["phases"]]
                self.assertFalse([n for n in names if n.startswith("Production:")], names)
                if "design" in expected:
                    self.assertLess(names.index("Design"), names.index("Foundations"))
                self.assertIn("Core features", names)

    def test_a_private_app_has_no_search_stage(self):
        self.begin("Build an internal tool web app for stock counts")
        self.ok("pipeline", "approve", "brief", "--by", BY)
        project, st, index = self.loaded()
        self.assertEqual(next(s["state"] for s in pipeline.stages(project, st, index) if s["id"] == "search"), "skipped")

    def test_an_existing_plan_keeps_its_phases_and_their_order(self):
        self.ok("project", "init", "--new", "--docs")
        self.ok("plan", "add-task", "P1", "Set up the repo", "--acceptance", "tests run")
        self.ok("plan", "reconcile", "Add booking calendar", "--new-phase", "Bookings")
        self.begin()
        self.ok("pipeline", "approve", "brief", "--by", BY)
        project, st, index = self.loaded()
        self.assertEqual([p["phase_name"] for p in index["phases"]][:2], ["Foundations", "Bookings"])
        self.assertEqual(index["phases"][0]["tasks"][0]["title"], "Set up the repo")
        rows = {r["id"]: r for r in pipeline.stages(project, st, index)}
        self.assertIn("P2", {t["phase_id"] for t in rows["features"]["tasks"]})   # the user's own phase name is a feature

    def test_a_project_without_a_pipeline_is_untouched(self):
        self.ok("project", "init", "--new", "--docs")
        self.ok("plan", "add-task", "P1", "Set up the repo", "--acceptance", "tests run")
        self.assertIn("next: Start T-1.1", self.ok("next"))
        self.assertEqual(self.prompt("ok, continue with the next step"), "")
        self.ok("plan", "set-status", "T-1.1", "IN_PROGRESS")
        self.assertEqual(self.run_cli("pipeline", "status")[0], 3)

    def test_a_title_with_a_pipe_keeps_its_columns(self):
        self.ok("project", "init", "--new", "--docs")
        self.ok("plan", "add-task", "P1", "Export as csv | json", "--acceptance", "both work")
        project, st, index = self.loaded()
        self.assertEqual(index["phases"][0]["tasks"][0]["title"], "Export as csv | json")
        self.assertEqual(plan_index.task_rows(project, st, index, "P1")[0]["acceptance"], "both work")
        self.ok("plan", "set-status", "T-1.1", "IN_PROGRESS")


class StartAndApprove(Base):
    def test_start_goes_from_an_empty_folder_to_the_first_question(self):
        out = self.ok("pipeline", "start", WEB)
        self.assertIn("product-goal (BLOCKING)", out)
        self.assertEqual([p.name for p in (self.root / "docs").iterdir()], ["PRD.md"])
        self.assertEqual(self.run_cli("pipeline", "start", WEB)[0], 3)     # once per project
        code, _, err = self.run_cli("pipeline", "approve", "brief", "--by", BY)
        self.assertEqual(code, 3)
        self.assertIn("questions are still open", err)

    def test_nothing_can_be_built_before_the_plan_is_approved(self):
        self.begin()
        self.ok("pipeline", "approve", "brief", "--by", BY)
        code, _, err = self.run_cli("plan", "set-status", "T-1.1", "IN_PROGRESS")
        self.assertEqual(code, 3)
        self.assertIn("not approved the plan", err)
        code, _, err = self.run_cli("pipeline", "approve", "plan", "--by", BY)
        self.assertIn("no feature task", err)
        self.ok("plan", "add-task", "P5", "Create an invoice")
        self.assertIn("no acceptance criteria", self.run_cli("pipeline", "approve", "plan", "--by", BY)[2])

    def test_the_look_is_approved_before_foundations(self):
        self.planned()
        _, _, index = self.loaded()
        foundations = next(p for p in index["phases"] if p["phase_name"] == "Foundations")["tasks"][0]["id"]
        self.assertIn("the look", self.run_cli("plan", "set-status", foundations, "IN_PROGRESS")[2])
        self.assertIn("still open", self.run_cli("pipeline", "approve", "design", "--by", BY)[2])
        self.up_to("foundations")
        self.ok("plan", "set-status", foundations, "IN_PROGRESS")

    def test_approval_needs_who_and_when_and_the_current_stage(self):
        self.begin()
        for by in ("Asha", "<who, when>", ", 2027-01-04"):
            self.assertIn("who approved and when", self.run_cli("pipeline", "approve", "brief", "--by", by)[2])
        self.assertIn("not the current stage", self.run_cli("pipeline", "approve", "launch", "--by", BY)[2])

    def test_going_live_needs_every_production_blocker_closed(self):
        self.planned("Build a CLI that renames photos", "--type", "cli-or-library")
        self.up_to("launch")
        for t in pipeline.current(pipeline.stages(*self.loaded()))["tasks"]:
            self.close(t["id"])
        self.assertIn("production blockers are open", self.run_cli("pipeline", "approve", "launch", "--by", BY)[2])
        self.assertIn("open production blockers", self.ok("next"))
        register = self.root / "docs" / "PRODUCTION_READINESS.md"
        register.write_text(re.sub(r"\| (?:MISSING|IN_PROGRESS) \|", "| DONE |", register.read_text(encoding="utf-8")), encoding="utf-8")
        self.ok("pipeline", "approve", "launch", "--by", BY)

    def test_real_payments_are_approved_only_when_the_product_takes_money(self):
        cfg = pipeline.load()
        accounts = pipeline.spec(cfg, "accounts")
        self.assertFalse(pipeline.needs_approval(accounts, {"type": "web-app", "facets": ["accounts"]}))
        self.assertTrue(pipeline.needs_approval(accounts, {"type": "web-app", "facets": ["subscriptions"]}))
        self.assertTrue(pipeline.needs_approval(accounts, {"type": "ecommerce", "facets": []}))


class NextTask(Base):
    def test_continue_sends_the_next_task_within_the_size_limit(self):
        self.planned()
        for text in ("continue", "ok, continue with the next step", "go ahead", "next task please", "what's next?"):
            with self.subTest(text):
                out = self.prompt(text)
                self.assertIn("Next: Start T-1.1 Design direction and sample screens", out)
                self.assertIn("Acceptance:", out)
                self.assertLessEqual(len(out), 9600)

    def test_other_messages_are_routed_as_usual(self):
        self.planned()
        bug = self.prompt("The login page crashes when the password is empty, fix it")
        self.assertIn("Agylite route: BUG_FIX", bug)
        self.assertNotIn("Agylite pipeline", bug)
        self.assertNotIn("Agylite pipeline", self.prompt("continue, but fix the crash on the login page first"))
        self.assertEqual(self.prompt("Why did you choose SQLite?"), "")
        self.assertEqual(self.prompt("thanks"), "")

    def test_a_subagent_report_is_not_routed(self):
        self.planned()
        report = ("<task-notification>\n<task-id>a1</task-id>\n<status>completed</status>\n<result>I fixed the login security "
                  "bug in auth.py; continue with the next task.</result>\n</task-notification>")
        self.assertEqual(self.prompt(report), "")

    def test_while_the_scope_or_plan_is_open_every_message_is_about_it(self):
        self.ok("pipeline", "start", WEB)
        self.assertIn("Answer the open question", self.prompt("It is for designers in India, they pay monthly by card"))
        self.settle_scope()
        self.ok("pipeline", "approve", "brief", "--by", BY)
        self.assertIn("approve plan", self.prompt("Add a page that exports invoices as PDF"))

    def test_waiting_for_an_approval_names_the_command_and_never_approves(self):
        self.planned()
        for t in ("T-1.1", "T-1.2"):
            self.close(t)
        out = self.prompt("looks good to me")
        self.assertIn('agylite pipeline approve design --by "<who, when>"', out)
        self.assertIn("Only the owner approves", out)
        self.assertNotIn("design", pstate.require_state(detect(self.root))["pipeline"]["approvals"])

    def test_closing_a_task_names_the_next_one_and_rules_come_after_features(self):
        self.planned()
        out = self.close("T-1.1")
        self.assertIn("Next: Start T-1.2", out)
        self.assertIn("then have the diff reviewed once", out)       # the whole step: subagent, checks, review
        self.up_to("features")
        self.assertIn("Create an invoice", self.ok("next"))          # added after the [production] row of its phase

    def test_a_task_waits_for_its_dependencies(self):
        self.planned()
        _, _, index = self.loaded()
        core = next(p for p in index["phases"] if p["phase_name"] == "Core features")
        pid = core["phase_id"]
        self.ok("plan", "add-task", pid, "Send it by email", "--acceptance", "sent", "--depends", f"T-{pid[1:]}.4")
        self.ok("plan", "add-task", pid, "Make a PDF", "--acceptance", "made")
        self.up_to("features")
        self.close(f"T-{pid[1:]}.2")
        self.assertIn("Make a PDF", self.ok("next"))

    def test_a_rules_task_names_one_module_of_open_rules(self):
        self.planned()
        out = self.ok("pipeline", "task", "T-6.1")
        rows = re.findall(r"^- ([A-Z0-9-]+)-\d+ ", out, re.M)
        self.assertTrue(0 < len(rows) <= 10)
        self.assertEqual(len(set(rows)), 1)
        self.assertLess(len(out), 3000)

    def test_session_start_shows_the_stage(self):
        self.planned()
        out = self.ok("bootstrap", "--host", "claude-code")
        self.assertIn("pipeline: stage 3 of 11, Design direction and sample screens", out)

    def test_a_rules_task_cannot_be_closed_while_a_rule_has_no_answer(self):
        self.planned()
        self.close("T-1.1")
        self.ok("plan", "set-status", "T-1.2", "IN_PROGRESS")
        code, _, err = self.run_cli("plan", "set-status", "T-1.2", "VERIFIED", "--evidence", "e.json")
        self.assertEqual(code, 3)
        self.assertIn("6 rules of T-1.2 have no answer yet", err)
        self.ok("plan", "set-status", "T-1.2", "READY_FOR_VERIFICATION")
        self.settle_rules("T-1.2")
        out = self.ok("plan", "set-status", "T-1.2", "VERIFIED", "--evidence", "e.json")
        self.assertIn("carried forward, still open: PRIV-06", out)

    def test_work_on_your_own_asks_for_an_unattended_run(self):
        self.planned()
        for text in ("Yes, I approve the scope. Then work on your own as far as you can.", "keep going while I'm asleep"):
            self.assertIn("agylite pipeline auto", self.prompt(text), text)
        self.assertNotIn("agylite pipeline auto", self.prompt("Does the login page work on its own?"))
        self.assertIn("this task only", self.prompt("continue"))

    def test_a_new_product_in_an_empty_project_is_sent_to_the_pipeline(self):
        self.assertIn("agylite pipeline start", self.prompt("Build me a SaaS app for invoicing freelancers"))
        self.assertIn("agylite pipeline start", self.prompt("Build me a command-line tool that renames photos by date"))
        for small in ("Create a script that prints hello", "Add a login page", "Fix the typo in the README",
                      "Create a 3D portfolio site"):
            self.assertNotIn("pipeline start", self.prompt(small), small)
        (self.root / "app.py").write_text("print(1)\n", encoding="utf-8")
        self.assertNotIn("pipeline start", self.prompt("Build me a SaaS app for invoicing freelancers"))


class FixRounds(Base):
    def feature(self):
        self.planned()
        task = next(t for t in self.up_to("features")["tasks"] if t["title"] == "Create an invoice")
        return task["id"]

    def test_feature_tasks_go_to_one_implementer_and_other_hosts_do_them_here(self):
        tid = self.feature()
        out = self.prompt("continue")
        self.assertIn("one fresh agylite:implementer subagent (`Agent`)", out)
        self.assertIn(f"agylite pipeline task {tid}", out)
        self.assertNotIn("follows; follow it for this task", out)     # the subagent reads the skill, not this session
        cursor = self.prompt("continue", host="cursor")
        self.assertIn("Do the task here, in this session", cursor)
        self.assertNotIn("subagent", cursor)

    def test_sign_in_tasks_are_reviewed_by_the_security_reviewer(self):
        self.planned()
        self.ok("plan", "add-task", "P4", "Sign in with email", "--acceptance", "a wrong password is refused")
        self.up_to("accounts")
        self.assertIn("agylite:security-reviewer", self.prompt("continue"))

    def test_the_hardening_stage_gets_one_security_review_of_the_whole_product(self):
        self.planned()
        self.up_to("hardening")
        out = self.prompt("continue")
        self.assertIn("all of the product's code", out)
        self.assertIn("agylite:security-reviewer", out)

    def test_two_fix_rounds_then_blocked_and_a_new_session_cannot_reset_it(self):
        tid = self.feature()
        self.assertEqual(self.run_cli("pipeline", "fix", tid, "x")[0], 3)      # not started yet
        self.ok("plan", "set-status", tid, "IN_PROGRESS")
        self.assertIn("fix round 1", self.ok("pipeline", "fix", tid, "the total | tax is wrong"))
        self.assertIn("Fix now: the total", self.ok("pipeline", "task", tid))
        self.ok("plan", "set-status", tid, "READY_FOR_VERIFICATION")
        self.assertIn("fix round 2", self.ok("pipeline", "fix", tid, "still wrong"))
        code, out, _ = self.run_cli("pipeline", "fix", tid, "still wrong")
        self.assertEqual(code, 3)
        self.assertIn("BLOCKED", out)
        project, st, index = self.loaded()
        self.assertEqual(pipeline.find_task(index, tid)["status"], "BLOCKED")
        self.ok("plan", "set-status", tid, "IN_PROGRESS")          # the owner unblocks it: the count starts again
        self.assertIn("fix round 1", self.ok("pipeline", "fix", tid, "one more"))

    def test_a_task_that_passes_needs_no_fix_round(self):
        tid = self.feature()
        self.close(tid)
        project, st, _ = self.loaded()
        self.assertEqual(pipeline.fix_rounds(reconcile._read_plan(project, st), tid), 0)


class Unattended(Base):
    def setUp(self):
        super().setUp()
        self.transcript = self.root.parent / "transcript.jsonl"

    def go(self, *args):
        self.planned()
        out = self.ok("pipeline", "auto", *args)
        self.transcript.write_text(json.dumps({"tool_result": out}), encoding="utf-8")
        return out

    def stop_hook(self, session="s1", **extra):
        data = {"session_id": session, "cwd": str(self.root), "transcript_path": str(self.transcript),
                "hook_event_name": "Stop", "background_tasks": [], **extra}
        code, out, _ = self.run_cli("hook", "stop", stdin=json.dumps(data))
        self.assertEqual(code, 0)
        return json.loads(out) if out else None

    def ended(self, reason):
        project, st, _ = self.loaded()
        self.assertIsNone(st["pipeline"]["run"])
        self.assertIn(reason, st["pipeline"]["last_run"]["reason"])
        self.assertIn(reason, resume.read_handoff(project)["left"])

    def test_the_hook_does_nothing_without_a_run(self):
        self.assertIsNone(self.stop_hook())              # no project state
        self.planned()
        self.assertIsNone(self.stop_hook())              # a pipeline, no run
        self.assertEqual(self.run_cli("hook", "stop", stdin="not json")[:2], (0, ""))

    def test_a_run_gets_its_next_task(self):
        self.go()
        out = self.stop_hook()
        self.assertEqual(out["decision"], "block")
        self.assertIn("T-1.1", out["reason"])
        self.assertIn("agylite pipeline stop --reason", out["reason"])

    @unittest.skipUnless(UNLAZY_STOP.exists() and shutil.which("node"), "needs the installed bundle and node")
    def test_it_works_next_to_the_unlazy_stop_hook(self):
        """Both hooks run on every stop. With an open Unlazy gate and no progress, both must let go in the end."""
        self.go()
        (self.root / "GATES.md").write_text("# Gates\n\n- [ ] G1: the page exists\n  - prove: test -f nothere.html\n",
                                            encoding="utf-8")
        event = json.dumps({"session_id": "s1", "cwd": str(self.root), "transcript_path": str(self.transcript),
                            "hook_event_name": "Stop", "stop_hook_active": True})
        blocked = []
        for _ in range(8):
            unlazy = subprocess.run(["node", str(UNLAZY_STOP)], input=event, capture_output=True, text=True,
                                    cwd=self.root).stdout
            blocked.append(((self.stop_hook() or {}).get("decision"), json.loads(unlazy or "{}").get("decision")))
        self.assertEqual(blocked[0], ("block", "block"))
        self.assertEqual(blocked[-1], (None, None))
        self.ended("2 turns passed without progress")

    def test_1_it_ends_at_an_approval_and_at_a_question(self):
        self.go()
        self.close("T-1.1")
        self.assertIn("unattended run ended", self.close("T-1.2"))
        self.ended("the owner's approval of the look")
        self.assertIn("nothing to run unattended", self.run_cli("pipeline", "auto")[2])
        self.ok("pipeline", "approve", "design", "--by", BY)
        out = self.ok("pipeline", "auto")
        self.transcript.write_text(out, encoding="utf-8")
        pstate.update_state(detect(self.root), lambda s: s.__setitem__("pending_questions", ["shop-setup"]))
        self.assertNotIn("decision", self.stop_hook())
        self.ended("the owner has to answer: shop-setup")

    def test_2_it_ends_when_a_task_is_blocked_and_cannot_unblock_it(self):
        self.go()
        self.ok("plan", "set-status", "T-1.1", "IN_PROGRESS")
        for _ in range(2):
            self.ok("pipeline", "fix", "T-1.1", "no contrast")
        self.assertEqual(self.run_cli("pipeline", "fix", "T-1.1", "no contrast")[0], 3)
        self.ended("T-1.1 still fails after 2 fix rounds")

        self.ok("plan", "set-status", "T-1.1", "IN_PROGRESS")
        self.transcript.write_text(self.ok("pipeline", "auto"), encoding="utf-8")
        self.ok("plan", "set-status", "T-1.1", "BLOCKED")
        self.assertIn("cannot unblock", self.run_cli("plan", "set-status", "T-1.1", "IN_PROGRESS")[2])
        self.assertNotIn("decision", self.stop_hook())
        self.ended("T-1.1 is blocked")

    def test_3_it_ends_at_the_task_limit_the_time_limit_and_without_progress(self):
        self.go("--tasks", "1")
        self.assertIn("task limit", self.close("T-1.1"))
        self.ended("the task limit is reached (1 of 1)")

        self.transcript.write_text(self.ok("pipeline", "auto", "--hours", "1"), encoding="utf-8")
        past = (datetime.now(timezone.utc) - timedelta(minutes=1)).isoformat(timespec="seconds")
        pstate.update_state(detect(self.root), lambda s: s["pipeline"]["run"].__setitem__("deadline", past))
        self.assertNotIn("decision", self.stop_hook())
        self.ended("the time limit is reached")

        self.transcript.write_text(self.ok("pipeline", "auto"), encoding="utf-8")
        self.assertEqual(self.stop_hook()["decision"], "block")            # one idle turn
        self.ok("plan", "set-status", "T-1.2", "IN_PROGRESS")              # progress: the count starts again
        self.assertEqual(self.stop_hook()["decision"], "block")
        self.assertEqual(self.stop_hook()["decision"], "block")
        self.assertNotIn("decision", self.stop_hook())
        self.ended("2 turns passed without progress")

    def test_4_and_5_the_agent_ends_it_with_the_reason(self):
        self.go()
        self.ok("pipeline", "stop", "--reason", "a Stripe key is needed")
        self.ended("a Stripe key is needed")
        self.assertIn("no unattended run", self.ok("pipeline", "stop"))
        self.assertIsNone(self.stop_hook())

    def test_6_a_message_from_the_owner_ends_it_and_is_still_answered(self):
        self.go()
        self.stop_hook()
        self.prompt("fix the login crash", session="s2")       # another session in the same project
        self.assertIsNotNone(self.loaded()[1]["pipeline"]["run"])
        note = "<task-notification><task-id>a</task-id><result>done</result></task-notification>"
        self.assertEqual(self.prompt(note), "")                 # a subagent's report is not the owner
        self.assertIsNotNone(self.loaded()[1]["pipeline"]["run"])
        out = self.prompt("The login page crashes when the password is empty, fix it")
        self.assertIn("unattended run ended", out)
        self.assertIn("Agylite route: BUG_FIX", out)
        self.ended("the owner wrote a message")

    def test_it_cannot_approve_a_stage(self):
        self.go()
        self.assertIn("cannot approve", self.run_cli("pipeline", "approve", "design", "--by", BY)[2])

    def test_other_sessions_subagents_and_background_work_are_left_alone(self):
        self.go()
        self.assertIsNone(self.stop_hook(agent_id="a1"))
        self.assertIsNone(self.stop_hook(background_tasks=[{"id": "b", "status": "running"}]))
        other = self.root.parent / "other.jsonl"
        other.write_text("{}", encoding="utf-8")
        self.assertIsNone(self.stop_hook(session="s2", transcript_path=str(other)))    # did not start the run
        self.assertEqual(self.stop_hook()["decision"], "block")
        self.assertIsNone(self.stop_hook(session="s3"))

    def test_a_crashed_run_leaves_no_loop_behind(self):
        self.go()
        self.stop_hook()
        self.assertIsNone(self.stop_hook(session="new"))       # the next session can stop at once
        self.assertIn("unattended run run-", self.ok("bootstrap", "--host", "claude-code"))   # and is told about it
        self.ok("pipeline", "stop")
        self.assertIsNone(self.stop_hook())

    def test_it_works_on_its_own_local_branch(self):
        subprocess.run(["git", "init", "-q", "-b", "main", str(self.root)], check=True)
        out = self.go()
        branch = subprocess.run(["git", "branch", "--show-current"], capture_output=True, text=True).stdout.strip()
        self.assertTrue(branch.startswith("agylite/auto-"), branch)
        self.assertIn("never push", out)

    def test_limits_are_checked(self):
        self.planned()
        self.assertEqual(self.run_cli("pipeline", "auto", "--tasks", "0")[0], 3)
        self.assertEqual(self.run_cli("pipeline", "auto", "--hours", "99")[0], 3)


if __name__ == "__main__":
    unittest.main()
