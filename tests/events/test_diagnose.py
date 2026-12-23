"""`agylite diagnose`: one session's parts are joined by time, and each kind of trouble in the log is reported once."""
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
from agylite.events import emit  # noqa: E402
from agylite.events.diagnose import diagnose, render, window  # noqa: E402
from agylite.project.identity import detect  # noqa: E402


class Log(list):
    """Events one minute apart, unless `after` (seconds) says otherwise."""
    clock = 0

    def add(self, event, sid, host="cli", after=60, **details):
        self.clock += after
        ts = f"2026-12-23T{self.clock // 3600:02}:{self.clock // 60 % 60:02}:{self.clock % 60:02}.000+00:00"
        self.append({"event": event, "session_id": sid, "host": host, "ts": ts, "details": details})
        return self

    def start(self, sid, host="claude-code"):
        return self.add("SESSION_STARTED", sid, host)

    def prompt(self, sid, sha="a", event="PROMPT_ROUTED", host="claude-code", length=100, after=60, change="BUG_FIX"):
        return self.add(event, sid, host, after, prompt_sha256=sha, length=length, change_type=change)

    def failed(self, sid, *names, result="FAILED"):
        self.add("VERIFICATION_STARTED", sid)
        return self.add("VERIFICATION_FAILED", sid, result=result, failed=list(names), evidence="e.json")

    def passed(self, sid):
        return self.add("VERIFICATION_STARTED", sid).add("VERIFICATION_PASSED", sid, result="PASSED", failed=[])


def said(events, **kw):
    return [(f["level"], f["what"]) for f in diagnose(events, **kw)["findings"]]


class TestWindow(unittest.TestCase):
    def test_joins_commands_from_before_and_after_a_context_reset(self):
        log = Log().start("s-0").prompt("old").passed("s-0").start("s-1").prompt("host").failed("s-1", "x") \
            .start("s-2").passed("s-2")
        sid, mine, overlap = window(log)
        self.assertEqual((sid, overlap), ("host", False))
        self.assertEqual({e["session_id"] for e in mine}, {"host", "s-1", "s-2"})
        self.assertEqual({e["session_id"] for e in window(log, "old")[1]}, {"old", "s-0"})

    def test_two_sessions_at_once_are_reported_as_overlapping(self):
        log = Log().start("s-1").prompt("one").start("s-2").prompt("two").passed("s-2").prompt("one", "b")
        sid, mine, overlap = window(log)
        self.assertEqual((sid, overlap), ("one", True))
        self.assertNotIn("two", {e["session_id"] for e in mine})

    def test_a_newer_session_on_another_host_wins_and_ends_the_earlier_one(self):
        log = Log().start("s-1").prompt("host").start("s-cx", "codex").failed("s-cx", "x")
        self.assertEqual(window(log)[0], "s-cx")
        self.assertEqual({e["session_id"] for e in window(log, "host")[1]}, {"host", "s-1"})

    def test_empty_log_and_unknown_session(self):
        self.assertEqual(window([]), (None, [], False))
        self.assertEqual(window(Log().start("s-1"), "nope")[1], [])
        self.assertIn("no events recorded", render(diagnose([])))


class TestFindings(unittest.TestCase):
    def test_last_verification_failed_names_the_cause(self):
        found = said(Log().prompt("h").failed("s", "unittest"), causes=lambda rel: {"unittest": "KeyError: 'id'"})
        self.assertEqual(found, [("problem", "The last verification failed: `unittest`: KeyError: 'id'.")])

    def test_a_blocked_check_is_not_called_a_failure(self):
        self.assertEqual([lvl for lvl, _ in said(Log().failed("s", "tsc", result="BLOCKED"))], ["warning"])
        self.assertIn("nothing to run", said(Log().failed("s", result="NOT_TESTED"))[0][1])

    def test_three_failures_in_a_row_are_reported_even_when_it_passed_later(self):
        log = Log().failed("s", "lint").failed("s", "lint").failed("s", "lint").passed("s")
        self.assertEqual(said(log), [("warning", "The check `lint` failed 3 times in a row.")])
        self.assertEqual(said(Log().failed("s", "lint").failed("s", "lint").passed("s").failed("s", "lint").passed("s")), [])

    def test_verification_without_a_result(self):
        self.assertIn("never recorded a result", said(Log().add("VERIFICATION_STARTED", "s"))[0][1])

    def test_unverified_change_is_a_note_but_research_is_not_a_change(self):
        self.assertEqual([lvl for lvl, _ in said(Log().prompt("h"))], ["note"])
        self.assertEqual(said(Log().prompt("h", change="RESEARCH_CHANGE")), [])

    def test_only_tasks_left_open_are_listed(self):
        log = Log().add("TASK_STARTED", "s", item="T-1", to="IN_PROGRESS").add("TASK_VERIFIED", "s", item="T-1", to="VERIFIED") \
            .add("TASK_BLOCKED", "s", item="T-2", to="BLOCKED")
        self.assertEqual(said(log), [("warning", "Task T-2 was blocked when the session ended.")])

    def test_repeated_prompt_but_not_a_double_hook_or_a_short_reply(self):
        self.assertIn(("warning", "The same prompt was sent 2 times."), said(Log().prompt("h").prompt("h").passed("s")))
        self.assertEqual(said(Log().prompt("h").prompt("h", after=1).passed("s")), [])
        self.assertEqual(said(Log().prompt("h", length=6).prompt("h", length=6).passed("s")), [])

    def test_engine_command_counts_only_when_its_last_run_failed(self):
        run = lambda *codes: said([e for c in codes for e in Log().add("RUNTIME_USED", "s", command="design check", exit_code=c)])
        self.assertEqual(run(1, 0), [])
        self.assertIn("exit code 1", run(0, 1)[0][1])

    def test_blocked_access_and_risks_come_first(self):
        log = Log().prompt("h").add("RISK_DETECTED", "s", title="curl piped to a shell", reason="r") \
            .add("ISOLATION_VIOLATION_BLOCKED", "s", path="/x", reason="outside")
        self.assertEqual([lvl for lvl, _ in said(log)], ["problem", "problem", "note"])


class TestCommand(unittest.TestCase):
    def test_reads_the_real_log_and_evidence(self):
        with tempfile.TemporaryDirectory() as tmp, mock.patch.dict(os.environ, {"AGYLITE_HOME": f"{tmp}/home"}):
            os.environ.pop("AGYLITE_SESSION_ID", None)
            root = make_project(Path(tmp))
            project = detect(root, home=Path(tmp) / "home")
            (root / ".agylite" / "evidence").mkdir(parents=True, exist_ok=True)
            (root / ".agylite/evidence/1.json").write_text(json.dumps(
                {"checks": [{"name": "unittest", "result": "FAILED", "diagnosis": ["AssertionError: 1 != 2"]}]}))
            emit(project, "PROMPT_ROUTED", session_id="host", host="claude-code",
                 details={"prompt_sha256": "a", "length": 90, "change_type": "BUG_FIX"})
            emit(project, "VERIFICATION_STARTED", session_id="s-1")
            emit(project, "VERIFICATION_FAILED", session_id="s-1",
                 details={"result": "FAILED", "failed": ["unittest"], "evidence": ".agylite/evidence/1.json"})

            def run(*argv):
                out = io.StringIO()
                with contextlib.redirect_stdout(out):
                    return main(["diagnose", "--project", str(root), *argv]), out.getvalue()
            code, text = run()
            self.assertEqual(code, 0)
            self.assertIn("The last verification failed: `unittest`: AssertionError: 1 != 2.", text)
            self.assertIn("agylite pitfalls add", text)
            code, text = run("--json")
            self.assertEqual(json.loads(text)["session_id"], "host")
            self.assertEqual(run("--session", "nope")[0], 1)
            (root / ".agylite/evidence/1.json").unlink()   # evidence deleted: still reported, without the cause
            self.assertIn("The last verification failed: `unittest`.", run()[1])


if __name__ == "__main__":
    unittest.main()
