from abc import ABC, abstractmethod


class ClaudeClient(ABC):
    @abstractmethod
    def complete(self, prompt: str, model: str) -> str:
        pass

    @abstractmethod
    def token_count(self, text: str) -> int:
        pass


class MockClaudeClient(ClaudeClient):
    def __init__(self):
        self._calls = 0
        self._responses: dict[str, str] = {
            "summarize": "This is a concise summary of the provided content.",
            "analyze": "Analysis complete: the data shows clear patterns and trends.",
            "plan": "Recommended approach: Step 1 - gather data, Step 2 - process, Step 3 - output.",
            "why": "This tool is appropriate because it matches the task requirements and handles the input format.",
            "extract": "Extracted key information: entities, relationships, and attributes.",
        }

    def complete(self, prompt: str, model: str) -> str:
        self._calls += 1
        lower = prompt.lower()
        for key, resp in self._responses.items():
            if key in lower:
                return resp
        return f"Processed: {prompt[:80]}"

    def token_count(self, text: str) -> int:
        return len(text.split()) * 4 // 3 + 1

    def get_call_count(self) -> int:
        return self._calls

    def set_response(self, key: str, response: str):
        self._responses[key] = response

    def reset(self):
        self._calls = 0
