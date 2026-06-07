"""Agent runtime — execute and manage agents."""

import time
from dataclasses import dataclass, field
from typing import Any, Optional

from .builder import AgentConfig


@dataclass
class Message:
    """Chat message."""
    role: str  # system, user, assistant, tool
    content: str
    name: Optional[str] = None
    tool_calls: Optional[list[dict]] = None
    tool_call_id: Optional[str] = None
    timestamp: float = field(default_factory=time.time)

    def to_dict(self) -> dict:
        d = {"role": self.role, "content": self.content}
        if self.name:
            d["name"] = self.name
        if self.tool_calls:
            d["tool_calls"] = self.tool_calls
        if self.tool_call_id:
            d["tool_call_id"] = self.tool_call_id
        return d


@dataclass
class ExecutionResult:
    """Agent execution result."""
    response: str
    messages: list[Message]
    tool_calls: list[dict]
    tokens_used: int
    duration: float
    cost: float
    metadata: dict[str, Any] = field(default_factory=dict)


class AgentRuntime:
    """Execute and manage AI agents.

    Usage:
        runtime = AgentRuntime(config)
        result = runtime.run("Hello!")
        print(result.response)
    """

    def __init__(self, config: AgentConfig):
        self.config = config
        self.messages: list[Message] = []
        self.tool_registry: dict[str, Any] = {}

        # Initialize with system prompt
        if config.system_prompt:
            self.messages.append(Message(role="system", content=config.system_prompt))

    def run(self, user_input: str) -> ExecutionResult:
        """Run agent with user input.

        Args:
            user_input: User's message

        Returns:
            ExecutionResult with response and metadata
        """
        start_time = time.time()

        # Add user message
        self.messages.append(Message(role="user", content=user_input))

        # Call LLM
        response, tool_calls, tokens = self._call_llm()

        # Execute tool calls if any
        if tool_calls:
            for tc in tool_calls:
                tool_result = self._execute_tool(tc)
                self.messages.append(Message(
                    role="tool",
                    content=tool_result,
                    tool_call_id=tc.get("id"),
                ))

            # Get final response after tool execution
            response, _, more_tokens = self._call_llm()
            tokens += more_tokens

        # Add assistant response
        self.messages.append(Message(role="assistant", content=response))

        duration = time.time() - start_time
        cost = self._calculate_cost(tokens)

        return ExecutionResult(
            response=response,
            messages=self.messages.copy(),
            tool_calls=tool_calls or [],
            tokens_used=tokens,
            duration=duration,
            cost=cost,
        )

    def _call_llm(self) -> tuple[str, list[dict], int]:
        """Call LLM API.

        Returns:
            Tuple of (response, tool_calls, tokens_used)
        """
        # TODO: Implement actual LLM API call
        # This is a skeleton
        return "Agent response placeholder", [], 0

    def _execute_tool(self, tool_call: dict) -> str:
        """Execute a tool call.

        Args:
            tool_call: Tool call dict with name and arguments

        Returns:
            Tool execution result
        """
        name = tool_call.get("function", {}).get("name", "")
        args = tool_call.get("function", {}).get("arguments", "{}")

        if name in self.tool_registry:
            func = self.tool_registry[name]
            import json
            return func(**json.loads(args))

        return f"Tool not found: {name}"

    def _calculate_cost(self, tokens: int) -> float:
        """Calculate token cost in USD."""
        # Approximate costs per 1K tokens
        costs = {
            "gpt-4": 0.03,
            "gpt-4-turbo": 0.01,
            "gpt-3.5-turbo": 0.002,
            "claude-3-opus": 0.015,
            "claude-3-sonnet": 0.003,
        }
        rate = costs.get(self.config.model, 0.01)
        return (tokens / 1000) * rate

    def register_tool(self, name: str, func: Any):
        """Register a tool function.

        Args:
            name: Tool name
            func: Tool function
        """
        self.tool_registry[name] = func

    def get_history(self) -> list[dict]:
        """Get message history."""
        return [m.to_dict() for m in self.messages]

    def clear_history(self):
        """Clear message history."""
        self.messages = []
        if self.config.system_prompt:
            self.messages.append(Message(role="system", content=self.config.system_prompt))
