"""Step 6, group 1 (doc 26): each backend-at-scale job leads with its one owner skill."""
import os
import sys
import unittest

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
sys.path.insert(0, ROOT_DIR)

from agylite.context import levels  # noqa: E402
from agylite.routing import ProjectFacts, Router  # noqa: E402

OWNERS = {   # request → the sysdesign block that leads
    "Design a system that handles 10 million users": "system-design",
    "Design the architecture for a ride sharing backend": "system-design",
    "Split our monolith into microservices": "service-decomposition",
    "Add a load balancer in front of our API servers": "load-balancing",
    "How do we scale this API to 100k requests per second": "scaling-evolution",
    "Add a RabbitMQ queue for emails": "messaging-streaming",
    "Add a cron job to clean up old sessions": "task-scheduling",
    "The queue worker processes some jobs twice": "task-scheduling",
}


class TestBackendOwners(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.router = Router()

    def route(self, request):
        return self.router.route(request, project=ProjectFacts(stage="existing"))

    def test_each_job_leads_with_its_owner(self):
        excluded = set(levels.route_excluded())
        for request, block in OWNERS.items():
            with self.subTest(request):
                route = self.route(request)
                lead = route["skill_hints"].get(route["whole_skills"][0])
                self.assertEqual(lead, f"files/sysdesign/skills/{block}/SKILL.md")
                self.assertNotIn(lead, excluded)

    def test_realtime_leads_live_features(self):
        for request in ("Add live chat with WebSockets", "Show order status updates in real time"):
            with self.subTest(request):
                self.assertEqual(self.route(request)["whole_skills"][0], "engineering/realtime")

    def test_ordinary_backend_work_keeps_its_skill(self):
        for request in ("Add a webhook endpoint", "Build a REST endpoint for orders", "Improve the architecture of this repo"):
            with self.subTest(request):
                self.assertEqual(self.route(request)["skill_hints"], {})

    def test_look_alikes_do_not_load_a_backend_skill(self):
        for request, lead in (("Design a design system for our app", "design/design-system"),
                              ("Run the tests in the background", "testing/strategy"),
                              ("Review our microservices code", None), ("Support 3 users per workspace", None)):
            with self.subTest(request):
                route = self.route(request)
                self.assertEqual(route["skill_hints"], {})
                if lead:
                    self.assertEqual(route["whole_skills"][0], lead)


if __name__ == "__main__":
    unittest.main()
