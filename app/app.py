from flask import Flask
from app.routes.routes import api, init_routes
from app.services.tool_service import ToolService
from app.services.execution_service import ExecutionService
from app.services.planning_service import PlanningService
from app.clients.claude_client import MockClaudeClient


def create_app():
    app = Flask(__name__)

    tool_service = ToolService()
    client = MockClaudeClient()
    execution_service = ExecutionService(tool_service)
    planning_service = PlanningService(tool_service, client)

    init_routes(tool_service, execution_service, planning_service)
    app.register_blueprint(api)

    return app


if __name__ == "__main__":
    app = create_app()
    app.run(host="0.0.0.0", port=8080)
