"""O57-5: the parallel suite runner, the YAML cache, and which copy `validate` checked."""
import contextlib
import io
import os
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

from agylite import cli, yamlcache
from agylite.diagnostics import suite
from agylite.paths import repo_root
from agylite.registry import loader

CASE = "import unittest\nclass T(unittest.TestCase):\n    def test_a(self):\n        self.assertTrue({})\n"


class TestSuiteRunner(unittest.TestCase):
    def run_files(self, **files):
        with tempfile.TemporaryDirectory() as tmp, \
                mock.patch.dict(os.environ, {"AGYLITE_HOME": str(Path(tmp) / "home")}):
            root = Path(tmp) / "repo"
            (root / "tests").mkdir(parents=True)
            (root / "tests" / "__init__.py").touch()   # else PYTHONPATH (set by scripts/validate) finds this repo's `tests`
            for name, text in files.items():
                (root / "tests" / f"{name}.py").write_text(text, encoding="utf-8")
            return suite.run(root)

    def test_passes_and_counts(self):
        ok, report = self.run_files(test_one=CASE.format("True"), test_two=CASE.format("1"))
        self.assertTrue(ok, report)
        self.assertIn("2 tests in 2 files, 0 skipped, 0 files failed", report)

    def test_one_failing_file_fails_the_suite_and_shows_its_output(self):
        ok, report = self.run_files(test_one=CASE.format("True"), test_two=CASE.format("False"))
        self.assertFalse(ok)
        self.assertIn("tests.test_two", report)
        self.assertIn("AssertionError", report)

    def test_counts_the_files_own_summary_not_a_quoted_one(self):
        text = CASE.format("True").replace("self.assertTrue(True)", "self.fail('\\nRan 9 tests in 0s\\n')")
        ok, report = self.run_files(test_one=text)
        self.assertFalse(ok)
        self.assertIn("1 tests in 1 files", report)

    def test_a_file_without_tests_a_broken_file_and_no_files_all_fail(self):
        self.assertFalse(self.run_files(test_one="x = 1\n")[0])
        self.assertFalse(self.run_files(test_one="import not_a_module\n")[0])
        self.assertFalse(self.run_files()[0])


class TestYamlCache(unittest.TestCase):
    def test_every_caller_gets_its_own_copy(self):
        yamlcache.safe_load("a: [1]")["a"].append(2)
        self.assertEqual(yamlcache.safe_load("a: [1]"), {"a": [1]})
        first = loader.load_cards()
        next(iter(first.values()))["priority"] = "changed"
        self.assertNotEqual(next(iter(loader.load_cards().values()))["priority"], "changed")


class TestCheckedRoot(unittest.TestCase):
    def test_warns_only_when_standing_in_another_checkout(self):
        def said(cwd, root):
            out = io.StringIO()
            with contextlib.redirect_stdout(out), mock.patch.object(Path, "cwd", return_value=Path(cwd)):
                cli._checked_root(SimpleNamespace(root=str(root)))
            return out.getvalue()
        with tempfile.TemporaryDirectory() as tmp:
            self.assertIn("not the checkout in", said(repo_root(), tmp))
            self.assertNotIn("not the checkout in", said(tmp, repo_root()))
        self.assertNotIn("not the checkout in", said(repo_root(), repo_root()))


if __name__ == "__main__":
    unittest.main()
