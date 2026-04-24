# Cluster Configuration

Central configuration repository for the home cluster. Contains service definitions, node configurations, and service discovery utilities.

## Usage

Install as a dependency in your projects:

```bash
pip install git+https://github.com/danielnewman09/cluster-config.git
```

Or for development:

```bash
pip install -e git+https://github.com/danielnewman09/cluster-config.git#egg=cluster-config
```

## Service Discovery

```python
from cluster_config import get_service_url, get_service_config

# Get service URL
tts_url = get_service_url("ragserver", "qwen-tts")  # http://10.0.0.13:8000
llm_url = get_service_url("ragserver", "llm")  # http://10.0.0.13:8080

# Get full service config
config = get_service_config("ragserver", "qwen-tts")
print(config.health_endpoint)  # /health
print(config.timeout_seconds)  # 300.0

# Check if service exists
if has_service("ragserver", "qwen-tts"):
    ...
```

## Configuration

The `cluster.yaml` file defines all nodes and services:

```yaml
nodes:
  ragserver:
    ip: 10.0.0.13
    hostname: ragserver
    aliases: [llm, lightrag, tts]
    services:
      - name: qwen-tts
        port: 8000
        type: qwen-tts-service
        health_endpoint: /health
```

## Available Services

| Node | Service | URL | Purpose |
|------|---------|-----|---------|
| ragserver | llm | http://10.0.0.13:8080 | LLM inference (Qwen3.5) |
| ragserver | embed | http://10.0.0.13:8081 | Embeddings (nomic-embed) |
| ragserver | lightrag | http://10.0.0.13:9621 | LightRAG knowledge base |
| ragserver | qwen-tts | http://10.0.0.13:8000 | TTS (Qwen3-TTS) |
| pi0 | plan-viewer | http://10.0.0.24:8199 | Hermes plan viewer |
| jetson | tool-router | http://10.0.0.20:8100 | Tool routing service |
| jetson | cluster-orchestrator | http://10.0.0.20:8200 | Cluster health monitoring |

## Environment Variables

Override service URLs with environment variables:

```bash
export QWEN_TTS_SERVICE_URL=http://10.0.0.13:8000
export LLM_SERVICE_URL=http://10.0.0.13:8080
```

## License

MIT
