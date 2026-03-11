from app.models import Plan, PlanStep


class PlanningService:
    def __init__(self, tool_service, claude_client):
        self._tool_service = tool_service
        self._client = claude_client
        self._plans: dict[str, Plan] = {}

    def create_plan(self, query: str) -> Plan:
        tools = self._tool_service.list()
        if not tools:
            plan = Plan(query=query, steps=[])
            self._plans[plan.id] = plan
            return plan

        # Use keyword matching to select relevant tools
        query_lower = query.lower()
        selected = []
        for tool in tools:
            name_lower = tool.name.lower()
            desc_lower = tool.description.lower()
            # Check if any query word matches tool name or description
            for word in query_lower.split():
                if len(word) > 2 and (word in name_lower or word in desc_lower):
                    selected.append(tool)
                    break

        if not selected:
            # Fall back to first available tool
            selected = tools[:1]

        steps = []
        for i, tool in enumerate(selected):
            reasoning = self._client.complete(
                f"Why use {tool.name} for: {query}", "claude"
            )
            step = PlanStep(
                tool_id=tool.id, tool_name=tool.name,
                reasoning=reasoning,
                input_mapping={"step": i + 1}
            )
            steps.append(step)

        plan = Plan(query=query, steps=steps)
        self._plans[plan.id] = plan
        return plan

    def get_plan(self, plan_id: str) -> Plan | None:
        return self._plans.get(plan_id)

    def list_plans(self) -> list[Plan]:
        return list(self._plans.values())

    def count(self) -> int:
        return len(self._plans)
