import unittest
import json
from app.app import create_app


class TestAPI(unittest.TestCase):
    def setUp(self):
        self.app = create_app()
        self.client = self.app.test_client()

    def test_health(self):
        resp = self.client.get("/health")
        self.assertEqual(resp.status_code, 200)
        data = json.loads(resp.data)
        self.assertEqual(data["status"], "healthy")

    def test_register_tool(self):
        resp = self.client.post("/api/tools", json={
            "name": "search", "description": "Search",
            "parameters": [{"name": "q", "type": "string", "description": "Query"}]
        })
        self.assertEqual(resp.status_code, 201)
        data = json.loads(resp.data)
        self.assertEqual(data["name"], "search")

    def test_register_tool_missing_name(self):
        resp = self.client.post("/api/tools", json={"description": "No name"})
        self.assertEqual(resp.status_code, 400)

    def test_list_tools(self):
        self.client.post("/api/tools", json={"name": "a", "description": "A"})
        resp = self.client.get("/api/tools")
        self.assertEqual(resp.status_code, 200)
        data = json.loads(resp.data)
        self.assertGreaterEqual(len(data), 1)

    def test_get_tool(self):
        resp = self.client.post("/api/tools", json={"name": "t", "description": "T"})
        tool_id = json.loads(resp.data)["id"]
        resp = self.client.get(f"/api/tools/{tool_id}")
        self.assertEqual(resp.status_code, 200)

    def test_get_tool_missing(self):
        resp = self.client.get("/api/tools/bad")
        self.assertEqual(resp.status_code, 404)

    def test_delete_tool(self):
        resp = self.client.post("/api/tools", json={"name": "d", "description": "D"})
        tool_id = json.loads(resp.data)["id"]
        resp = self.client.delete(f"/api/tools/{tool_id}")
        self.assertEqual(resp.status_code, 204)

    def test_execute(self):
        resp = self.client.post("/api/tools", json={"name": "run", "description": "R"})
        tool_id = json.loads(resp.data)["id"]
        resp = self.client.post("/api/execute", json={"tool_id": tool_id, "args": {}})
        self.assertEqual(resp.status_code, 200)
        data = json.loads(resp.data)
        self.assertEqual(data["status"], "success")

    def test_execute_missing_tool_id(self):
        resp = self.client.post("/api/execute", json={})
        self.assertEqual(resp.status_code, 400)

    def test_create_plan(self):
        self.client.post("/api/tools", json={"name": "search", "description": "Search"})
        resp = self.client.post("/api/plan", json={"query": "search for data"})
        self.assertEqual(resp.status_code, 200)
        data = json.loads(resp.data)
        self.assertIn("steps", data)

    def test_create_plan_missing_query(self):
        resp = self.client.post("/api/plan", json={})
        self.assertEqual(resp.status_code, 400)

    def test_stats(self):
        resp = self.client.get("/api/stats")
        self.assertEqual(resp.status_code, 200)
        data = json.loads(resp.data)
        self.assertIn("total_tools", data)

    def test_validate_args(self):
        resp = self.client.post("/api/tools", json={
            "name": "t", "description": "T",
            "parameters": [{"name": "q", "type": "string", "description": "Q"}]
        })
        tool_id = json.loads(resp.data)["id"]
        resp = self.client.post(f"/api/tools/{tool_id}/validate", json={"args": {"q": "hello"}})
        self.assertEqual(resp.status_code, 200)
        data = json.loads(resp.data)
        self.assertTrue(data["valid"])

    def test_list_executions(self):
        resp = self.client.get("/api/executions")
        self.assertEqual(resp.status_code, 200)

    def test_list_plans(self):
        resp = self.client.get("/api/plans")
        self.assertEqual(resp.status_code, 200)


if __name__ == "__main__":
    unittest.main()
