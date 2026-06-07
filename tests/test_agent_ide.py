"""Tests for Agent IDE."""

import pytest
from agent_ide.core.builder import AgentBuilder, AgentConfig, Tool
from agent_ide.core.runtime import AgentRuntime, Message
from agent_ide.debugger.inspector import AgentDebugger
from agent_ide.testing.runner import AgentTestRunner, TestCase
from agent_ide.deployment.deployer import AgentDeployer, DeploymentConfig


class TestAgentBuilder:
    """Test agent builder."""

    def test_create_agent(self):
        builder = AgentBuilder()
        config = builder.create("test-agent", model="gpt-4")
        assert config.name == "test-agent"
        assert config.model == "gpt-4"

    def test_create_from_template(self):
        builder = AgentBuilder()
        config = builder.create("test-agent", template="chatbot")
        assert config.name == "test-agent"
        assert config.system_prompt != ""

    def test_add_tool(self):
        builder = AgentBuilder()
        config = builder.create("test-agent")
        tool = Tool(
            name="search",
            description="Search the web",
            parameters={"query": {"type": "string"}},
        )
        builder.add_tool(config, tool)
        assert len(config.tools) == 1
        assert config.tools[0].name == "search"

    def test_save_agent(self, tmp_path):
        builder = AgentBuilder(workspace=str(tmp_path))
        config = builder.create("test-agent")
        agent_dir = builder.save(config)
        assert (agent_dir / "agent.json").exists()
        assert (agent_dir / "main.py").exists()


class TestAgentConfig:
    """Test agent configuration."""

    def test_save_load(self, tmp_path):
        config = AgentConfig(
            name="test",
            description="Test agent",
            model="gpt-4",
        )
        path = str(tmp_path / "agent.json")
        config.save(path)

        loaded = AgentConfig.load(path)
        assert loaded.name == "test"
        assert loaded.model == "gpt-4"


class TestAgentRuntime:
    """Test agent runtime."""

    def test_create_runtime(self):
        config = AgentConfig(name="test", description="Test", model="gpt-4")
        runtime = AgentRuntime(config)
        assert runtime.config.name == "test"

    def test_message_history(self):
        config = AgentConfig(name="test", description="Test", model="gpt-4")
        runtime = AgentRuntime(config)
        history = runtime.get_history()
        assert len(history) == 0  # No system prompt

    def test_clear_history(self):
        config = AgentConfig(name="test", description="Test", model="gpt-4", system_prompt="You are helpful.")
        runtime = AgentRuntime(config)
        runtime.clear_history()
        history = runtime.get_history()
        assert len(history) == 1  # System prompt


class TestAgentDebugger:
    """Test agent debugger."""

    def test_start_session(self):
        debugger = AgentDebugger()
        session = debugger.start_session("test-agent")
        assert session.agent_name == "test-agent"

    def test_log_step(self):
        debugger = AgentDebugger()
        session = debugger.start_session("test-agent")
        debugger.log_step(session, "llm_call", {"prompt": "hello"}, tokens=100, duration=0.5)
        assert len(session.steps) == 1
        assert session.total_tokens == 100

    def test_get_report(self):
        debugger = AgentDebugger()
        session = debugger.start_session("test-agent")
        debugger.log_step(session, "llm_call", {}, tokens=50)
        report = debugger.get_report(session)
        assert "test-agent" in report
        assert "50" in report


class TestAgentTestRunner:
    """Test test runner."""

    def test_add_test(self):
        runner = AgentTestRunner()
        test = TestCase(name="test", input="hello")
        runner.add_test(test)
        assert len(runner.test_cases) == 1

    def test_run_test(self):
        class MockAgent:
            def run(self, input):
                return {"response": "hello there", "tokens_used": 50, "duration": 0.1}

        runner = AgentTestRunner()
        test = TestCase(name="greeting", input="hi", expected_contains=["hello"])
        result = runner.run_test(MockAgent(), test)
        assert result.passed is True


class TestAgentDeployer:
    """Test deployer."""

    def test_generate_dockerfile(self, tmp_path):
        deployer = AgentDeployer()
        dockerfile = deployer.generate_dockerfile(str(tmp_path))
        assert "FROM python" in dockerfile
        assert (tmp_path / "Dockerfile").exists()

    def test_generate_kubernetes(self, tmp_path):
        deployer = AgentDeployer()
        manifest = deployer.generate_kubernetes_manifest(str(tmp_path))
        assert "kind: Deployment" in manifest
        assert (tmp_path / "k8s.yaml").exists()

    def test_deploy_docker(self, tmp_path):
        deployer = AgentDeployer()
        result = deployer.deploy(str(tmp_path), target="docker")
        assert result["status"] == "ready"
        assert result["target"] == "docker"
