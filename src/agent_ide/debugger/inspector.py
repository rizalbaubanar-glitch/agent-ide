"""Agent debugger — step-through execution and inspection."""

import time
from dataclasses import dataclass, field
from typing import Any, Optional


@dataclass
class DebugStep:
    """A single debug step."""
    step_id: int
    timestamp: float
    action: str  # 'llm_call', 'tool_call', 'tool_result', 'response'
    data: dict[str, Any]
    tokens_used: int = 0
    duration: float = 0.0
    error: Optional[str] = None


@dataclass
class DebugSession:
    """Debug session with step history."""
    session_id: str
    agent_name: str
    start_time: float
    steps: list[DebugStep] = field(default_factory=list)
    total_tokens: int = 0
    total_duration: float = 0.0

    def add_step(self, action: str, data: dict, tokens: int = 0, duration: float = 0.0, error: Optional[str] = None):
        """Add a debug step."""
        step = DebugStep(
            step_id=len(self.steps) + 1,
            timestamp=time.time(),
            action=action,
            data=data,
            tokens_used=tokens,
            duration=duration,
            error=error,
        )
        self.steps.append(step)
        self.total_tokens += tokens
        self.total_duration += duration

    def get_summary(self) -> dict:
        """Get session summary."""
        return {
            "session_id": self.session_id,
            "agent_name": self.agent_name,
            "total_steps": len(self.steps),
            "total_tokens": self.total_tokens,
            "total_duration": self.total_duration,
            "errors": sum(1 for s in self.steps if s.error),
        }


class AgentDebugger:
    """Debug and inspect agent execution.

    Usage:
        debugger = AgentDebugger()
        session = debugger.start_session("my-agent")
        debugger.log_step(session, "llm_call", {"prompt": "..."})
        debugger.log_step(session, "tool_call", {"name": "search", "args": {...}})
        print(debugger.get_report(session))
    """

    def __init__(self):
        self.sessions: dict[str, DebugSession] = {}

    def start_session(self, agent_name: str) -> DebugSession:
        """Start a new debug session.

        Args:
            agent_name: Name of the agent being debugged

        Returns:
            DebugSession instance
        """
        session_id = f"{agent_name}_{int(time.time())}"
        session = DebugSession(
            session_id=session_id,
            agent_name=agent_name,
            start_time=time.time(),
        )
        self.sessions[session_id] = session
        return session

    def log_step(
        self,
        session: DebugSession,
        action: str,
        data: dict,
        tokens: int = 0,
        duration: float = 0.0,
        error: Optional[str] = None,
    ):
        """Log a debug step.

        Args:
            session: Debug session
            action: Step action type
            data: Step data
            tokens: Tokens used in this step
            duration: Step duration in seconds
            error: Error message if any
        """
        session.add_step(action, data, tokens, duration, error)

    def get_report(self, session: DebugSession) -> str:
        """Generate debug report.

        Args:
            session: Debug session

        Returns:
            Formatted report string
        """
        summary = session.get_summary()
        lines = [
            f"Debug Report: {summary['agent_name']}",
            "=" * 50,
            f"Session: {summary['session_id']}",
            f"Steps: {summary['total_steps']}",
            f"Tokens: {summary['total_tokens']}",
            f"Duration: {summary['total_duration']:.2f}s",
            f"Errors: {summary['errors']}",
            "",
            "Steps:",
            "-" * 50,
        ]

        for step in session.steps:
            status = "❌" if step.error else "✅"
            lines.append(f"{status} Step {step.step_id}: {step.action} ({step.duration:.2f}s, {step.tokens_used} tokens)")
            if step.error:
                lines.append(f"   Error: {step.error}")

        return "\n".join(lines)

    def get_token_breakdown(self, session: DebugSession) -> dict:
        """Get token usage breakdown.

        Args:
            session: Debug session

        Returns:
            Token breakdown by action type
        """
        breakdown = {}
        for step in session.steps:
            action = step.action
            breakdown[action] = breakdown.get(action, 0) + step.tokens_used
        return breakdown

    def find_bottlenecks(self, session: DebugSession, threshold: float = 1.0) -> list[DebugStep]:
        """Find slow steps.

        Args:
            session: Debug session
            threshold: Duration threshold in seconds

        Returns:
            List of slow steps
        """
        return [s for s in session.steps if s.duration > threshold]
