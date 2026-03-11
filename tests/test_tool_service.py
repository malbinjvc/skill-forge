import unittest
from app.services.tool_service import ToolService


class TestToolService(unittest.TestCase):
    def setUp(self):
        self.svc = ToolService()

    def test_register(self):
        tool = self.svc.register("search", "Search the web", [{"name": "query", "type": "string", "description": "Search query"}])
        self.assertIsNotNone(tool.id)
        self.assertEqual(tool.name, "search")

    def test_get(self):
        tool = self.svc.register("calc", "Calculator", [{"name": "expr", "type": "string", "description": "Expression"}])
        found = self.svc.get(tool.id)
        self.assertIsNotNone(found)
        self.assertEqual(found.name, "calc")

    def test_get_missing(self):
        self.assertIsNone(self.svc.get("x"))

    def test_get_by_name(self):
        self.svc.register("lookup", "Lookup tool", [])
        found = self.svc.get_by_name("lookup")
        self.assertIsNotNone(found)

    def test_get_by_name_missing(self):
        self.assertIsNone(self.svc.get_by_name("nope"))

    def test_list(self):
        self.svc.register("a", "A", [])
        self.svc.register("b", "B", [])
        self.assertEqual(len(self.svc.list()), 2)

    def test_list_by_tag(self):
        self.svc.register("a", "A", [], tags=["ml"])
        self.svc.register("b", "B", [], tags=["web"])
        ml = self.svc.list(tag="ml")
        self.assertEqual(len(ml), 1)
        self.assertEqual(ml[0].name, "a")

    def test_list_by_status(self):
        t = self.svc.register("a", "A", [])
        self.svc.update_status(t.id, "disabled")
        self.svc.register("b", "B", [])
        active = self.svc.list(status="active")
        self.assertEqual(len(active), 1)

    def test_delete(self):
        tool = self.svc.register("del", "Delete me", [])
        self.assertTrue(self.svc.delete(tool.id))
        self.assertIsNone(self.svc.get(tool.id))

    def test_delete_missing(self):
        self.assertFalse(self.svc.delete("x"))

    def test_update_status(self):
        tool = self.svc.register("t", "T", [])
        updated = self.svc.update_status(tool.id, "disabled")
        self.assertEqual(updated.status.value, "disabled")

    def test_update_status_missing(self):
        self.assertIsNone(self.svc.update_status("x", "active"))

    def test_validate_args_valid(self):
        tool = self.svc.register("t", "T", [{"name": "q", "type": "string", "description": "Q"}])
        valid, err = self.svc.validate_args(tool.id, {"q": "hello"})
        self.assertTrue(valid)
        self.assertEqual(err, "")

    def test_validate_args_missing_required(self):
        tool = self.svc.register("t", "T", [{"name": "q", "type": "string", "description": "Q", "required": True}])
        valid, err = self.svc.validate_args(tool.id, {})
        self.assertFalse(valid)
        self.assertIn("Missing", err)

    def test_validate_args_unknown_param(self):
        tool = self.svc.register("t", "T", [{"name": "q", "type": "string", "description": "Q"}])
        valid, err = self.svc.validate_args(tool.id, {"q": "x", "unknown": "y"})
        self.assertFalse(valid)
        self.assertIn("Unknown", err)

    def test_validate_missing_tool(self):
        valid, err = self.svc.validate_args("x", {})
        self.assertFalse(valid)

    def test_count(self):
        self.svc.register("a", "A", [])
        self.svc.register("b", "B", [])
        self.assertEqual(self.svc.count(), 2)

    def test_tool_to_dict(self):
        tool = self.svc.register("t", "desc", [{"name": "p", "type": "string", "description": "d"}], tags=["ai"])
        d = tool.to_dict()
        self.assertEqual(d["name"], "t")
        self.assertEqual(d["tags"], ["ai"])
        self.assertEqual(len(d["parameters"]), 1)

    def test_register_with_version(self):
        tool = self.svc.register("t", "T", [], version="2.0.0")
        self.assertEqual(tool.version, "2.0.0")

    def test_optional_param_not_required(self):
        tool = self.svc.register("t", "T", [{"name": "opt", "type": "string", "description": "O", "required": False}])
        valid, _ = self.svc.validate_args(tool.id, {})
        self.assertTrue(valid)


if __name__ == "__main__":
    unittest.main()
