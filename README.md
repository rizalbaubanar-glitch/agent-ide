# 🛠️ Agent IDE

> Development environment khusus untuk build, test, debug, dan deploy AI agents.

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

🚀 **Live Demo:** [https://rizalbaubanar-glitch.github.io/agent-ide/](https://rizalbaubanar-glitch.github.io/agent-ide/)

## ✨ Features

- **🎨 Visual Agent Builder** — Drag & drop agent designer dengan live preview
- **🔍 Debugging Tools** — Step-through execution, token tracker, memory inspector
- **🧪 Testing Framework** — Unit tests, benchmarks, A/B testing untuk prompts
- **🚀 One-Click Deploy** — Containerization, API endpoints, auto-scaling
- **👥 Collaboration** — Team workspace, version control, review workflow
- **📚 Template Library** — Starter agents & reusable components

## 🚀 Quick Start

```bash
# Install
pip install -e .

# Create new agent
agent-ide create my-agent --template chatbot

# Run in development mode
agent-ide dev my-agent

# Test agent
agent-ide test my-agent --benchmark

# Deploy
agent-ide deploy my-agent --target docker
```

## 📖 Documentation

- [Getting Started](docs/getting-started.md)
- [Agent Templates](docs/templates.md)
- [Debugging Guide](docs/debugging.md)
- [Testing Strategies](docs/testing.md)
- [Deployment Options](docs/deployment.md)

## 📁 Project Structure

```
agent-ide/
├── src/agent_ide/
│   ├── core/           # Agent builder & runtime
│   ├── debugger/       # Debugging tools
│   ├── testing/        # Test framework
│   ├── deployment/     # Deploy & scaling
│   └── templates/      # Starter templates
├── config/             # Configuration
├── tests/              # Unit tests
├── docs/               # Documentation
└── examples/           # Example agents
```

## 📄 License

MIT License — see [LICENSE](LICENSE) for details.
