from flask import Blueprint, request, jsonify

api = Blueprint("api", __name__)

tool_service = None
execution_service = None
planning_service = None


def init_routes(ts, es, ps):
    global tool_service, execution_service, planning_service
    tool_service, execution_service, planning_service = ts, es, ps


@api.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "healthy", "service": "skill-forge"})


# Tools
@api.route("/api/tools", methods=["POST"])
def register_tool():
    data = request.get_json()
    if not data or not data.get("name"):
        return jsonify({"error": "Name is required"}), 400
    tool = tool_service.register(
        name=data["name"], description=data.get("description", ""),
        parameters=data.get("parameters", []),
        returns=data.get("returns", "string"),
        tags=data.get("tags"), version=data.get("version", "1.0.0"),
    )
    return jsonify(tool.to_dict()), 201


@api.route("/api/tools", methods=["GET"])
def list_tools():
    tag = request.args.get("tag")
    status = request.args.get("status")
    tools = tool_service.list(tag=tag, status=status)
    return jsonify([t.to_dict() for t in tools])


@api.route("/api/tools/<tool_id>", methods=["GET"])
def get_tool(tool_id):
    tool = tool_service.get(tool_id)
    if not tool:
        return jsonify({"error": "Tool not found"}), 404
    return jsonify(tool.to_dict())


@api.route("/api/tools/<tool_id>", methods=["DELETE"])
def delete_tool(tool_id):
    if not tool_service.delete(tool_id):
        return jsonify({"error": "Tool not found"}), 404
    return "", 204


@api.route("/api/tools/<tool_id>/status", methods=["PUT"])
def update_tool_status(tool_id):
    data = request.get_json()
    if not data or "status" not in data:
        return jsonify({"error": "Status is required"}), 400
    tool = tool_service.update_status(tool_id, data["status"])
    if not tool:
        return jsonify({"error": "Tool not found"}), 404
    return jsonify(tool.to_dict())


@api.route("/api/tools/<tool_id>/validate", methods=["POST"])
def validate_args(tool_id):
    data = request.get_json() or {}
    valid, error = tool_service.validate_args(tool_id, data.get("args", {}))
    return jsonify({"valid": valid, "error": error})


# Execution
@api.route("/api/execute", methods=["POST"])
def execute_tool():
    data = request.get_json()
    if not data or not data.get("tool_id"):
        return jsonify({"error": "tool_id is required"}), 400
    result = execution_service.execute(
        data["tool_id"], data.get("args", {}), data.get("max_retries", 0)
    )
    return jsonify(result.to_dict()), 200


@api.route("/api/execute/chain", methods=["POST"])
def execute_chain():
    data = request.get_json()
    if not data or not data.get("steps"):
        return jsonify({"error": "steps are required"}), 400
    chain = execution_service.execute_chain(data.get("name", ""), data["steps"])
    return jsonify(chain.to_dict())


@api.route("/api/executions", methods=["GET"])
def list_executions():
    results = execution_service.list_results()
    return jsonify([r.to_dict() for r in results])


@api.route("/api/executions/<result_id>", methods=["GET"])
def get_execution(result_id):
    result = execution_service.get_result(result_id)
    if not result:
        return jsonify({"error": "Execution not found"}), 404
    return jsonify(result.to_dict())


# Planning
@api.route("/api/plan", methods=["POST"])
def create_plan():
    data = request.get_json()
    if not data or not data.get("query"):
        return jsonify({"error": "query is required"}), 400
    plan = planning_service.create_plan(data["query"])
    return jsonify(plan.to_dict())


@api.route("/api/plans", methods=["GET"])
def list_plans():
    plans = planning_service.list_plans()
    return jsonify([p.to_dict() for p in plans])


@api.route("/api/plans/<plan_id>", methods=["GET"])
def get_plan(plan_id):
    plan = planning_service.get_plan(plan_id)
    if not plan:
        return jsonify({"error": "Plan not found"}), 404
    return jsonify(plan.to_dict())


# Stats
@api.route("/api/stats", methods=["GET"])
def stats():
    return jsonify({
        "total_tools": tool_service.count(),
        "total_executions": execution_service.result_count(),
        "total_chains": execution_service.chain_count(),
        "total_plans": planning_service.count(),
    })
