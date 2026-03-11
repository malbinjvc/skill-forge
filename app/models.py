from dataclasses import dataclass, field
from datetime import datetime
from typing import Any
from enum import Enum
import uuid


class ToolStatus(str, Enum):
    ACTIVE = "active"
    DISABLED = "disabled"
    DEPRECATED = "deprecated"


class ExecutionStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    SUCCESS = "success"
    FAILED = "failed"
    RETRYING = "retrying"


@dataclass
class ToolParameter:
    name: str
    type: str  # string, integer, number, boolean, array, object
    description: str
    required: bool = True
    default: Any = None


@dataclass
class Tool:
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    name: str = ""
    description: str = ""
    parameters: list[ToolParameter] = field(default_factory=list)
    returns: str = "string"
    status: ToolStatus = ToolStatus.ACTIVE
    version: str = "1.0.0"
    tags: list[str] = field(default_factory=list)
    created_at: datetime = field(default_factory=datetime.now)

    def to_dict(self) -> dict:
        return {
            "id": self.id, "name": self.name, "description": self.description,
            "parameters": [{"name": p.name, "type": p.type, "description": p.description,
                          "required": p.required, "default": p.default} for p in self.parameters],
            "returns": self.returns, "status": self.status.value, "version": self.version,
            "tags": self.tags, "created_at": self.created_at.isoformat(),
        }


@dataclass
class ExecutionResult:
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    tool_id: str = ""
    tool_name: str = ""
    input_args: dict = field(default_factory=dict)
    output: Any = None
    status: ExecutionStatus = ExecutionStatus.PENDING
    error: str = ""
    duration_ms: float = 0
    retries: int = 0
    created_at: datetime = field(default_factory=datetime.now)

    def to_dict(self) -> dict:
        return {
            "id": self.id, "tool_id": self.tool_id, "tool_name": self.tool_name,
            "input_args": self.input_args, "output": self.output,
            "status": self.status.value, "error": self.error,
            "duration_ms": self.duration_ms, "retries": self.retries,
            "created_at": self.created_at.isoformat(),
        }


@dataclass
class ExecutionChain:
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    name: str = ""
    steps: list[dict] = field(default_factory=list)  # [{tool_id, input_mapping}]
    results: list[ExecutionResult] = field(default_factory=list)
    status: ExecutionStatus = ExecutionStatus.PENDING
    created_at: datetime = field(default_factory=datetime.now)

    def to_dict(self) -> dict:
        return {
            "id": self.id, "name": self.name, "steps": self.steps,
            "results": [r.to_dict() for r in self.results],
            "status": self.status.value, "created_at": self.created_at.isoformat(),
        }


@dataclass
class PlanStep:
    tool_id: str
    tool_name: str
    reasoning: str
    input_mapping: dict = field(default_factory=dict)


@dataclass
class Plan:
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    query: str = ""
    steps: list[PlanStep] = field(default_factory=list)
    created_at: datetime = field(default_factory=datetime.now)

    def to_dict(self) -> dict:
        return {
            "id": self.id, "query": self.query,
            "steps": [{"tool_id": s.tool_id, "tool_name": s.tool_name,
                       "reasoning": s.reasoning, "input_mapping": s.input_mapping} for s in self.steps],
            "created_at": self.created_at.isoformat(),
        }
