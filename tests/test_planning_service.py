import unittest
from app.services.tool_service import ToolService
from app.services.planning_service import PlanningService
from app.clients.claude_client import MockClaudeClient


class TestPlanningService(unittest.TestCase):
    def setUp(self):
        self.ts = ToolService()
        self.client = MockClaudeClient()
        self.ps = PlanningService(self.ts, self.client)

    def test_create_plan_with_matching_tools(self):
        self.ts.register("search", "Search the web for information", [{"name": "q", "type": "string", "description": "Query"}])
        self.ts.register("summarize", "Summarize text content", [{"name": "text", "type": "string", "description": "Text"}])
        plan = self.ps.create_plan("search for AI news")
        self.assertIsNotNone(plan.id)
        self.assertGreater(len(plan.steps), 0)

    def test_create_plan_no_tools(self):
        plan = self.ps.create_plan("do something")
        self.assertEqual(len(plan.steps), 0)

    def test_create_plan_fallback(self):
        self.ts.register("generic", "Generic tool", [])
        plan = self.ps.create_plan("xyz abc 123")
        self.assertEqual(len(plan.steps), 1)

    def test_plan_steps_have_reasoning(self):
        self.ts.register("analyze", "Analyze data", [])
        plan = self.ps.create_plan("analyze the data")
        for step in plan.steps:
            self.assertIsNotNone(step.reasoning)
            self.assertNotEqual(step.reasoning, "")

    def test_get_plan(self):
        self.ts.register("t", "T", [])
        plan = self.ps.create_plan("test query")
        found = self.ps.get_plan(plan.id)
        self.assertIsNotNone(found)
        self.assertEqual(found.query, "test query")

    def test_get_plan_missing(self):
        self.assertIsNone(self.ps.get_plan("x"))

    def test_list_plans(self):
        self.ts.register("t", "T", [])
        self.ps.create_plan("q1")
        self.ps.create_plan("q2")
        self.assertEqual(len(self.ps.list_plans()), 2)

    def test_count(self):
        self.ts.register("t", "T", [])
        self.ps.create_plan("q1")
        self.assertEqual(self.ps.count(), 1)

    def test_plan_to_dict(self):
        self.ts.register("search", "Search tool", [])
        plan = self.ps.create_plan("search something")
        d = plan.to_dict()
        self.assertIn("id", d)
        self.assertIn("steps", d)
        self.assertIn("query", d)

    def test_multiple_matching_tools(self):
        self.ts.register("search_web", "Search the web", [])
        self.ts.register("search_db", "Search the database", [])
        plan = self.ps.create_plan("search for records")
        self.assertEqual(len(plan.steps), 2)


if __name__ == "__main__":
    unittest.main()
