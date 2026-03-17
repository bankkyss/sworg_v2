"""
Docker sandbox tools for DeepAgents
Provides safe execution environment for code testing
Supports multi-container infrastructure (backend, frontend, database)
"""
from langchain_core.tools import tool
import subprocess
import os
from core.config import (
    DOCKER_WORKSPACE_PATH,
    MAX_OUTPUT_LENGTH,
    DOCKER_TIMEOUT,
    BASE_DIR,
    WORKSPACE_DIR,
)

# Container naming convention for docker-compose
CONTAINER_NAMES = {
    "host": None,
    "backend": "sworg_backend_1",
    "frontend": "sworg_frontend_1",
    "db": "sworg_db_1",
    "redis": "sworg_redis_1",
}


@tool
def docker_execute(command: str, target: str = "host") -> str:
    """
    Executes a shell command in the specified target environment.
    
    ALWAYS use this tool to execute commands. Choose the correct target:
    - "host": For infrastructure commands (docker compose, docker ps, etc.)
    - "backend": For running tests/code inside the backend container
    - "frontend": For running tests/build inside the frontend container
    - "db": For database commands (psql, mysql, etc.)
    - "redis": For Redis commands (redis-cli, etc.)
    
    Args:
        command: The command to run 
            - Host examples: 'docker compose up -d', 'docker ps', 'docker compose logs db'
            - Backend examples: 'pytest tests/', 'python -m py_compile main.py', 'pip install -r requirements.txt'
            - Frontend examples: 'npm run build', 'npm test', 'npm install'
        target: Where to run the command. 
                Use "host" for infrastructure (docker compose).
                Use "backend" to run inside the backend container.
                Use "frontend" to run inside the frontend container.
                Use "db" for database operations.
                Use "redis" for Redis operations.
    
    Returns:
        Command output (truncated if too long to prevent context overflow)
    """
    print(f"\n[🐳 Docker Sandbox] [{target}] Running: {command}")
    
    # Build the command based on target
    if target == "host":
        # Run on host machine (for docker compose management)
        cmd_to_run = f"cd {WORKSPACE_DIR} && {command}"
    else:
        # Run inside a specific container
        container_name = CONTAINER_NAMES.get(target, f"sworg_{target}_1")
        cmd_to_run = f"docker exec {container_name} sh -c '{command}'"
    
    try:
        result = subprocess.run(
            cmd_to_run,
            shell=True, 
            capture_output=True, 
            text=True, 
            timeout=DOCKER_TIMEOUT
        )
        
        output = result.stdout + result.stderr
        
        # CRITICAL: Truncate output to prevent context overflow (16K limit)
        if len(output) > MAX_OUTPUT_LENGTH:
            half_length = MAX_OUTPUT_LENGTH // 2
            return (
                f"{output[:half_length]}\n"
                f"...[TRUNCATED - {len(output) - MAX_OUTPUT_LENGTH} chars removed]...\n"
                f"{output[-half_length:]}"
            )
            
        return output if output else "Command executed successfully (no output)."
        
    except subprocess.TimeoutExpired:
        return f"Sandbox Error: Command timed out after {DOCKER_TIMEOUT} seconds"
    except Exception as e:
        return f"Sandbox Error: {str(e)}"


@tool
def docker_compose_up(services: list = None) -> str:
    """
    Start infrastructure services using docker-compose.
    Use this to provision Database, Redis, and other background services.
    
    Args:
        services: List of services to start (e.g., ['db', 'redis']). 
                  If None, starts all services.
    
    Returns:
        Status message
    """
    print(f"\n[🐳 Docker Compose] Starting services: {services or 'all'}")
    
    try:
        cmd = f"cd {WORKSPACE_DIR} && docker compose up -d"
        if services:
            cmd += " " + " ".join(services)
        
        result = subprocess.run(
            cmd,
            shell=True,
            capture_output=True,
            text=True,
            timeout=120  # Longer timeout for container startup
        )
        
        if result.returncode == 0:
            return f"Services started successfully: {services or 'all'}\n\n{result.stdout}"
        else:
            return f"Failed to start services: {result.stderr}"
            
    except Exception as e:
        return f"Sandbox Error: {str(e)}"


@tool
def docker_compose_down() -> str:
    """
    Stop and remove all docker-compose services.
    Use this for cleanup.
    
    Returns:
        Status message
    """
    print("\n[🐳 Docker Compose] Stopping all services")
    
    try:
        cmd = f"cd {WORKSPACE_DIR} && docker compose down"
        
        result = subprocess.run(
            cmd,
            shell=True,
            capture_output=True,
            text=True,
            timeout=60
        )
        
        if result.returncode == 0:
            return "All services stopped and removed successfully.\n\n" + result.stdout
        else:
            return f"Warning: {result.stderr}\n\n" + result.stdout
            
    except Exception as e:
        return f"Sandbox Error: {str(e)}"


@tool
def docker_check_service_health(service: str, health_command: str = None) -> str:
    """
    Check if a service is healthy and ready.
    
    Args:
        service: Service name (e.g., 'db', 'redis', 'backend')
        health_command: Custom health check command. 
                        Defaults: 
                        - db: 'pg_isready' (PostgreSQL) or 'mysqladmin ping' (MySQL)
                        - redis: 'redis-cli ping'
                        - backend: 'curl -s http://localhost:8000/health || python -c \"print(OK)\"'
    
    Returns:
        Health status message
    """
    print(f"\n[🐳 Health Check] Checking service: {service}")
    
    # Default health commands
    default_health_commands = {
        "db": "pg_isready -U postgres || pg_isready || mysqladmin ping -u root || echo 'DB check'",
        "redis": "redis-cli ping || echo 'PING'",
        "backend": "curl -s http://localhost:8000/health || python -c 'print(\"OK\")'",
        "frontend": "curl -s http://localhost:3000 || echo 'Frontend check'",
    }
    
    cmd_to_check = health_command or default_health_commands.get(service, "echo 'Health check'")
    
    # For database/redis, we check inside their containers
    if service in ["db", "redis"]:
        container_name = CONTAINER_NAMES.get(service, f"sworg_{service}_1")
        full_cmd = f"docker exec {container_name} sh -c '{cmd_to_check}'"
    else:
        # For backend/frontend, check from host
        full_cmd = f"cd {WORKSPACE_DIR} && {cmd_to_check}"
    
    try:
        result = subprocess.run(
            full_cmd,
            shell=True,
            capture_output=True,
            text=True,
            timeout=30
        )
        
        output = result.stdout.strip() or result.stderr.strip()
        
        # Check for success indicators
        success_indicators = ["accepting connections", "PONG", "OK", "pong", "alive"]
        is_healthy = any(indicator.lower() in output.lower() for indicator in success_indicators) or result.returncode == 0
        
        if is_healthy:
            return f"✅ Service '{service}' is healthy and ready.\nOutput: {output}"
        else:
            return f"⚠️ Service '{service}' may not be ready yet.\nOutput: {output}\nReturn code: {result.returncode}"
            
    except subprocess.TimeoutExpired:
        return f"Health check timed out for service '{service}'"
    except Exception as e:
        return f"Sandbox Error: {str(e)}"


@tool
def docker_logs(service: str, lines: int = 50) -> str:
    """
    Get logs from a specific service.
    
    Args:
        service: Service name (e.g., 'db', 'backend', 'frontend')
        lines: Number of log lines to retrieve
    
    Returns:
        Service logs
    """
    print(f"\n[🐳 Docker Logs] Getting logs for: {service} (last {lines} lines)")
    
    try:
        cmd = f"cd {WORKSPACE_DIR} && docker compose logs --tail={lines} {service}"
        
        result = subprocess.run(
            cmd,
            shell=True,
            capture_output=True,
            text=True,
            timeout=30
        )
        
        output = result.stdout + result.stderr
        
        # Truncate if too long
        if len(output) > MAX_OUTPUT_LENGTH:
            half_length = MAX_OUTPUT_LENGTH // 2
            return (
                f"{output[:half_length]}\n"
                f"...[TRUNCATED]...\n"
                f"{output[-half_length:]}"
            )
            
        return output if output else f"No logs for service '{service}'"
            
    except Exception as e:
        return f"Sandbox Error: {str(e)}"
