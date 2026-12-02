"""PP2: product detector, `agylite product` state and the production intake questions."""
import contextlib
import io
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from agylite.cli import main
from agylite.production import catalogue, detect, intake
from agylite.project import questions

PROFILES = catalogue.load()["profiles"]

# (pitch, type, also, facets that must be present, markets, unknown)
PITCHES = [
    ("A landing page for my bakery", "static-site", [], [], [], ["markets"]),
    ("Personal portfolio site to show my design work", "static-site", [], [], [], ["markets"]),
    ("A docs site for our open source library", "static-site", [], [], [], ["markets"]),
    ("A one-pager brochure for my consulting firm in the UK", "static-site", [], [], ["UK"], []),
    ("A shop-window portfolio for my photography", "static-site", [], [], [], ["markets"]),          # trap: not a shop
    ("A website for my business that sells nothing, just info, in America", "static-site", [], [], ["US"], []),
    ("A blog with a CMS where I publish articles and a newsletter", "content-site", [], ["admin", "email-sending"], [],
     ["markets", "payments"]),
    ("A news site for local stories in Germany", "content-site", [], [], ["EU"], ["payments"]),
    ("A community forum where users post reviews and comments", "content-site", [], ["ugc"], [], ["markets", "payments"]),
    ("A SaaS dashboard where users can sign in and track invoices, monthly plans, US customers", "web-app", [],
     ["accounts", "subscriptions"], ["US"], []),
    ("An internal tool for our warehouse staff, free for employees", "web-app", [], ["admin"], [], ["markets"]),
    ("A booking system for yoga classes in India with UPI payments", "web-app", [], ["payments-one-time"], ["IN"], []),
    ("A telehealth web app for doctors and patients", "web-app", [], ["regulated"], [], ["markets", "payments"]),
    ("A multiplayer real-time quiz web app", "web-app", [], ["realtime"], [], ["markets", "payments"]),
    ("An offline-first PWA web app for field inspections", "web-app", [], ["offline"], [], ["markets", "payments"]),
    ("A web app that lets users upload photos and videos", "web-app", [], ["accounts", "uploads"], [],
     ["markets", "payments"]),
    ("A SaaS with SSO for organisations and a public API for customers", "web-app", ["api-service"],
     ["b2b", "public-api"], [], ["markets", "payments"]),
    ("An AI chatbot SaaS for teams, monthly plans, EU and UK", "web-app", [], ["ai", "subscriptions", "b2b"],
     ["EU", "UK"], []),
    ("Build an online store for handmade soaps in India with COD and UPI", "ecommerce", [], [], ["IN"], []),
    ("An e-commerce shop selling t-shirts worldwide with a cart and checkout", "ecommerce", [], ["payments-one-time"],
     ["global"], []),
    ("Sell digital downloads (ebooks) to customers in the EU", "ecommerce", [], [], ["EU"], []),
    ("A D2C store for coffee beans, prices in ₹", "ecommerce", [], [], ["IN"], []),
    ("An online store with an admin panel for staff, in Europe, prices in €", "ecommerce", [], ["admin"], ["EU"], []),
    ("A store app for Android to sell groceries in India", "ecommerce", ["mobile-app"], [], ["IN"], []),
    ("A marketplace where sellers list crafts and we take a commission", "marketplace", [], [], [], ["markets"]),
    ("Like Etsy for vintage furniture, vendors across the UK", "marketplace", [], [], ["UK"], []),
    ("An Android and iOS app for tracking workouts, monthly subscription, US and India", "mobile-app", [],
     ["subscriptions"], ["IN", "US"], []),
    ("A Flutter mobile app for kids to learn maths, sold on the Play Store", "mobile-app", [], ["children"], [],
     ["markets", "payments"]),
    ("An iPhone app that uses GPS to find nearby cafes", "mobile-app", [], ["location"], [], ["markets", "payments"]),
    ("A web app with Android and iOS apps for booking tutors", "web-app", ["mobile-app"], [], [],
     ["markets", "payments"]),                                                                    # a mix
    ("A public REST API for currency rates; developers can call it with keys", "api-service", [], [], [],
     ["markets", "payments"]),
    ("A GraphQL API for partners with webhooks for customers", "api-service", [], [], [], ["markets", "payments"]),
    ("A CLI tool to rename files", "cli-or-library", [], [], [], []),
    ("A web app to help us plan trips with friends", "web-app", [], [], [], ["markets", "payments"]),  # "us" is not the US
    ("An npm package for date formatting", "cli-or-library", [], [], [], []),
    ("A Chrome add-on that blocks trackers", "browser-extension", [], [], [], ["markets"]),
    ("A browser extension that summarizes pages with AI", "browser-extension", [], ["ai"], [], ["markets"]),
    ("A tool that connects YouTube and posts shorts for the user", None, [], ["video-publishing"], [],
     ["type", "markets"]),
    ("An app to store my notes", None, [], [], [], ["type", "markets"]),                         # trap: not e-commerce
    ("An app for my gym", None, [], [], [], ["type", "markets"]),                                # asks web or mobile
    ("Store and sync files for my team", None, [], ["uploads"], [], ["type", "markets"]),
    ("Something to manage my recipes", None, [], [], [], ["type", "markets"]),
    ("Chat with your docs: a knowledge base with vector search for companies", None, [], ["rag", "b2b"], [],
     ["type", "markets"]),
]


def run_cli(*argv):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = main(list(argv))
    return code, out.getvalue(), err.getvalue()


class Pitches(unittest.TestCase):
    def test_pitches(self):
        self.assertGreaterEqual(len(PITCHES), 40)
        for pitch, typ, also, facets, markets, unknown in PITCHES:
            with self.subTest(pitch):
                got = detect.classify(pitch, profiles=PROFILES)
                self.assertEqual(got["type"], typ)
                self.assertEqual(got["also"], also)
                self.assertLessEqual(set(facets), set(got["facets"]))
                self.assertEqual(sorted(got["markets"]), sorted(markets))
                self.assertEqual(got["unknown"], unknown)
                self.assertEqual(got["confidence"] == "low", typ is None)

    def test_every_type_facet_and_market_is_covered(self):
        got = [detect.classify(p, profiles=PROFILES) for p, *_ in PITCHES]
        self.assertEqual({g["type"] for g in got} - {None}, set(PROFILES["types"]))
        markets = {m for g in got for m in g["markets"]}
        self.assertEqual(markets, set(PROFILES["markets"]))

    def test_every_facet_has_a_working_word(self):
        for facet, spec in PROFILES["facets"].items():
            with self.subTest(facet):
                self.assertIn(facet, detect.classify(f"it has {spec['words'][0]}", profiles=PROFILES)["facets"])

    def test_evidence_names_the_signal(self):
        got = detect.classify("an online store in India", profiles=PROFILES)
        self.assertIn({"field": "type", "value": "ecommerce", "signal": "online store", "source": "request"},
                      got["evidence"])

    def test_check_and_line(self):
        self.assertEqual(detect.check({"type": "ecommerce", "markets": ["IN"]}, PROFILES), [])
        self.assertTrue(detect.check({"type": "shop", "facets": ["nope"]}, PROFILES))
        self.assertTrue(detect.check({"markets": ["IN"]}, PROFILES))
        self.assertEqual(detect.line({"type": "ecommerce", "also": ["mobile-app"], "markets": ["IN"], "facets": []}),
                         "ecommerce +mobile-app · IN · no facets")


class RepoMarkers(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def classify(self, request=""):
        return detect.classify(request, self.root, profiles=PROFILES)

    def test_expo_app_with_razorpay(self):
        (self.root / "package.json").write_text(json.dumps({"dependencies": {"expo": "1", "razorpay": "2"}}))
        (self.root / "app.json").write_text("{}")
        got = self.classify()
        self.assertEqual((got["type"], got["markets"]), ("mobile-app", ["IN"]))
        self.assertIn({"field": "market", "value": "IN", "signal": "package.json:razorpay", "source": "repo"},
                      got["evidence"])

    def test_native_folders_and_flutter(self):
        (self.root / "android").mkdir()
        self.assertEqual(self.classify()["type"], "mobile-app")
        (self.root / "android").rmdir()
        (self.root / "pubspec.yaml").write_text("name: x\n")
        self.assertEqual(self.classify()["type"], "mobile-app")

    def test_xcodeproj_glob(self):
        (self.root / "Demo.xcodeproj").mkdir()
        self.assertEqual(self.classify()["type"], "mobile-app")

    def test_extension_manifest_needs_manifest_version(self):
        (self.root / "manifest.json").write_text('{"name": "pwa"}')
        self.assertIsNone(self.classify()["type"])
        (self.root / "manifest.json").write_text('{"manifest_version": 3}')
        self.assertEqual(self.classify()["type"], "browser-extension")

    def test_openapi_and_ai_sdk(self):
        (self.root / "openapi.yaml").write_text("openapi: 3.1.0\n")
        (self.root / "package.json").write_text(json.dumps({"dependencies": {"@anthropic-ai/sdk": "1"}}))
        got = self.classify()
        self.assertEqual(got["type"], "api-service")
        self.assertIn("ai", got["facets"])

    def test_dependency_must_be_a_dependency_not_text(self):
        (self.root / "package.json").write_text(json.dumps({"description": "razorpay clone"}))
        self.assertEqual(self.classify()["markets"], [])

    def test_request_and_repo_combine(self):
        (self.root / "ios").mkdir()
        got = self.classify("add a settings page to our web app")
        self.assertEqual((got["type"], got["also"]), ("web-app", ["mobile-app"]))


class Intake(unittest.TestCase):
    def setUp(self):
        self.bank = questions.load_bank()

    def ids(self, request, product, stage="existing", answers=None, decided=()):
        bank = {**self.bank, "questions": self.bank["questions"] + intake.decision_questions(product, decided)}
        ask, skipped = questions.next_questions(bank, request, stage=stage, answers=answers, product=product, limit=50)
        return [q["id"] for q in ask], skipped

    def test_bank_valid(self):
        self.assertEqual(questions.validate_bank(self.bank), [])

    def test_product_question_only_when_unknown(self):
        unknown = detect.classify("An app for my gym", profiles=PROFILES)
        ask, _ = self.ids("An app for my gym", unknown, stage="new")
        self.assertIn("product", ask)
        known = {"type": "web-app", "also": [], "facets": [], "markets": ["IN"], "unknown": []}
        ask, _ = self.ids("An app for my gym", known, stage="new", answers={"product-goal": "x"})
        self.assertNotIn("product", ask)

    def test_product_question_is_asked_once(self):
        unknown = detect.classify("An app for my gym", profiles=PROFILES)
        ask, skipped = self.ids("An app for my gym", unknown, stage="new", answers={"product": "web-app · IN"})
        self.assertNotIn("product", ask)
        self.assertEqual(skipped["product"], "answered")

    def test_type_questions_follow_the_type(self):
        shop = {"type": "ecommerce", "also": [], "facets": [], "markets": ["IN"], "unknown": []}
        ask, _ = self.ids("", shop)
        self.assertIn("shop-setup", ask)
        self.assertIn("payments", ask)
        self.assertNotIn("mobile-setup", ask)
        self.assertNotIn("marketplace-setup", ask)
        site = {"type": "static-site", "also": [], "facets": [], "markets": ["UK"], "unknown": []}
        ask, _ = self.ids("", site)
        self.assertIn("site-setup", ask)
        self.assertNotIn("shop-setup", ask)
        cli = {"type": "cli-or-library", "also": [], "facets": [], "markets": [], "unknown": []}
        self.assertNotIn("launch-basics", self.ids("", cli)[0])

    def test_decision_questions_from_the_catalogue(self):
        subs = {"type": "web-app", "also": [], "facets": ["accounts", "subscriptions"], "markets": [], "unknown": []}
        ask, _ = self.ids("", subs)
        for key in ("refund-rule", "trial-rule", "grace-period", "session-lengths"):
            self.assertIn(key, ask)
        ask, _ = self.ids("", {**subs, "markets": ["EU"]}, decided={"refund-rule"})
        self.assertNotIn("refund-rule", ask)     # logged decision: never asked again
        self.assertNotIn("gdpr-scope", ask)      # the stored markets answer it
        site = {"type": "static-site", "also": [], "facets": [], "markets": ["IN"], "unknown": []}
        self.assertNotIn("refund-rule", self.ids("", site)[0])

    def test_decision_question_names_its_command(self):
        qs = intake.decision_questions({"type": "web-app", "facets": ["accounts"], "markets": ["IN"]})
        by = {q["id"]: q for q in qs}
        self.assertIn("--kind security --topic session-lengths", by["session-lengths"]["answer_with"])


class ProductCli(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        base = Path(self.tmp.name)
        self.root = base / "proj"
        (self.root / ".git").mkdir(parents=True)
        (self.root / ".git" / "HEAD").write_text("ref: refs/heads/main\n")
        self.env = mock.patch.dict(os.environ, {"AGYLITE_HOME": str(base / "home")})
        self.env.start()
        self.p = ("--project", str(self.root))

    def tearDown(self):
        self.env.stop()
        self.tmp.cleanup()

    def cli(self, *argv):
        code, out, err = run_cli(*argv, *self.p, "--json")
        self.assertEqual(code, 0, err)
        return json.loads(out)

    def test_detect_before_init_stores_nothing(self):
        self.assertFalse(self.cli("product", "detect", "an online store in India")["stored"])

    def test_detect_set_show_and_questions(self):
        self.assertEqual(run_cli("project", "init", "--new", *self.p)[0], 0)
        ask = self.cli("project", "questions", "An app for my gym")["ask"]
        self.assertEqual([q["id"] for q in ask if q["id"] == "product"], ["product"])
        self.assertIn("agylite product set", next(q for q in ask if q["id"] == "product")["answer_with"])
        out = self.cli("product", "detect", "An online store for soaps in India")
        self.assertTrue(out["stored"])
        shown = self.cli("product", "show")
        self.assertEqual((shown["product"]["type"], shown["product"]["source"]), ("ecommerce", "detected"))
        code, out, err = run_cli("state", *self.p)
        self.assertIn("product: ecommerce · IN", out)
        code, _, err = run_cli("product", "set", "--type", "shop", *self.p)
        self.assertEqual(code, 2)
        self.assertIn("unknown type 'shop'", err)
        out = self.cli("product", "set", "--also", "mobile-app", "--market", "IN", "--market", "US")
        self.assertEqual(out["line"], "ecommerce +mobile-app · IN, US · no facets")
        kept = self.cli("product", "detect", "a landing page")
        self.assertFalse(kept["stored"])         # the user's answer is never overwritten
        self.assertEqual(self.cli("product", "show")["product"]["type"], "ecommerce")
        ask = self.cli("project", "questions", "An app for my gym")
        self.assertNotIn("product", [q["id"] for q in ask["ask"]])
        self.assertIn("mobile-setup", [q["id"] for q in ask["ask"]] + list(ask["not_asked"]))

    def test_existing_project_change_is_not_blocked_by_the_intake(self):
        self.assertEqual(run_cli("project", "init", "--existing", *self.p)[0], 0)
        ask = self.cli("project", "questions", "fix the footer link")["ask"]
        self.assertNotIn("product", [q["id"] for q in ask])


if __name__ == "__main__":
    unittest.main()
