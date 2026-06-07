"""Agent deployer — containerization and deployment."""

import json
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Optional


@dataclass
class DeploymentConfig:
    """Deployment configuration."""
    target: str  # docker, kubernetes, serverless
    port: int = 8000
    workers: int = 1
    env_vars: dict[str, str] = None
    health_check: str = "/health"
    max_memory: str = "512Mi"
    max_cpu: str = "500m"

    def __post_init__(self):
        if self.env_vars is None:
            self.env_vars = {}


class AgentDeployer:
    """Deploy AI agents to various targets.

    Usage:
        deployer = AgentDeployer()
        deployer.generate_dockerfile(config, "./my-agent")
        deployer.deploy(config, target="docker")
    """

    def generate_dockerfile(self, agent_dir: str, config: Optional[DeploymentConfig] = None) -> str:
        """Generate Dockerfile for agent.

        Args:
            agent_dir: Agent directory path
            config: Deployment configuration

        Returns:
            Dockerfile content
        """
        if config is None:
            config = DeploymentConfig(target="docker")

        dockerfile = f"""FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

ENV PORT={config.port}
ENV WORKERS={config.workers}

EXPOSE {config.port}

HEALTHCHECK --interval=30s --timeout=3s \\
  CMD curl -f http://localhost:{config.port}{config.health_check} || exit 1

CMD ["python", "main.py"]
"""
        dockerfile_path = Path(agent_dir) / "Dockerfile"
        with open(dockerfile_path, "w") as f:
            f.write(dockerfile)

        return dockerfile

    def generate_docker_compose(self, agent_dir: str, config: Optional[DeploymentConfig] = None) -> str:
        """Generate docker-compose.yml.

        Args:
            agent_dir: Agent directory path
            config: Deployment configuration

        Returns:
            docker-compose.yml content
        """
        if config is None:
            config = DeploymentConfig(target="docker")

        compose = f"""version: '3.8'

services:
  agent:
    build: .
    ports:
      - "{config.port}:{config.port}"
    environment:
"""
        for key, value in config.env_vars.items():
            compose += f"      - {key}={value}\n"

        compose += f"""    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:{config.port}{config.health_check}"]
      interval: 30s
      timeout: 3s
      retries: 3
    restart: unless-stopped
"""
        compose_path = Path(agent_dir) / "docker-compose.yml"
        with open(compose_path, "w") as f:
            f.write(compose)

        return compose

    def generate_kubernetes_manifest(self, agent_dir: str, config: Optional[DeploymentConfig] = None) -> str:
        """Generate Kubernetes deployment manifest.

        Args:
            agent_dir: Agent directory path
            config: Deployment configuration

        Returns:
            Kubernetes manifest YAML
        """
        if config is None:
            config = DeploymentConfig(target="kubernetes")

        manifest = f"""apiVersion: apps/v1
kind: Deployment
metadata:
  name: agent
  labels:
    app: agent
spec:
  replicas: {config.workers}
  selector:
    matchLabels:
      app: agent
  template:
    metadata:
      labels:
        app: agent
    spec:
      containers:
      - name: agent
        image: agent:latest
        ports:
        - containerPort: {config.port}
        resources:
          limits:
            memory: {config.max_memory}
            cpu: {config.max_cpu}
        livenessProbe:
          httpGet:
            path: {config.health_check}
            port: {config.port}
          initialDelaySeconds: 10
          periodSeconds: 30
        readinessProbe:
          httpGet:
            path: {config.health_check}
            port: {config.port}
          initialDelaySeconds: 5
          periodSeconds: 10
---
apiVersion: v1
kind: Service
metadata:
  name: agent-service
spec:
  selector:
    app: agent
  ports:
  - port: 80
    targetPort: {config.port}
  type: LoadBalancer
"""
        manifest_path = Path(agent_dir) / "k8s.yaml"
        with open(manifest_path, "w") as f:
            f.write(manifest)

        return manifest

    def deploy(self, agent_dir: str, target: str = "docker", config: Optional[DeploymentConfig] = None) -> dict:
        """Deploy agent to target.

        Args:
            agent_dir: Agent directory path
            target: Deployment target (docker, kubernetes, serverless)
            config: Deployment configuration

        Returns:
            Deployment result dict
        """
        if config is None:
            config = DeploymentConfig(target=target)

        if target == "docker":
            return self._deploy_docker(agent_dir, config)
        elif target == "kubernetes":
            return self._deploy_kubernetes(agent_dir, config)
        elif target == "serverless":
            return self._deploy_serverless(agent_dir, config)
        else:
            raise ValueError(f"Unknown target: {target}")

    def _deploy_docker(self, agent_dir: str, config: DeploymentConfig) -> dict:
        """Deploy via Docker."""
        self.generate_dockerfile(agent_dir, config)
        self.generate_docker_compose(agent_dir, config)

        return {
            "status": "ready",
            "target": "docker",
            "files": ["Dockerfile", "docker-compose.yml"],
            "command": f"cd {agent_dir} && docker-compose up -d",
        }

    def _deploy_kubernetes(self, agent_dir: str, config: DeploymentConfig) -> dict:
        """Deploy via Kubernetes."""
        self.generate_kubernetes_manifest(agent_dir, config)

        return {
            "status": "ready",
            "target": "kubernetes",
            "files": ["k8s.yaml"],
            "command": f"kubectl apply -f {agent_dir}/k8s.yaml",
        }

    def _deploy_serverless(self, agent_dir: str, config: DeploymentConfig) -> dict:
        """Deploy via serverless."""
        # Generate serverless.yml
        serverless = f"""service: agent

provider:
  name: aws
  runtime: python3.11
  region: us-east-1

functions:
  agent:
    handler: handler.run
    events:
      - http:
          path: /chat
          method: post
      - http:
          path: {config.health_check}
          method: get
"""
        with open(Path(agent_dir) / "serverless.yml", "w") as f:
            f.write(serverless)

        return {
            "status": "ready",
            "target": "serverless",
            "files": ["serverless.yml"],
            "command": f"cd {agent_dir} && serverless deploy",
        }
