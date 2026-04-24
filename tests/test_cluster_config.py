"""Tests for cluster_config service discovery."""

import pytest
from pathlib import Path

from cluster_config import (
    load_config,
    get_config,
    get_node,
    get_service_config,
    get_service_url,
    has_service,
    list_services,
)


class TestLoadConfig:
    """Test configuration loading."""
    
    def test_load_from_package(self):
        """Should load cluster.yaml bundled with package."""
        config = load_config()
        assert config is not None
        assert "ragserver" in config.nodes
        assert "jetson" in config.nodes
    
    def test_load_from_path(self, tmp_path):
        """Should load from specified path."""
        yaml_content = """
nodes:
  test:
    ip: 10.0.0.1
    hostname: test
    services: []
"""
        config_file = tmp_path / "cluster.yaml"
        config_file.write_text(yaml_content)
        
        config = load_config(config_file)
        assert "test" in config.nodes


class TestGetNode:
    """Test node retrieval."""
    
    def test_get_existing_node(self):
        """Should return node config for existing node."""
        node = get_node("ragserver")
        assert node.ip == "10.0.0.13"
        assert node.hostname == "ragserver"
    
    def test_get_nonexistent_node(self):
        """Should raise KeyError for nonexistent node."""
        with pytest.raises(KeyError):
            get_node("nonexistent")


class TestGetServiceConfig:
    """Test service configuration retrieval."""
    
    def test_get_existing_service(self):
        """Should return service config for existing service."""
        service = get_service_config("ragserver", "qwen-tts")
        assert service.name == "qwen-tts"
        assert service.port == 8000
        assert service.health_endpoint == "/health"
    
    def test_get_nonexistent_service(self):
        """Should raise KeyError for nonexistent service."""
        with pytest.raises(KeyError):
            get_service_config("ragserver", "nonexistent")


class TestGetServiceUrl:
    """Test service URL generation."""
    
    def test_get_url(self):
        """Should generate correct URL."""
        url = get_service_url("ragserver", "qwen-tts")
        assert url == "http://10.0.0.13:8000"
    
    def test_get_url_custom_protocol(self):
        """Should support custom protocol."""
        url = get_service_url("ragserver", "qwen-tts", protocol="https")
        assert url == "https://10.0.0.13:8000"


class TestHasService:
    """Test service existence checking."""
    
    def test_existing_service(self):
        """Should return True for existing service."""
        assert has_service("ragserver", "qwen-tts") is True
    
    def test_nonexistent_service(self):
        """Should return False for nonexistent service."""
        assert has_service("ragserver", "nonexistent") is False


class TestListServices:
    """Test service listing."""
    
    def test_list_all_services(self):
        """Should list all services."""
        services = list_services()
        assert len(services) > 0
        assert any(s[1] == "qwen-tts" for s in services)
    
    def test_list_services_for_node(self):
        """Should filter by node."""
        services = list_services("ragserver")
        assert all(s[0] == "ragserver" for s in services)


class TestConvenienceFunctions:
    """Test convenience functions."""
    
    def test_get_llm_url(self):
        """Should return LLM URL."""
        from cluster_config import get_llm_url
        assert get_llm_url() == "http://10.0.0.13:8080"
    
    def test_get_tts_url(self):
        """Should return TTS URL."""
        from cluster_config import get_tts_url
        assert get_tts_url() == "http://10.0.0.13:8000"
    
    def test_get_lightrag_url(self):
        """Should return LightRAG URL."""
        from cluster_config import get_lightrag_url
        assert get_lightrag_url() == "http://10.0.0.13:9621"
    
    def test_get_orchestrator_url(self):
        """Should return orchestrator URL."""
        from cluster_config import get_orchestrator_url
        assert get_orchestrator_url() == "http://10.0.0.20:8200"
