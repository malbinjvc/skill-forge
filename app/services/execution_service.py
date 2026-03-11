import time
from app.models import ExecutionResult, ExecutionStatus, ExecutionChain


class ExecutionService:
    def __init__(self, tool_service):
        self._tool_service = tool_service
        self._results: dict[str, ExecutionResult] = {}
        self._chains: dict[str, ExecutionChain] = {}
        self._mock_executors: dict[str, callable] = {}

    def register_executor(self, tool_name: str, executor: callable):
        self._mock_executors[tool_name] = executor

    def execute(self, tool_id: str, args: dict, max_retries: int = 0) -> ExecutionResult:
        tool = self._tool_service.get(tool_id)
        if not tool:
            result = ExecutionResult(tool_id=tool_id, status=ExecutionStatus.FAILED,
                                     error="Tool not found")
            self._results[result.id] = result
            return result

        valid, err = self._tool_service.validate_args(tool_id, args)
        if not valid:
            result = ExecutionResult(tool_id=tool_id, tool_name=tool.name,
                                     status=ExecutionStatus.FAILED, error=err)
            self._results[result.id] = result
            return result

        result = ExecutionResult(tool_id=tool_id, tool_name=tool.name,
                                 input_args=args, status=ExecutionStatus.RUNNING)

        start = time.time()
        retries = 0
        while retries <= max_retries:
            try:
                executor = self._mock_executors.get(tool.name)
                if executor:
                    output = executor(args)
                else:
                    output = f"Executed {tool.name} with args: {args}"
                result.output = output
                result.status = ExecutionStatus.SUCCESS
                break
            except Exception as e:
                retries += 1
                result.retries = retries
                if retries > max_retries:
                    result.status = ExecutionStatus.FAILED
                    result.error = str(e)
                else:
                    result.status = ExecutionStatus.RETRYING

        result.duration_ms = (time.time() - start) * 1000
        self._results[result.id] = result
        return result

    def execute_chain(self, name: str, steps: list[dict]) -> ExecutionChain:
        chain = ExecutionChain(name=name, steps=steps)
        prev_output = None

        for step in steps:
            tool_id = step.get("tool_id", "")
            args = dict(step.get("args", {}))

            # Allow referencing previous output
            if prev_output is not None:
                for k, v in args.items():
                    if v == "$prev":
                        args[k] = prev_output

            result = self.execute(tool_id, args)
            chain.results.append(result)

            if result.status == ExecutionStatus.FAILED:
                chain.status = ExecutionStatus.FAILED
                break
            prev_output = result.output

        if chain.status != ExecutionStatus.FAILED:
            chain.status = ExecutionStatus.SUCCESS

        self._chains[chain.id] = chain
        return chain

    def get_result(self, result_id: str) -> ExecutionResult | None:
        return self._results.get(result_id)

    def get_chain(self, chain_id: str) -> ExecutionChain | None:
        return self._chains.get(chain_id)

    def list_results(self) -> list[ExecutionResult]:
        return list(self._results.values())

    def list_chains(self) -> list[ExecutionChain]:
        return list(self._chains.values())

    def result_count(self) -> int:
        return len(self._results)

    def chain_count(self) -> int:
        return len(self._chains)
