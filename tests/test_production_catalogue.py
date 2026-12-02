"""PP1: the production requirement catalogue (config/production/*.yaml) — validation, coverage and selection."""
import datetime
import re
import shutil
import tempfile
import unittest
from pathlib import Path

import yaml

from agylite.paths import repo_root
from agylite.production import catalogue

ROOT = repo_root()
PLAYBOOK = ROOT / "docs/research/production/security-privacy-playbook.md"


def ids(product):
    return {r["id"] for r in catalogue.select(product)["rules"]}


class RealCatalogue(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cat = catalogue.load()

    def test_valid_and_pages_current(self):
        errors, warnings = catalogue.problems(self.cat, today=datetime.date(2026, 12, 2))
        self.assertEqual(errors, [])
        self.assertEqual(warnings, [])
        self.assertGreaterEqual(len(self.cat["rules"]), 350)

    def test_every_playbook_section_of_3_to_6_and_11_is_cited(self):
        text = PLAYBOOK.read_text(encoding="utf-8")
        sections = set(re.findall(r"^### ([3-6]\.\d+a?) ", text, re.M)) | {"5", "11"}
        cited = {m["a"] for r in self.cat["rules"] for s in r["sources"] if (m := catalogue.SOURCE.match(s)) and m["a"]}
        self.assertEqual(sorted(sections - cited), [])
        self.assertIn("3.2a", sections)

    def test_every_b_item_is_cited_or_mapped(self):
        cited, mapped = catalogue.b_items(self.cat)
        self.assertEqual(sorted(set(range(1, 104)) - cited - mapped), [])
        self.assertFalse(cited & mapped, "an item is both cited and mapped; drop it from b_covered_by")

    def test_owasp_top_tens_are_all_referenced(self):
        refs = {ref for r in self.cat["rules"] for ref in r.get("refs") or []}
        want = {f"A{n:02d}" for n in range(1, 11)} | {f"API{n}" for n in range(1, 11)} | {f"LLM{n:02d}" for n in range(1, 11)}
        self.assertEqual(sorted(want - refs), [])

    def test_attack_and_quick_lists_are_rows(self):
        modules = {r["module"] for r in self.cat["rules"]}
        self.assertEqual(sum(r["module"] == "ATK" for r in self.cat["rules"]), 20)
        self.assertEqual(sum(r["module"] == "QUICK" for r in self.cat["rules"]), 21)
        self.assertLessEqual({"ATK", "QUICK", "PT"}, modules)


class Selection(unittest.TestCase):
    def test_static_portfolio_is_small_and_skips_accounts(self):
        out = catalogue.select({"type": "static-site", "markets": ["IN"]})
        store = ids({"type": "ecommerce", "facets": ["accounts", "payments-one-time", "admin", "email-sending"],
                     "markets": ["IN"]})
        got = {r["id"] for r in out["rules"]}
        self.assertLess(len(got) * 3, len(store))
        self.assertFalse({i for i in got if i.startswith(("AUTH-", "SESSION-", "PAY-", "ADMIN-"))})
        na = {n["module"]: n for n in out["not_applicable"]}
        self.assertIn("AUTH", na)
        self.assertTrue(na["AUTH"]["reason"] and na["AUTH"]["recheck"])
        self.assertLessEqual({"CORE-06", "SITE-01", "ABUSE-06", "PRIV-02", "PRIV-IN-13"}, got)

    def test_indian_store(self):
        got = ids({"type": "ecommerce", "facets": ["accounts", "payments-one-time", "admin", "email-sending"],
                   "markets": ["IN"]})
        self.assertLessEqual({"SHOP-04", "SHOP-09", "SHOP-11", "PAY-03", "PAY-15", "TAX-03", "PRIV-IN-01", "ADMIN-09"}, got)
        self.assertFalse({i for i in got if i.startswith(("MOB", "PRIV-EU-", "SUBS-", "MKT-"))})

    def test_mobile_subscription_app(self):
        got = ids({"type": "mobile-app", "facets": ["accounts", "subscriptions"], "markets": ["IN", "US"]})
        self.assertLessEqual({"MOB-03", "MOB-STORE-06", "SUBS-01", "SUBS-08", "PRIV-17", "PRIV-US-02", "OPS-24"}, got)
        self.assertFalse({i for i in got if i.startswith(("SHOP-", "SITE-"))})

    def test_global_means_every_market_and_also_types_add_modules(self):
        got = ids({"type": "web-app", "also": ["mobile-app"], "facets": ["accounts", "ai"], "markets": ["global"]})
        self.assertLessEqual({"PRIV-EU-01", "PRIV-IN-01", "AI-LAW-01", "MOB-03", "SITE-01"}, got)

    def test_cli_gets_only_named_core_rows(self):
        got = ids({"type": "cli-or-library", "markets": ["EU"]})
        self.assertLessEqual({"CORE-01", "CORE-12", "DEV-06", "PRIV-EU-08"}, got)
        self.assertFalse({"CORE-06", "CORE-07", "PRIV-EU-03"} & got)


class BrokenFixtures(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        shutil.copytree(ROOT / "config/production", self.tmp / "config/production")
        self.req = self.tmp / "config/production/requirements.yaml"
        self.data = yaml.safe_load(self.req.read_text(encoding="utf-8"))

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def broken(self, mutate, today=datetime.date(2026, 12, 2)):
        mutate(self.data["modules"])
        self.req.write_text(yaml.safe_dump(self.data, allow_unicode=True, sort_keys=False), encoding="utf-8")
        catalogue.write_pages(self.tmp)
        return catalogue.problems(root=self.tmp, today=today)

    def assertError(self, mutate, fragment):
        errors, _ = self.broken(mutate)
        self.assertTrue(any(fragment in e for e in errors), f"{fragment!r} not in {errors[:5]}")

    def test_duplicate_id(self):
        self.assertError(lambda m: m["CORE"]["rules"].append(dict(m["CORE"]["rules"][0])), "duplicate id")

    def test_missing_test(self):
        self.assertError(lambda m: m["CORE"]["rules"][0].pop("test"), "missing test")

    def test_unknown_phase_type_and_source(self):
        self.assertError(lambda m: m["CORE"]["rules"][0].update(phase="someday"), "unknown phase")
        self.assertError(lambda m: m["CORE"]["rules"][1].update(types=["toaster"]), "unknown types")
        self.assertError(lambda m: m["CORE"]["rules"][2].update(sources=["C:nowhere"]), "not in c_sources")
        self.assertError(lambda m: m["CORE"]["rules"][3].update(sources=["B#104"]), "outside 1–103")

    def test_confirm_needs_checked_and_old_checked_warns(self):
        self.assertError(lambda m: m["CORE"]["rules"][0].update(confirm=True), "need a checked date")
        _, warnings = self.broken(lambda m: None, today=datetime.date(2027, 7, 1))
        self.assertTrue(any("older than 183 days" in w for w in warnings))

    def test_stack_name_outside_example(self):
        self.assertError(lambda m: m["CORE"]["rules"][0].update(rule="Keep keys in Cloudflare secrets."), "stack names")

    def test_uncovered_matrix_cell(self):
        self.assertError(lambda m: m["MKT"].update(rules=[]), "MKT × marketplace")

    def test_bad_id_prefix(self):
        self.assertError(lambda m: m["CORE"]["rules"][0].update(id="SITE-99"), "id must be CORE-<nn>")

    def test_stale_page(self):
        catalogue.write_pages(self.tmp)
        page = self.tmp / catalogue.PAGES_DIR / "CORE.md"
        page.write_text(page.read_text(encoding="utf-8") + "edited\n", encoding="utf-8")
        errors, _ = catalogue.problems(root=self.tmp, today=datetime.date(2026, 12, 2))
        self.assertTrue(any("CORE.md: stale" in e for e in errors))


if __name__ == "__main__":
    unittest.main()
