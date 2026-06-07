"""Command-line interface for Agent IDE."""

import argparse
import sys

from .. import __version__
from ..core.builder import AgentBuilder, AgentConfig
from ..core.runtime import AgentRuntime
from ..debugger.inspector import AgentDebugger
from ..testing.runner import AgentTestRunner, TestCase
from ..deployment.deployer import AgentDeployer


def cmd_create(args):
    """Handle create command."""
    print(f"\n🎨 Creating agent: {args.name}")

    builder = AgentBuilder()
    config = builder.create(
        name=args.name,
        template=args.template,
        model=args.model,
        description=args.description or "",
    )

    agent_dir = builder.save(config)
    print(f"✅ Agent created at: {agent_dir}")
    print(f"   Template: {args.template or 'default'}")
    print(f"   Model: {args.model}")


def cmd_dev(args):
    """Handle dev command."""
    print(f"\n🔧 Development mode: {args.agent}")

    config = AgentConfig.load(f"{args.agent}/agent.json")
    runtime = AgentRuntime(config)

    print(f"Agent: {config.name}")
    print(f"Model: {config.model}")
    print(f"Tools: {len(config.tools)}")
    print("\nType 'quit' to exit.\n")

    while True:
        try:
            user_input = input("You: ").strip()
            if user_input.lower() in ("quit", "exit", "q"):
                break

            result = runtime.run(user_input)
            print(f"\nAgent: {result.response}")
            print(f"[{result.tokens_used} tokens, {result.duration:.2f}s]")
        except KeyboardInterrupt:
            break
        except Exception as e:
            print(f"Error: {e}")

    print("\n👋 Development session ended.")


def cmd_test(args):
    """Handle test command."""
    print(f"\n🧪 Testing agent: {args.agent}")

    config = AgentConfig.load(f"{args.agent}/agent.json")
    runtime = AgentRuntime(config)
    runner = AgentTestRunner()

    # Add default test cases
    runner.add_test(TestCase(
        name="basic_response",
        input="Hello",
        expected_contains=["hello", "hi", "hey"],
    ))

    if args.benchmark:
        print("Running benchmark...")
        results = runner.run_benchmark(runtime)
        print(runner.get_report(results))
    else:
        print("Running tests...")
        for test in runner.test_cases:
            result = runner.run_test(runtime, test)
            status = "✅" if result.passed else "❌"
            print(f"{status} {result.test_name}")


def cmd_deploy(args):
    """Handle deploy command."""
    print(f"\n🚀 Deploying agent: {args.agent}")

    config = AgentConfig.load(f"{args.agent}/agent.json")
    deployer = AgentDeployer()

    result = deployer.deploy(args.agent, target=args.target)

    print(f"✅ Deployment ready!")
    print(f"   Target: {result['target']}")
    print(f"   Files: {', '.join(result['files'])}")
    print(f"\n   Run: {result['command']}")


def cmd_version(args):
    """Handle version command."""
    print(f"Agent IDE v{__version__}")


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        prog="agent-ide",
        description="🛠️ Agent IDE — Development environment for AI agents",
    )
    parser.add_argument("--version", action="store_true", help="Show version")
    subparsers = parser.add_subparsers(dest="command")

    # Create command
    create_parser = subparsers.add_parser("create", help="Create new agent")
    create_parser.add_argument("name", help="Agent name")
    create_parser.add_argument("--template", help="Template to use")
    create_parser.add_argument("--model", default="gpt-4", help="LLM model")
    create_parser.add_argument("--description", help="Agent description")
    create_parser.set_defaults(func=cmd_create)

    # Dev command
    dev_parser = subparsers.add_parser("dev", help="Run agent in development mode")
    dev_parser.add_argument("agent", help="Agent directory")
    dev_parser.set_defaults(func=cmd_dev)

    # Test command
    test_parser = subparsers.add_parser("test", help="Test agent")
    test_parser.add_argument("agent", help="Agent directory")
    test_parser.add_argument("--benchmark", action="store_true", help="Run benchmark")
    test_parser.set_defaults(func=cmd_test)

    # Deploy command
    deploy_parser = subparsers.add_parser("deploy", help="Deploy agent")
    deploy_parser.add_argument("agent", help="Agent directory")
    deploy_parser.add_argument("--target", default="docker", choices=["docker", "kubernetes", "serverless"])
    deploy_parser.set_defaults(func=cmd_deploy)

    args = parser.parse_args()

    if args.version:
        cmd_version(args)
    elif hasattr(args, "func"):
        args.func(args)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
