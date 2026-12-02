"""PP3: production plan and documents from the stored product (register, SECURITY, PRD/TRD, legal, plan rows).

Golden files: tests/fixtures/production/<product>.json; regenerate with UPDATE_GOLDEN=1 after a catalogue change.
"""
import contextlib
import io
import json
import os
import re
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from agylite.cli import main
from agylite.production import catalogue, plan

GOLDEN = Path(__file__).parent / "fixtures" / "production"
PRODUCTS = {
    "static-portfolio-in": {"type": "static-site", "also": [], "facets": [], "markets": ["IN"]},
    "d2c-store-in-cod-upi": {"type": "ecommerce", "also": [], "facets": ["accounts", "payments-one-time", "admin"],
                             "markets": ["IN"]},
    "eu-b2b-saas-ai": {"type": "web-app", "also": [], "facets": ["accounts", "subscriptions", "b2b", "ai"],
                       "markets": ["EU"]},
    "subscription-app-in-us": {"type": "mobile-app", "also": [], "facets": ["accounts", "subscriptions"],
                               "markets": ["IN", "US"]},
}
PRESENT = {"static-portfolio-in": {"CORE", "SITE", "PRIV-IN", "A11Y"},
           "d2c-store-in-cod-upi": {"SHOP", "PAY", "TAX", "PRIV-IN", "ADMIN", "AUTH"},
           "eu-b2b-saas-ai": {"AI", "AI-LAW", "PRIV-EU", "TENANT", "SUBS"},
           "subscription-app-in-us": {"MOB", "MOB-STORE", "SUBS", "PRIV-IN", "PRIV-US"}}
ABSENT = {"static-portfolio-in": {"AUTH", "SESSION", "PAY", "SHOP", "ADMIN", "MOB-STORE"},
          "d2c-store-in-cod-upi": {"MOB-STORE", "PRIV-EU", "AI", "SUBS", "MKT"},
          "eu-b2b-saas-ai": {"SHOP", "PRIV-IN", "MOB"},
          "subscription-app-in-us": {"SHOP", "PRIV-EU", "SITE"}}


def run_cli(*argv):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = main(list(argv))
    return code, out.getvalue(), err.getvalue()


def summary(product, cat):
    out, sel = plan.blocks(product, today="2026-12-02", cat=cat)
    phases = {}
    for r in sel["rules"]:
        phases[r["phase"]] = phases.get(r["phase"], 0) + 1
    return {"modules": sorted({r["module"] for r in sel["rules"]}),
            "not_applicable": sorted(m["module"] for m in sel["not_applicable"]),
            "rules_per_phase": dict(sorted(phases.items())),
            "blockers": sum(r["blocker"] for r in sel["rules"]),
            "security_sections": re.findall(r"^### (.+)$", out["SECURITY.md"], re.M),
            "legal_modules": re.findall(r"^## (\S+)$", out["LEGAL_AND_POLICIES.md"], re.M)}


class Golden(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cat = catalogue.load()

    def test_golden_products(self):
        for name, product in PRODUCTS.items():
            with self.subTest(name):
                got = summary(product, self.cat)
                path = GOLDEN / f"{name}.json"
                if os.environ.get("UPDATE_GOLDEN"):
                    path.parent.mkdir(parents=True, exist_ok=True)
                    path.write_text(json.dumps(got, indent=1) + "\n", encoding="utf-8")
                self.assertEqual(got, json.loads(path.read_text(encoding="utf-8")))
                self.assertLessEqual(PRESENT[name], set(got["modules"]))
                self.assertFalse(ABSENT[name] & set(got["modules"]))

    def test_store_release_only_for_mobile(self):
        for name, product in PRODUCTS.items():
            phases = summary(product, self.cat)["rules_per_phase"]
            self.assertEqual("store-release" in phases, product["type"] == "mobile-app", name)
        static = summary(PRODUCTS["static-portfolio-in"], self.cat)["rules_per_phase"]
        self.assertFalse({"accounts", "payments", "admin"} & set(static))          # static sites skip these phases

    def test_every_row_has_phase_and_test(self):
        for name, product in PRODUCTS.items():
            block = plan.blocks(product, cat=self.cat)[0]["PRODUCTION_READINESS.md"]
            rows = plan._rows_of(block)
            self.assertTrue(rows, name)
            for rid, row in rows.items():
                self.assertNotIn(row["phase"], ("", "—"), rid)
                self.assertNotIn(row["test"], ("", "—"), rid)
                self.assertEqual(row["status"], "MISSING", rid)

    def test_legal_doc_carries_the_disclaimer(self):
        text = plan.blocks(PRODUCTS["d2c-store-in-cod-upi"], cat=self.cat)[0]["LEGAL_AND_POLICIES.md"]
        self.assertIn("Not legal advice", text)
        self.assertIn("PRIV-IN", text)

    def test_compress(self):
        self.assertEqual(plan.compress(["AUTH-01", "AUTH-02", "AUTH-03", "AUTH-05", "PRIV-IN-01", "PRIV-IN-02"]),
                         "AUTH-01–03, AUTH-05, PRIV-IN-01–02")


class ProjectFlow(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        base = Path(self.tmp.name)
        self.root = base / "shop"
        (self.root / ".git").mkdir(parents=True)
        (self.root / ".git" / "HEAD").write_text("ref: refs/heads/main\n")
        self.env = mock.patch.dict(os.environ, {"AGYLITE_HOME": str(base / "home")})
        self.env.start()
        self.p = ("--project", str(self.root))
        self.assertEqual(run_cli("project", "init", "--new", "--docs", *self.p)[0], 0)
        self.docs = self.root / "docs"

    def tearDown(self):
        self.env.stop()
        self.tmp.cleanup()

    def ok(self, *argv):
        code, out, err = run_cli(*argv, *self.p)
        self.assertEqual(code, 0, err)
        return out

    def snapshot(self):
        return {p.name: p.read_text(encoding="utf-8") for p in self.docs.glob("*.md")}

    def row(self, rid):
        return plan._rows_of((self.docs / "PRODUCTION_READINESS.md").read_text(encoding="utf-8"))[rid]

    def edit_row(self, rid, status, where, note):
        path = self.docs / "PRODUCTION_READINESS.md"
        text = path.read_text(encoding="utf-8")
        line = next(ln for ln in text.splitlines() if ln.startswith(f"| {rid} |"))
        cells = [c.strip() for c in line.strip("|").split("|")]
        cells[2], cells[3], cells[7] = status, where, note
        path.write_text(text.replace(line, "| " + " | ".join(cells) + " |"), encoding="utf-8")

    def test_needs_a_product(self):
        self.assertEqual(run_cli("production", "plan", *self.p)[0], 1)

    def test_preview_writes_nothing(self):
        self.ok("product", "set", "--type", "static-site", "--market", "IN")
        before = self.snapshot()
        self.assertIn("written: false", self.ok("production", "plan"))
        self.assertEqual(self.snapshot(), before)

    def test_write_is_stable_and_keeps_text_and_statuses(self):
        self.ok("product", "set", "--type", "ecommerce", "--facet", "accounts", "--market", "IN")
        sec = self.docs / "SECURITY.md"
        self.ok("production", "plan", "--write")
        sec.write_text("My own intro.\n\n" + sec.read_text(encoding="utf-8") + "\nMy own closing note.\n",
                       encoding="utf-8")
        first = self.snapshot()
        plan_text = (self.root / "docs" / "IMPLEMENTATION_PLAN.md").read_text(encoding="utf-8")
        self.assertIn("docs: []", self.ok("production", "plan", "--refresh"))     # second run changes nothing
        self.assertEqual(self.snapshot(), first)
        self.assertEqual((self.root / "docs" / "IMPLEMENTATION_PLAN.md").read_text(encoding="utf-8"), plan_text)
        self.assertTrue(sec.read_text(encoding="utf-8").startswith("My own intro."))
        self.assertIn("My own closing note.", sec.read_text(encoding="utf-8"))

        self.edit_row("SHOP-01", "DONE", "T-5.1", "checked by QA")
        self.ok("product", "set", "--facet", "accounts", "--facet", "ai")           # a facet is added
        self.ok("production", "plan", "--refresh")
        self.assertEqual({k: self.row("SHOP-01")[k] for k in ("status", "where", "note")},
                         {"status": "DONE", "where": "T-5.1", "note": "checked by QA"})
        self.assertEqual(self.row("AI-01")["status"], "MISSING")

        self.edit_row("AI-01", "IN_PROGRESS", "T-6.1", "—")
        self.ok("product", "set", "--facet", "accounts")                             # the facet is removed
        self.ok("production", "plan", "--refresh")
        ai = self.row("AI-01")
        self.assertEqual((ai["status"], ai["where"]), ("N/A", "T-6.1"))
        self.assertIn("not applicable (product changed on", ai["note"])
        again = self.snapshot()
        self.ok("production", "plan", "--refresh")
        self.assertEqual(self.snapshot(), again)                                     # N/A is not marked twice
        self.ok("product", "set", "--facet", "accounts", "--facet", "ai")
        self.ok("production", "plan", "--refresh")
        self.assertEqual(self.row("AI-01")["status"], "MISSING")                     # it applies again

    def test_plan_rows_join_phases_by_name_and_keep_status(self):
        plan_path = self.root / "docs" / "IMPLEMENTATION_PLAN.md"
        extra = ("## P2 · Accounts and billing\nStatus: PLANNED · Depends: P1 · Paths: — · Flags: — · Evidence: —\n"
                 "Objective: People sign in.\n\n| ID | Task | Status | Depends | Capabilities | Security | Design | "
                 "Testing | Acceptance |\n|---|---|---|---|---|---|---|---|---|\n\n"
                 "## P3 · After launch\nStatus: PLANNED · Depends: P2 · Paths: — · Flags: — · Evidence: —\n"
                 "Objective: Keep it running.\n\n| ID | Task | Status | Depends | Capabilities | Security | Design | "
                 "Testing | Acceptance |\n|---|---|---|---|---|---|---|---|---|\n\n")
        plan_path.write_text(plan_path.read_text(encoding="utf-8").replace("## Change history", extra + "## Change history"),
                             encoding="utf-8")
        self.ok("product", "set", "--type", "web-app", "--facet", "accounts", "--market", "IN")
        self.ok("production", "plan", "--write")
        text = plan_path.read_text(encoding="utf-8")
        self.assertRegex(text, r"\| T-1\.1 \| \[production\] Foundations rules:")
        self.assertRegex(text, r"\| T-2\.1 \| \[production\] Accounts rules:")
        self.assertRegex(text, r"\| T-3\.1 \| \[production\] After launch rules:")
        self.assertNotIn("Production: Accounts", text)
        self.assertNotIn("Production: After launch", text)
        self.assertIn("Production: Load test and launch", text)                      # no user phase named launch
        self.assertEqual(text.count("[production] Accounts rules:"), 2)              # the row and its history line
        self.ok("plan", "set-status", "T-2.1", "IN_PROGRESS")
        self.ok("product", "set", "--facet", "accounts", "--facet", "subscriptions")
        out = self.ok("production", "plan", "--refresh")
        self.assertIn("rule list updated", out)
        row = next(ln for ln in plan_path.read_text(encoding="utf-8").splitlines() if ln.startswith("| T-2.1 |"))
        self.assertIn("| IN_PROGRESS |", row)

    def test_init_docs_writes_the_block_for_a_stored_product(self):
        self.ok("product", "set", "--type", "static-site", "--market", "UK")
        for p in self.docs.glob("*.md"):
            p.unlink()
        self.ok("project", "init", "--docs", "--force")
        self.assertIn(plan.MARK_START, (self.docs / "PRODUCTION_READINESS.md").read_text(encoding="utf-8"))
        self.assertIn("static-site · UK", (self.docs / "SECURITY.md").read_text(encoding="utf-8"))

    def test_rules_command(self):
        self.assertIn("# SHOP — E-commerce store", self.ok("production", "rules", "--module", "SHOP"))
        self.assertEqual(run_cli("production", "rules", "--module", "NOPE", *self.p)[0], 2)
        self.ok("product", "set", "--type", "static-site", "--market", "IN")
        self.assertIn("SITE-01", self.ok("production", "rules"))

    # ── PP4: the launch gate ────────────────────────────────────────────────────────────────────────────────────
    def accept(self, rid, expiry, owner="Asha (owner)"):
        path = self.docs / "PRODUCTION_READINESS.md"
        text = path.read_text(encoding="utf-8")
        head = "| ID | Reason | Compensating control | Owner | Expiry |\n|---|---|---|---|---|\n"
        path.write_text(text.replace(head, head + f"| {rid} | launch first | manual review daily | {owner} | {expiry} |\n"),
                        encoding="utf-8")

    def test_status_gate(self):
        self.assertEqual(run_cli("production", "status", *self.p)[0], 1)              # no register yet
        self.ok("product", "set", "--type", "static-site", "--market", "IN")
        self.ok("production", "plan", "--write")
        rows = plan._rows_of((self.docs / "PRODUCTION_READINESS.md").read_text(encoding="utf-8"))
        blockers = [rid for rid, r in rows.items() if r["blocker"] == "Yes"]
        self.assertGreater(len(blockers), 1)
        code, out, _ = run_cli("production", "status", "--json", *self.p)
        self.assertEqual(code, 1)                                                     # open blockers → refused
        self.assertEqual(json.loads(out)["open_blockers"], len(blockers))
        for rid in blockers[1:]:
            self.edit_row(rid, "DONE", "T-1.1", "test passed")
        last = blockers[0]
        self.edit_row(last, "ACCEPTED", "—", "—")
        self.assertEqual(run_cli("production", "status", *self.p)[0], 1)              # ACCEPTED without the written line
        self.accept(last, "2020-01-01")
        code, out, _ = run_cli("production", "status", "--json", *self.p)
        self.assertEqual(code, 1)                                                     # expired acceptance
        self.assertIn("NOT VALID", out)
        self.accept(last, "2099-12-31", owner="—")
        self.assertEqual(run_cli("production", "status", *self.p)[0], 1)              # incomplete acceptance
        self.accept(last, "2099-12-31")
        code, out, _ = run_cli("production", "status", "--json", *self.p)
        self.assertEqual(code, 0, out)                                                # accepted in writing → allowed
        self.assertTrue(json.loads(out)["ready_to_launch"])
        self.ok("production", "plan", "--refresh")                                    # a refresh keeps the acceptance
        self.assertEqual(run_cli("production", "status", *self.p)[0], 0)

    def test_hook_sends_one_product_line_not_the_catalogue(self):
        from agylite.context import prompt_hook
        from agylite.project.identity import detect
        from agylite.context.budget import load_budgets
        project = detect(self.root)
        text = prompt_hook.compose("Is it production ready?", project, load_budgets(), root=None)["text"]
        self.assertIn("no product stored yet", text)
        self.ok("product", "set", "--type", "ecommerce", "--facet", "accounts", "--market", "IN")
        text = prompt_hook.compose("Is it production ready?", project, load_budgets(), root=None)["text"]
        self.assertEqual(sum("Production rules for this product (ecommerce · IN" in ln for ln in text.splitlines()), 1)
        self.assertIn("agylite production status", text)
        self.assertNotIn("SHOP-01", text)                                             # no rule text rides along
        self.assertLessEqual(len(text), load_budgets()["prompt_hook"]["max_chars"])


class Capability(unittest.TestCase):
    def test_guide_size_and_rule_pages_live_in_the_capability(self):
        base = Path(__file__).resolve().parents[1] / "capabilities" / "engineering" / "production-readiness"
        self.assertLessEqual(len((base / "GUIDE.md").read_bytes()), 6500)
        self.assertEqual(catalogue.PAGES_DIR, Path("capabilities/engineering/production-readiness/references"))
        self.assertTrue((base / "references" / "SHOP.md").is_file())


if __name__ == "__main__":
    unittest.main()
