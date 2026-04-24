"""Cluster Configuration - Service discovery for home cluster.

This module provides service discovery from cluster.yaml, allowing
applications to find service URLs without hardcoding them.

Usage:
    from cluster_config import get_service_url, get_service_config
    
    # Get service URL
    tts_url = get_service_url("ragserver", "qwen-tts")
    llm_url = get_service_url("ragserver", "llm")
    
    # Get service config
    config = get_service_config("ragserver", "qwen-tts")
    
    # Check if service exists
    if has_service("ragserver", "qwen-tts"):
        ...
"""

from pathlib import Path
from typing import Optional

import yaml
from pydantic import BaseModel


class ServiceConfig(BaseModel):
    """Service configuration from cluster.yaml."""
    name: str
    port: int
    type: str
    health_endpoint: str = ""
    busy_endpoint: str = ""
    model: str = ""
    busy_probe: bool = False
    timeout_seconds: float = 10.0
    connect_timeout_seconds: float = 5.0
    api_endpoints: list[str] = []


class NodeConfig(BaseModel):
    """Node configuration from cluster.yaml."""
    ip: str
    hostname: str
    aliases: list[str] = []
    services: list[ServiceConfig] = []


class ClusterConfig(BaseModel):
    """Root cluster configuration."""
    nodes: dict[str, NodeConfig]
    poll_interval_seconds: int = 30
    llm_query_timeout: int = 30
    hosts_marker: str = "# >>> cluster-orchestrator >>>"


# Global config cache
_config: Optional[ClusterConfig] = None
_config_path: Optional[Path] = None


def load_config(path: str | Path | None = None) -> ClusterConfig:
    """Load cluster configuration from YAML file.
    
    Args:
        path: Path to cluster.yaml. If None, searches:
            - Package data (bundled with installation)
            - ./cluster.yaml (current directory)
            - ~/cluster-orchestrator/cluster.yaml
            - /etc/cluster-orchestrator/cluster.yaml
    
    Returns:
        ClusterConfig object with all nodes and services
    
    Raises:
        FileNotFoundError: If cluster.yaml not found
        yaml.YAMLError: If YAML parsing fails
    """
    global _config, _config_path
    
    if path is None:
        # Search for cluster.yaml
        candidates = [
            # Bundled with package
            Path(__file__).parent / "cluster.yaml",
            # Local development
            Path("./cluster.yaml"),
            Path.home() / "cluster-orchestrator" / "cluster.yaml",
            Path("/etc/cluster-orchestrator/cluster.yaml"),
        ]
        for candidate in candidates:
            if candidate.exists():
                path = candidate
                break
    
    if path is None:
        raise FileNotFoundError(
            "cluster.yaml not found. Searched: " +
            ", ".join(str(c) for c in candidates)
        )
    
    path = Path(path).expanduser().resolve()
    
    with open(path) as f:
        raw: dict = yaml.safe_load(f)
    
    _config = ClusterConfig(**raw)
    _config_path = path
    return _config


def get_config() -> ClusterConfig:
    """Get loaded config, loading if necessary."""
    if _config is None:
        return load_config()
    return _config


def get_node(node_id: str) -> NodeConfig:
    """Get node configuration by ID.
    
    Args:
        node_id: Node identifier (e.g., 'ragserver', 'pi0', 'jetson')
    
    Returns:
        NodeConfig object
    
    Raises:
        KeyError: If node not found
    """
    config = get_config()
    if node_id not in config.nodes:
        raise KeyError(f"Node '{node_id}' not found. Available: {list(config.nodes.keys())}")
    return config.nodes[node_id]


def get_service_config(node_id: str, service_name: str) -> ServiceConfig:
    """Get service configuration.
    
    Args:
        node_id: Node identifier (e.g., 'ragserver')
        service_name: Service name (e.g., 'llm', 'qwen-tts')
    
    Returns:
        ServiceConfig object
    
    Raises:
        KeyError: If node or service not found
    """
    node = get_node(node_id)
    for service in node.services:
        if service.name == service_name:
            return service
    
    raise KeyError(
        f"Service '{service_name}' not found on node '{node_id}'. "
        f"Available: {[s.name for s in node.services]}"
    )


def get_service_url(node_id: str, service_name: str, protocol: str = "http") -> str:
    """Get full URL for a service.
    
    Args:
        node_id: Node identifier
        service_name: Service name
        protocol: URL protocol (http or https)
    
    Returns:
        Full URL string (e.g., 'http://10.0.0.13:8000')
    
    Raises:
        KeyError: If node or service not found
    """
    service = get_service_config(node_id, service_name)
    node = get_node(node_id)
    return f"{protocol}://{node.ip}:{service.port}"


def has_service(node_id: str, service_name: str) -> bool:
    """Check if a service exists.
    
    Args:
        node_id: Node identifier
        service_name: Service name
    
    Returns:
        True if service exists, False otherwise
    """
    try:
        get_service_config(node_id, service_name)
        return True
    except KeyError:
        return False


def get_service_by_alias(alias: str) -> tuple[str, ServiceConfig] | None:
    """Find service by node alias.
    
    Args:
        alias: Node alias (e.g., 'llm', 'tts', 'orchestrator')
    
    Returns:
        Tuple of (node_id, ServiceConfig) or None if not found
    """
    config = get_config()
    for node_id, node in config.nodes.items():
        if alias in node.aliases:
            if node.services:
                return (node_id, node.services[0])
    return None


def list_services(node_id: Optional[str] = None) -> list[tuple[str, str, str]]:
    """List all services.
    
    Args:
        node_id: Optional node ID to filter by
    
    Returns:
        List of (node_id, service_name, url) tuples
    """
    config = get_config()
    services = []
    
    nodes = [config.nodes[node_id]] if node_id else list(config.nodes.values())
    
    for node in nodes:
        node_id = node.hostname
        for service in node.services:
            url = get_service_url(node_id, service.name)
            services.append((node_id, service.name, url))
    
    return services


# Convenience functions for common services

def get_llm_url() -> str:
    """Get LLM service URL on ragserver."""
    return get_service_url("ragserver", "llm")


def get_tts_url() -> str:
    """Get Qwen TTS service URL on ragserver."""
    return get_service_url("ragserver", "qwen-tts")


def get_lightrag_url() -> str:
    """Get LightRAG service URL on ragserver."""
    return get_service_url("ragserver", "lightrag")


def get_orchestrator_url() -> str:
    """Get cluster-orchestrator URL on jetson."""
    return get_service_url("jetson", "cluster-orchestrator")


def get_tool_router_url() -> str:
    """Get tool-router URL on jetson."""
    return get_service_url("jetson", "tool-router")
