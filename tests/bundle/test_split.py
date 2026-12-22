"""O57-3 (D-059): a large lead skill ships as a short core plus section files that together are the original text."""
import os
import re
import sys
import unittest
from pathlib import Path
from unittest import mock

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
sys.path.insert(0, ROOT_DIR)

from agylite.bundle.rules import classify, compile_rules, evidence_dir, load_capabilities, load_rules, read_inventory  # noqa: E402
from agylite.bundle.store import git_blob_sha1  # noqa: E402
from agylite.bundle.transforms import split  # noqa: E402
from agylite.bundle.transforms.rewrites import RewriteDrift  # noqa: E402

HEAD = "---\nname: big\ndescription: demo\n---\n"
BODY = "\n# Big\n\nIntro.\n\n## Steps\n\n1. one\n\n## Rules\n\n- never\n"
KEY = ("demo", "big/SKILL.md")


def spec(text, parts=(("start", None), ("steps", "## Steps"), ("rules", "## Rules"))):
    return mock.patch.dict(split.SPLITS, {KEY: ("taste.md", git_blob_sha1(text.encode()), list(parts))})


class TestSplit(unittest.TestCase):
    def test_other_files_pass_through(self):
        self.assertEqual(split.apply("demo", "x.md", b"a", "x.md", b"b"), [("x.md", b"b")])

    def test_core_first_then_every_original_byte_in_order(self):
        text = HEAD + BODY
        with spec(text):
            out = split.apply(*KEY, text.encode(), KEY[1], text.encode())
        self.assertEqual([p for p, _ in out], ["big/SKILL.md", "big/SKILL-start.md", "big/SKILL-steps.md", "big/SKILL-rules.md"])
        self.assertTrue(out[0][1].decode().startswith(HEAD + "# tasteskill v2 (core)"))
        self.assertEqual("".join(data.decode() for _, data in out[1:]), BODY)

    def test_changed_upstream_or_a_moved_heading_fails_the_build(self):
        text = HEAD + BODY
        with spec(text), self.assertRaisesRegex(RewriteDrift, "upstream changed"):
            split.apply(*KEY, (text + "new rule\n").encode(), KEY[1], text.encode())
        for parts in ([("a", None), ("b", "## Gone")], [("a", None), ("b", "## Rules"), ("c", "## Steps")]):
            with spec(text, parts), self.assertRaisesRegex(RewriteDrift, "heading not found"):
                split.apply(*KEY, text.encode(), KEY[1], text.encode())


class TestCores(unittest.TestCase):
    """Checked without a bundle: the cores against the rules and the audited inventory."""
    @classmethod
    def setUpClass(cls):
        cls.rules = load_rules()
        assert not compile_rules(cls.rules, load_capabilities())
        cls.cores = {key: (split.CORES / core).read_text(encoding="utf-8") for key, (core, _b, _p) in split.SPLITS.items()}

    def test_each_core_fits_the_hook_and_names_every_section(self):
        for key, core in self.cores.items():
            with self.subTest(key):
                self.assertLessEqual(len(core), split.CORE_MAX_CHARS)
                sections = core[core.index("\n## Sections (same folder"):]
                for part, _heading in split.SPLITS[key][2]:
                    self.assertIn(f"`SKILL-{part}.md`", sections)
                self.assertRegex(core, r"(?m)^## Finish line")

    def test_each_core_is_written_from_the_pinned_file_and_adapted_by_rule(self):
        for (repo, path), (_c, blob, _p) in split.SPLITS.items():
            with self.subTest(path):
                self.assertEqual({p: sha for p, _n, sha in read_inventory(evidence_dir(), repo)}[path], blob)
                self.assertEqual(classify(self.rules["repos"][repo], path)["decision"], "ADAPT")

    def test_every_file_a_core_names_is_bundled(self):
        for (repo, path), core in self.cores.items():
            folder = path.rsplit("/", 1)[0] + "/" if "/" in path else ""
            bundled = {p.removesuffix(".tmpl") for p, _n, _s in read_inventory(evidence_dir(), repo)
                       if classify(self.rules["repos"][repo], p)["decision"] in ("COPY", "ADAPT", "PRESERVE")}
            own = {f"SKILL-{part}.md" for part, _h in split.SPLITS[(repo, path)][2]}
            for name in re.findall(r"`((?:[\w-]+/)+[\w.-]+\.\w+|[A-Z][A-Z-]+[\w-]*\.md)`", core):
                if name in own or name in ("TODOS.md", "REPORT.md", "FINDINGS-DETAIL.md", "NEEDS-VALIDATION.md"):
                    continue
                with self.subTest(core=path, file=name):
                    self.assertIn(folder + name, bundled)

    def test_what_the_paid_runs_showed_agents_skip_stays_in_the_core(self):   # O57-6 stages 1 and 2
        taste, sec = self.cores[("taste", "skills/taste-skill/SKILL.md")], self.cores[("cfsecurity", "skills/security-audit/SKILL.md")]
        self.assertIn("also when the client has none", taste)
        self.assertIn("The page itself never says what a picture is not", taste)
        self.assertIn('"Needs validation", without a severity', sec)

    def test_security_and_release_gates_stay_in_the_core(self):
        sec, ship = self.cores[("cfsecurity", "skills/security-audit/SKILL.md")], self.cores[("gstack", "ship/SKILL.md.tmpl")]
        for gate in ("do not execute target code", "Never probe deployed endpoints", "Source inspection is read-only",
                     "no external network", "Only\n   `confirmed` gets a severity"):
            self.assertIn(gate, sec)
        for gate in ("**abort**", "IRON LAW", "Never force-push", "STOP publication", "Never overwrite or bypass a pre-push hook",
                     "Never publish a release during `/ship`"):
            self.assertIn(gate, ship)


if __name__ == "__main__":
    unittest.main()
