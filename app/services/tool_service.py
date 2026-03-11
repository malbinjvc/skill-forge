from app.models import Tool, ToolParameter, ToolStatus


class ToolService:
    def __init__(self):
        self._tools: dict[str, Tool] = {}

    def register(self, name: str, description: str, parameters: list[dict],
                 returns: str = "string", tags: list[str] | None = None, version: str = "1.0.0") -> Tool:
        params = [ToolParameter(
            name=p["name"], type=p.get("type", "string"),
            description=p.get("description", ""), required=p.get("required", True),
            default=p.get("default")
        ) for p in parameters]
        tool = Tool(name=name, description=description, parameters=params,
                    returns=returns, tags=tags or [], version=version)
        self._tools[tool.id] = tool
        return tool

    def get(self, tool_id: str) -> Tool | None:
        return self._tools.get(tool_id)

    def get_by_name(self, name: str) -> Tool | None:
        for t in self._tools.values():
            if t.name == name:
                return t
        return None

    def list(self, tag: str | None = None, status: str | None = None) -> list[Tool]:
        tools = list(self._tools.values())
        if tag:
            tools = [t for t in tools if tag in t.tags]
        if status:
            tools = [t for t in tools if t.status.value == status]
        return tools

    def delete(self, tool_id: str) -> bool:
        if tool_id not in self._tools:
            return False
        del self._tools[tool_id]
        return True

    def update_status(self, tool_id: str, status: str) -> Tool | None:
        tool = self._tools.get(tool_id)
        if not tool:
            return None
        tool.status = ToolStatus(status)
        return tool

    def validate_args(self, tool_id: str, args: dict) -> tuple[bool, str]:
        tool = self._tools.get(tool_id)
        if not tool:
            return False, "Tool not found"
        for param in tool.parameters:
            if param.required and param.name not in args:
                return False, f"Missing required parameter: {param.name}"
        for key in args:
            valid_names = [p.name for p in tool.parameters]
            if key not in valid_names:
                return False, f"Unknown parameter: {key}"
        return True, ""

    def count(self) -> int:
        return len(self._tools)
