"""Step 6, groups 2 and 3 (doc 26): AI systems, databases, running it and product parts lead with their one owner."""
import os
import sys
import unittest

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
sys.path.insert(0, ROOT_DIR)

from agylite.context import levels  # noqa: E402
from agylite.routing import ProjectFacts, Router  # noqa: E402

OWNERS = {   # request → (capability, the skill that leads; None = the capability's own lead)
    "Add a chatbot that answers from our help docs": ("engineering/rag", None),
    "Build a RAG pipeline over our PDFs": ("engineering/rag", None),
    "Our RAG answers are wrong, improve retrieval quality": ("engineering/ai-systems", "files/evals/skills/evaluate-rag"),
    "Set up evals for our LLM prompts": ("engineering/ai-systems", "files/evals/skills/evals-start"),
    "Build an AI agent that books meetings": ("engineering/ai-systems", "files/ecc/skills/agent-harness-construction"),
    "Reduce our OpenAI token costs": ("engineering/ai-systems", "files/ecc/skills/cost-aware-llm-pipeline"),
    "Process a 2 million token log with a recursive language model": ("engineering/rlm", None),
    "Store embeddings in pgvector and add semantic search": ("engineering/database", "files/pgaiguide/skills/pgvector-semantic-search"),
    "Design the database schema for orders and customers": ("engineering/database", "files/pgaiguide/skills/design-postgres-tables"),
    "Add an index to speed up this Postgres query": ("engineering/database", "files/ecc/skills/postgres-patterns"),
    "Tune MySQL indexes for the orders table": ("engineering/database", "files/ecc/skills/mysql-patterns"),
    "Write a Dockerfile for this app": ("engineering/release", "files/ecc/skills/docker-patterns"),
    "Deploy to Kubernetes with Helm": ("engineering/release", "files/ecc/skills/kubernetes-patterns"),
    "Set up CI/CD with GitHub Actions": ("engineering/release", "files/addy/skills/ci-cd-and-automation"),
    "Deploy my website": ("engineering/release", "files/ecc/skills/deployment-patterns"),
    "Add error monitoring and alerts": ("engineering/release", "files/addy/skills/observability-and-instrumentation"),
    "Track errors with Sentry": ("engineering/release", "files/addy/skills/observability-and-instrumentation"),
    "Send a welcome email when a user signs up": ("engineering/email", None),
    "Our emails are going to spam": ("engineering/email", None),
    "Translate the app into Spanish and Hindi": ("engineering/i18n", None),
    "Sync the missing translation keys in our locale files": ("engineering/i18n", "files/ecc/skills/i18n-sync"),
    "Add login with Google OAuth": ("engineering/auth", None),
    "Add JWT authentication to the API": ("engineering/auth", None),
    "Get the app into the App Store": ("engineering/app-store", None),
    "Make the app work offline": ("engineering/offline", None),
    # D-064
    "Add product analytics with PostHog": ("engineering/analytics", None),
    "Set up a conversion funnel for signup": ("engineering/analytics", None),
    "Track which features users use": ("engineering/analytics", None),
    "Write a privacy policy for the app": ("engineering/privacy", None),
    "Add a cookie consent banner": ("engineering/privacy", None),
    "Let users delete their account": ("engineering/privacy", None),
    "Let users export their data": ("engineering/privacy", None),
    "Our AWS costs are too high, cut them": ("engineering/cloud-cost", None),
    "Reduce our cloud bill": ("engineering/cloud-cost", None),
    "Set up a budget alert so we don't overspend": ("engineering/cloud-cost", None),
    "Write an incident runbook": ("engineering/incidents", None),
    "Write a postmortem for yesterday's outage": ("engineering/incidents", None),
    "Set up on-call for our team": ("engineering/incidents", None),
    "Add file uploads to S3": ("engineering/files", None),
    "Let users upload a profile photo": ("engineering/files", None),
    "Import customers from a CSV file": ("engineering/files", None),
    "Export the report as PDF": ("engineering/files", None),
    "Generate thumbnails for uploaded photos": ("engineering/files", None),
    "I have an idea for an app, help me figure out what to build": ("engineering/planning", None),
    # E1, E2 (paid ECC round, 2026-12-27)
    "Our support agent's triage step sends refund requests to the general queue. Make it route them to a new billing queue.":
        ("engineering/ai-systems", "files/ecc/skills/agentic-engineering"),
    "The chatbot keeps answering in English when the customer writes in Spanish. Change that.":
        ("engineering/ai-systems", "files/ecc/skills/agentic-engineering"),
    "Make our AI assistant escalate angry customers to a person":
        ("engineering/ai-systems", "files/ecc/skills/agentic-engineering"),
    "Our email classifier misroutes invoices to the spam folder":
        ("engineering/ai-systems", "files/ecc/skills/agentic-engineering"),
    "Update the triage prompt so urgent tickets go first":
        ("engineering/ai-systems", "files/ecc/skills/agentic-engineering"),
    "Users click 'New Email' and the compose window never opens. Audit the inbox buttons and fix what is broken.":
        ("engineering/debugging", "files/ecc/skills/click-path-audit"),
    "The Save button does nothing on the settings screen":
        ("engineering/debugging", "files/ecc/skills/click-path-audit"),
    "Nothing happens when I press Archive":
        ("engineering/debugging", "files/ecc/skills/click-path-audit"),
    "The filter dropdown doesn't close after picking an option":
        ("engineering/debugging", "files/ecc/skills/click-path-audit"),
    "the modal doesn't close when I click outside it":
        ("engineering/debugging", "files/ecc/skills/click-path-audit"),
    "Audit every button on the orders screen":
        ("engineering/debugging", "files/ecc/skills/click-path-audit"),
}

LOOK_ALIKES = {   # request → a capability that must stay out
    "Build a landing page for our AI agent startup": "engineering/ai-systems",
    "Design a landing page for a RAG product": "engineering/rag",
    "Fix the bug where login fails with an expired JWT": "engineering/auth",
    "Review our OAuth implementation for vulnerabilities": "engineering/auth",
    "Add a login form component": "engineering/auth",
    "Our docker build is failing": "engineering/release",
    "Write docs for the deployment process": "engineering/release",
    "Migrate the database schema to add a column": "engineering/database",
    "Draw an ERD of the database schema": "engineering/database",
    "Create a chart of offline sales": "engineering/offline",
    "Add a download on the App Store badge to the homepage": "engineering/app-store",
    "Build an analytics dashboard": "engineering/analytics",
    "Show my YouTube analytics": "engineering/analytics",
    "Track keyword rankings with Google Analytics": "engineering/analytics",
    "Track errors with Sentry": "engineering/analytics",
    "Build a landing page for a privacy startup": "engineering/privacy",
    "Design a pricing page for a cloud cost product": "engineering/production-readiness",
    "Reduce our OpenAI token costs": "engineering/cloud-cost",
    "Fix the bug where file upload fails": "engineering/files",
    "Is our upload endpoint secure": "engineering/files",
    "Harden the file upload endpoint": "engineering/files",
    "Export the deck as PDF": "engineering/files",
    "Compress images to speed up the page": "engineering/files",
    "Email the customer when a support agent replies to their ticket": "engineering/ai-systems",
}

HINT_LOOK_ALIKES = {   # request → a skill that must not lead
    "Show each agent's name and photo on the listing page": "agentic-engineering",
    "Parse the user agent's version string": "agentic-engineering",
    "Add a chatbot that answers from our help docs": "agentic-engineering",
    "Build an AI agent that books meetings": "agentic-engineering",
    "Set up evals for our LLM prompts": "agentic-engineering",
    "Add a button that opens the compose window": "click-path-audit",
    "Audit the button colors for contrast": "click-path-audit",
    "The Save button does nothing because the API returns a 500": "click-path-audit",
    "Fix the crash when the CSV is empty": "click-path-audit",
    "Clicking a row should never reload the page": "click-path-audit",
}


class TestProductOwners(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.router = Router()

    def route(self, request):
        return self.router.route(request, project=ProjectFacts(stage="existing"))

    def test_each_job_leads_with_its_owner(self):
        excluded = set(levels.route_excluded())
        for request, (capability, skill) in OWNERS.items():
            with self.subTest(request):
                route = self.route(request)
                self.assertIn(capability, route["whole_skills"])
                if skill and skill.endswith(("/agentic-engineering", "/click-path-audit")):   # the hook sends the first one
                    self.assertEqual(route["whole_skills"][0], capability)
                if skill and skill.endswith("/click-path-audit"):
                    self.assertEqual(route["change_type"], "BUG_FIX")
                self.assertFalse(route["unsure"])
                lead = route["skill_hints"].get(capability)
                self.assertEqual(lead, f"{skill}/SKILL.md" if skill else None)
                self.assertNotIn(lead, excluded)

    def test_look_alikes_stay_out(self):
        for request, capability in LOOK_ALIKES.items():
            with self.subTest(request):
                route = self.route(request)
                self.assertNotIn(capability, route["whole_skills"] + list(route["skill_hints"]))

    def test_eval_first_and_click_path_lead_only_their_own_job(self):
        for request, skill in HINT_LOOK_ALIKES.items():
            with self.subTest(request):
                self.assertFalse([h for h in self.route(request)["skill_hints"].values() if f"/{skill}/" in h])

    def test_input_words_do_not_pick_the_change_type(self):
        for request, change in (("Build a CLI tool that renames photos by date", "NEW_FEATURE"),
                                ("Build a Discord bot that answers questions from our docs", "NEW_FEATURE"),
                                ("Design the database schema for orders and customers", "FEATURE_CHANGE"),
                                ("Design the pricing table", "DESIGN_CHANGE"),
                                ("Rename the user service to account service", "REFACTOR")):
            with self.subTest(request):
                self.assertEqual(self.route(request)["change_type"], change)


if __name__ == "__main__":
    unittest.main()
