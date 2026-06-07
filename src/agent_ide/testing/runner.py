"""Agent test runner — benchmark and quality assurance."""

import time
from dataclasses import dataclass, field
from typing import Any, Optional


@dataclass
class TestCase:
    """A single test case."""
    name: str
    input: str
    expected_output: Optional[str] = None
    expected_contains: Optional[list[str]] = None
    expected_tool_calls: Optional[list[str]] = None
    max_tokens: Optional[int] = None
    max_duration: Optional[float] = None
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class TestResult:
    """Result of a single test case."""
    test_name: str
    passed: bool
    actual_output: str
    tokens_used: int
    duration: float
    tool_calls: list[str]
    errors: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class BenchmarkResult:
    """Benchmark results."""
    agent_name: str
    total_tests: int
    passed: int
    failed: int
    total_tokens: int
    total_duration: float
    avg_tokens: float
    avg_duration: float
    results: list[TestResult] = field(default_factory=list)


class AgentTestRunner:
    """Run tests and benchmarks for AI agents.

    Usage:
        runner = AgentTestRunner()
        runner.add_test(TestCase(name="greeting", input="Hello", expected_contains=["hi", "hello"]))
        results = runner.run_benchmark(agent)
        print(runner.get_report(results))
    """

    def __init__(self):
        self.test_cases: list[TestCase] = []

    def add_test(self, test: TestCase):
        """Add a test case.

        Args:
            test: TestCase to add
        """
        self.test_cases.append(test)

    def run_test(self, agent: Any, test: TestCase) -> TestResult:
        """Run a single test case.

        Args:
            agent: Agent instance with run() method
            test: TestCase to run

        Returns:
            TestResult
        """
        errors = []
        start_time = time.time()

        try:
            result = agent.run(test.input)
            output = result if isinstance(result, str) else result.get("response", "")
            tokens = result.get("tokens_used", 0) if isinstance(result, dict) else 0
            tool_calls = result.get("tool_calls", []) if isinstance(result, dict) else []
        except Exception as e:
            return TestResult(
                test_name=test.name,
                passed=False,
                actual_output="",
                tokens_used=0,
                duration=time.time() - start_time,
                tool_calls=[],
                errors=[str(e)],
            )

        duration = time.time() - start_time

        # Check expected output
        if test.expected_output and output != test.expected_output:
            errors.append(f"Expected '{test.expected_output}', got '{output}'")

        # Check expected contains
        if test.expected_contains:
            output_lower = output.lower()
            for keyword in test.expected_contains:
                if keyword.lower() not in output_lower:
                    errors.append(f"Output missing keyword: '{keyword}'")

        # Check expected tool calls
        if test.expected_tool_calls:
            for tool in test.expected_tool_calls:
                if tool not in tool_calls:
                    errors.append(f"Expected tool call: '{tool}'")

        # Check max tokens
        if test.max_tokens and tokens > test.max_tokens:
            errors.append(f"Token limit exceeded: {tokens} > {test.max_tokens}")

        # Check max duration
        if test.max_duration and duration > test.max_duration:
            errors.append(f"Duration limit exceeded: {duration:.2f}s > {test.max_duration}s")

        return TestResult(
            test_name=test.name,
            passed=len(errors) == 0,
            actual_output=output,
            tokens_used=tokens,
            duration=duration,
            tool_calls=tool_calls,
            errors=errors,
        )

    def run_benchmark(self, agent: Any) -> BenchmarkResult:
        """Run all test cases as a benchmark.

        Args:
            agent: Agent instance with run() method

        Returns:
            BenchmarkResult
        """
        results = []
        total_tokens = 0
        total_duration = 0.0

        for test in self.test_cases:
            result = self.run_test(agent, test)
            results.append(result)
            total_tokens += result.tokens_used
            total_duration += result.duration

        passed = sum(1 for r in results if r.passed)
        failed = len(results) - passed

        return BenchmarkResult(
            agent_name=getattr(agent, "name", "Unknown"),
            total_tests=len(results),
            passed=passed,
            failed=failed,
            total_tokens=total_tokens,
            total_duration=total_duration,
            avg_tokens=total_tokens / len(results) if results else 0,
            avg_duration=total_duration / len(results) if results else 0,
            results=results,
        )

    def get_report(self, benchmark: BenchmarkResult) -> str:
        """Generate benchmark report.

        Args:
            benchmark: BenchmarkResult

        Returns:
            Formatted report string
        """
        lines = [
            f"Benchmark Report: {benchmark.agent_name}",
            "=" * 50,
            f"Tests: {benchmark.total_tests} ({benchmark.passed} passed, {benchmark.failed} failed)",
            f"Total Tokens: {benchmark.total_tokens}",
            f"Total Duration: {benchmark.total_duration:.2f}s",
            f"Avg Tokens: {benchmark.avg_tokens:.0f}",
            f"Avg Duration: {benchmark.avg_duration:.2f}s",
            "",
            "Results:",
            "-" * 50,
        ]

        for result in benchmark.results:
            status = "✅" if result.passed else "❌"
            lines.append(f"{status} {result.test_name}: {result.tokens_used} tokens, {result.duration:.2f}s")
            for error in result.errors:
                lines.append(f"   ⚠️ {error}")

        return "\n".join(lines)
