"""Agent builder — create and configure AI agents."""

import json
import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Optional


@dataclass
class Tool:
    """Agent tool definition."""
    name: str
    description: str
    parameters: dict[str, Any]
    function: Optional[str] = None  # Python function name or code

    def to_dict(self) -> dict:
        return {
            "name": self.name,
            "description": self.description,
            "parameters": self.parameters,
        }


@dataclass
class AgentConfig:
    """Agent configuration."""
    name: str
    description: str
    model: str = "gpt-4"
    system_prompt: str = ""
    tools: list[Tool] = field(default_factory=list)
    temperature: float = 0.7
    max_tokens: int = 4096
    memory_enabled: bool = True
    memory_type: str = "buffer"  # buffer, summary, vector
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict:
        return {
            "name": self.name,
            "description": self.description,
            "model": self.model,
            "system_prompt": self.system_prompt,
            "tools": [t.to_dict() for t in self.tools],
            "temperature": self.temperature,
            "max_tokens": self.max_tokens,
            "memory_enabled": self.memory_enabled,
            "memory_type": self.memory_type,
            "metadata": self.metadata,
        }

    def save(self, path: str):
        """Save config to JSON file."""
        with open(path, "w") as f:
            json.dump(self.to_dict(), f, indent=2)

    @classmethod
    def load(cls, path: str) -> "AgentConfig":
        """Load config from JSON file."""
        with open(path) as f:
            data = json.load(f)

        tools = [Tool(**t) for t in data.get("tools", [])]
        return cls(
            name=data["name"],
            description=data.get("description", ""),
            model=data.get("model", "gpt-4"),
            system_prompt=data.get("system_prompt", ""),
            tools=tools,
            temperature=data.get("temperature", 0.7),
            max_tokens=data.get("max_tokens", 4096),
            memory_enabled=data.get("memory_enabled", True),
            memory_type=data.get("memory_type", "buffer"),
            metadata=data.get("metadata", {}),
        )


class AgentBuilder:
    """Build and configure AI agents.

    Usage:
        builder = AgentBuilder()
        agent = builder.create("my-agent", template="chatbot")
        builder.add_tool(agent, "search", "Search the web", {...})
        builder.save(agent, "./my-agent")
    """

    TEMPLATES_DIR = Path(__file__).parent.parent / "templates"

    def __init__(self, workspace: str = "."):
        self.workspace = Path(workspace)
        self.workspace.mkdir(parents=True, exist_ok=True)

    def create(
        self,
        name: str,
        template: Optional[str] = None,
        model: str = "gpt-4",
        description: str = "",
    ) -> AgentConfig:
        """Create a new agent.

        Args:
            name: Agent name
            template: Template to use (optional)
            model: LLM model to use
            description: Agent description

        Returns:
            AgentConfig instance
        """
        if template:
            config = self._load_template(template, name)
        else:
            config = AgentConfig(
                name=name,
                description=description or f"Agent: {name}",
                model=model,
            )

        return config

    def add_tool(self, config: AgentConfig, tool: Tool) -> AgentConfig:
        """Add a tool to agent config."""
        config.tools.append(tool)
        return config

    def save(self, config: AgentConfig, path: Optional[str] = None):
        """Save agent configuration to directory.

        Args:
            config: Agent configuration
            path: Directory path (default: workspace/name)
        """
        if path is None:
            path = str(self.workspace / config.name)

        agent_dir = Path(path)
        agent_dir.mkdir(parents=True, exist_ok=True)

        # Save config
        config.save(str(agent_dir / "agent.json"))

        # Create main.py from template
        self._generate_main_py(config, agent_dir)

        # Create requirements.txt
        self._generate_requirements(config, agent_dir)

        return agent_dir

    def _load_template(self, template: str, name: str) -> AgentConfig:
        """Load agent template."""
        template_path = self.TEMPLATES_DIR / f"{template}.json"

        if template_path.exists():
            return AgentConfig.load(str(template_path))

        # Default templates
        templates = {
            "chatbot": AgentConfig(
                name=name,
                description="Simple chatbot agent",
                model="gpt-4",
                system_prompt="You are a helpful assistant.",
                temperature=0.7,
            ),
            "researcher": AgentConfig(
                name=name,
                description="Research agent with web search",
                model="gpt-4",
                system_prompt="You are a research assistant. Search the web for information and provide comprehensive answers.",
                tools=[
                    Tool(
                        name="web_search",
                        description="Search the web",
                        parameters={"query": {"type": "string", "description": "Search query"}},
                    )
                ],
                temperature=0.3,
            ),
            "coder": AgentConfig(
                name=name,
                description="Coding assistant agent",
                model="gpt-4",
                system_prompt="You are an expert programmer. Write clean, efficient code with proper error handling.",
                tools=[
                    Tool(
                        name="execute_code",
                        description="Execute Python code",
                        parameters={"code": {"type": "string", "description": "Python code to execute"}},
                    )
                ],
                temperature=0.2,
            ),
        }

        if template in templates:
            return templates[template]

        raise ValueError(f"Unknown template: {template}")

    def _generate_main_py(self, config: AgentConfig, path: Path):
        """Generate main.py for agent."""
        code = f'''"""Agent: {config.name}

{config.description}
"""

import os
from typing import Any


class {config.name.replace("-", "_").replace(" ", "_").title()}Agent:
    """AI Agent: {config.name}"""

    def __init__(self):
        self.model = "{config.model}"
        self.temperature = {config.temperature}
        self.max_tokens = {config.max_tokens}
        self.system_prompt = """{config.system_prompt}"""

    def run(self, user_input: str) -> str:
        """Process user input and return response.

        Args:
            user_input: User's message

        Returns:
            Agent's response
        """
        # TODO: Implement agent logic
        # This is a skeleton — replace with actual LLM calls
        return f"Agent {{self.name}} received: {{user_input}}"

    def _call_llm(self, messages: list[dict]) -> str:
        """Call LLM API.

        Args:
            messages: Chat messages

        Returns:
            LLM response
        """
        # TODO: Implement LLM API call
        raise NotImplementedError("Configure LLM provider")


if __name__ == "__main__":
    agent = {config.name.replace("-", "_").replace(" ", "_").title()}Agent()
    print(agent.run("Hello!"))
'''
        with open(path / "main.py", "w") as f:
            f.write(code)

    def _generate_requirements(self, config: AgentConfig, path: Path):
        """Generate requirements.txt."""
        deps = ["httpx>=0.24.0"]

        if config.memory_enabled and config.memory_type == "vector":
            deps.append("chromadb>=0.4.0")

        with open(path / "requirements.txt", "w") as f:
            f.write("\n".join(deps) + "\n")
