import unittest
from app.clients.claude_client import MockClaudeClient


class TestMockClaudeClient(unittest.TestCase):
    def setUp(self):
        self.client = MockClaudeClient()

    def test_complete(self):
        resp = self.client.complete("Hello", "claude")
        self.assertIsNotNone(resp)
        self.assertGreater(len(resp), 0)

    def test_summarize_response(self):
        resp = self.client.complete("Please summarize this text", "claude")
        self.assertIn("summary", resp.lower())

    def test_analyze_response(self):
        resp = self.client.complete("Analyze the data", "claude")
        self.assertIn("analysis", resp.lower())

    def test_plan_response(self):
        resp = self.client.complete("Create a plan for this", "claude")
        self.assertIn("step", resp.lower())

    def test_token_count(self):
        count = self.client.token_count("hello world test string")
        self.assertGreater(count, 0)

    def test_call_count(self):
        self.client.complete("a", "m")
        self.client.complete("b", "m")
        self.assertEqual(self.client.get_call_count(), 2)

    def test_set_response(self):
        self.client.set_response("custom", "My custom output")
        resp = self.client.complete("This is a custom query", "m")
        self.assertEqual(resp, "My custom output")

    def test_reset(self):
        self.client.complete("a", "m")
        self.client.reset()
        self.assertEqual(self.client.get_call_count(), 0)

    def test_default_response(self):
        resp = self.client.complete("xyz123", "m")
        self.assertIn("Processed", resp)

    def test_extract_response(self):
        resp = self.client.complete("Extract entities from text", "claude")
        self.assertIn("extract", resp.lower())


if __name__ == "__main__":
    unittest.main()
