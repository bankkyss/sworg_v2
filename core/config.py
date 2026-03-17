"""
Configuration settings for SWORG-v2
"""
import os

# Base paths
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORKSPACE_DIR = os.path.join(BASE_DIR, "workspace")

# LLM Configuration
# Model name - can be overridden with VLLM_MODEL environment variable
LLM_MODEL = os.getenv("VLLM_MODEL", "qwen3-coder-30b-a3b-fp8")

# vLLM Server URL - Change this to your external IP if needed
# Examples:
#   Local: "http://localhost:8000/v1"
#   External: "http://192.168.1.100:8000/v1"
#   Remote: "http://your-server.com:8000/v1"
LLM_BASE_URL = os.getenv("VLLM_BASE_URL", "http://localhost:8000/v1")

LLM_API_KEY = os.getenv("VLLM_API_KEY", "local-key")
LLM_TEMPERATURE = 0.0
LLM_MAX_TOKENS = 4096  # Increased for longer responses

# Connection settings
LLM_TIMEOUT = 300  # 5 minutes timeout for slow connections
LLM_MAX_RETRIES = 5

# Docker Configuration
DOCKER_CONTAINER_NAME = "my_sandbox"
DOCKER_WORKSPACE_PATH = "/app"
DOCKER_TIMEOUT = 60

# Output truncation limit (to prevent context overflow)
MAX_OUTPUT_LENGTH = 1500
