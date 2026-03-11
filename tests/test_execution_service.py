import unittest
from app.services.tool_service import ToolService
from app.services.execution_service import ExecutionService


class TestExecutionService(unittest.TestCase):
    def setUp(self):
        self.ts = ToolService()
        self.es = ExecutionService(self.ts)

    def test_execute_success(self):
        tool = self.ts.register("calc", "Calculator", [{"name": "expr", "type": "string", "description": "E"}])
        result = self.es.execute(tool.id, {"expr": "2+2"})
        self.assertEqual(result.status.value, "success")
        self.assertIsNotNone(result.output)

    def test_execute_missing_tool(self):
        result = self.es.execute("bad", {})
        self.assertEqual(result.status.value, "failed")
        self.assertIn("not found", result.error)

    def test_execute_invalid_args(self):
        tool = self.ts.register("t", "T", [{"name": "q", "type": "string", "description": "Q"}])
        result = self.es.execute(tool.id, {"bad_param": "x"})
        self.assertEqual(result.status.value, "failed")

    def test_execute_with_custom_executor(self):
        tool = self.ts.register("add", "Add numbers", [
            {"name": "a", "type": "number", "description": "A"},
            {"name": "b", "type": "number", "description": "B"},
        ])
        self.es.register_executor("add", lambda args: args["a"] + args["b"])
        result = self.es.execute(tool.id, {"a": 3, "b": 4})
        self.assertEqual(result.status.value, "success")
        self.assertEqual(result.output, 7)

    def test_execute_with_retry(self):
        tool = self.ts.register("flaky", "Flaky tool", [{"name": "x", "type": "string", "description": "X"}])
        call_count = [0]

        def flaky_executor(args):
            call_count[0] += 1
            if call_count[0] < 3:
                raise RuntimeError("Temporary failure")
            return "success"

        self.es.register_executor("flaky", flaky_executor)
        result = self.es.execute(tool.id, {"x": "test"}, max_retries=3)
        self.assertEqual(result.status.value, "success")

    def test_execute_retry_exhausted(self):
        tool = self.ts.register("fail", "Always fails", [{"name": "x", "type": "string", "description": "X"}])
        self.es.register_executor("fail", lambda _: (_ for _ in ()).throw(RuntimeError("fail")))
        result = self.es.execute(tool.id, {"x": "test"}, max_retries=1)
        self.assertEqual(result.status.value, "failed")

    def test_execute_chain_success(self):
        t1 = self.ts.register("step1", "Step 1", [{"name": "input", "type": "string", "description": "I"}])
        t2 = self.ts.register("step2", "Step 2", [{"name": "input", "type": "string", "description": "I"}])
        chain = self.es.execute_chain("test chain", [
            {"tool_id": t1.id, "args": {"input": "data"}},
            {"tool_id": t2.id, "args": {"input": "more data"}},
        ])
        self.assertEqual(chain.status.value, "success")
        self.assertEqual(len(chain.results), 2)

    def test_execute_chain_failure_stops(self):
        t1 = self.ts.register("good", "Good", [{"name": "x", "type": "string", "description": "X"}])
        chain = self.es.execute_chain("fail chain", [
            {"tool_id": "bad_id", "args": {}},
            {"tool_id": t1.id, "args": {"x": "y"}},
        ])
        self.assertEqual(chain.status.value, "failed")
        self.assertEqual(len(chain.results), 1)

    def test_get_result(self):
        tool = self.ts.register("t", "T", [])
        result = self.es.execute(tool.id, {})
        found = self.es.get_result(result.id)
        self.assertIsNotNone(found)

    def test_get_result_missing(self):
        self.assertIsNone(self.es.get_result("x"))

    def test_list_results(self):
        tool = self.ts.register("t", "T", [])
        self.es.execute(tool.id, {})
        self.es.execute(tool.id, {})
        self.assertEqual(len(self.es.list_results()), 2)

    def test_get_chain(self):
        t = self.ts.register("t", "T", [])
        chain = self.es.execute_chain("c", [{"tool_id": t.id, "args": {}}])
        found = self.es.get_chain(chain.id)
        self.assertIsNotNone(found)

    def test_result_to_dict(self):
        tool = self.ts.register("t", "T", [])
        result = self.es.execute(tool.id, {})
        d = result.to_dict()
        self.assertIn("id", d)
        self.assertIn("status", d)

    def test_chain_to_dict(self):
        t = self.ts.register("t", "T", [])
        chain = self.es.execute_chain("c", [{"tool_id": t.id, "args": {}}])
        d = chain.to_dict()
        self.assertIn("results", d)

    def test_duration_tracked(self):
        tool = self.ts.register("t", "T", [])
        result = self.es.execute(tool.id, {})
        self.assertGreaterEqual(result.duration_ms, 0)

    def test_counts(self):
        tool = self.ts.register("t", "T", [])
        self.es.execute(tool.id, {})
        self.es.execute_chain("c", [{"tool_id": tool.id, "args": {}}])
        self.assertGreaterEqual(self.es.result_count(), 2)
        self.assertEqual(self.es.chain_count(), 1)


if __name__ == "__main__":
    unittest.main()
