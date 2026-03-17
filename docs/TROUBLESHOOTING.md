# Troubleshooting Guide

## Common Issues and Solutions

---

## Installation Issues

### Issue: `pip install -r requirements.txt` fails

**Error:**
```
ERROR: Could not find a version that satisfies the requirement langchain>=0.3.0
```

**Solutions:**

1. **Upgrade pip:**
```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

2. **Use Python 3.10+:**
```bash
python3 --version  # Should be 3.10 or higher
```

3. **Clear pip cache:**
```bash
pip cache purge
pip install -r requirements.txt
```

4. **Install packages individually:**
```bash
pip install langchain langchain-core langchain-openai langgraph
pip install deepagents docker python-dotenv httpx
pip install pytest pytest-asyncio
```

---

### Issue: Virtual environment activation fails

**Error (macOS/Linux):**
```
bash: venv/bin/activate: No such file or directory
```

**Solutions:**

1. **Recreate virtual environment:**
```bash
rm -rf venv
python3 -m venv venv
source venv/bin/activate
```

2. **Check Python installation:**
```bash
which python3
python3 --version
```

3. **Use alternative venv command:**
```bash
python3 -m venv venv
. venv/bin/activate  # Note the dot
```

**Error (Windows):**
```
.\venv\Scripts\Activate.ps1 cannot be loaded
```

**Solutions:**

1. **Enable script execution:**
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
.\venv\Scripts\Activate.ps1
```

2. **Use CMD instead:**
```cmd
venv\Scripts\activate.bat
```

---

## vLLM Connection Issues

### Issue: Connection refused

**Error:**
```
❌ Failed to connect to vLLM server!
Error: Connection error.
```

**Solutions:**

1. **Check if vLLM is running:**
```bash
curl http://localhost:8000/v1/models
```

Expected output:
```json
{"object":"list","data":[{"id":"qwen3-coder:30b",...}]}
```

2. **Start vLLM server:**
```bash
vllm serve Qwen/Qwen3-Coder-30B --port 8000 --host 0.0.0.0
```

3. **Check firewall:**
```bash
# macOS
sudo lsof -i :8000

# Linux
sudo netstat -tulpn | grep 8000
```

4. **Update .env with correct URL:**
```bash
# For local server
VLLM_BASE_URL=http://localhost:8000/v1

# For WSL2 server
VLLM_BASE_URL=http://172.20.12.7:8000/v1

# For remote server
VLLM_BASE_URL=http://your-server.com:8000/v1
```

5. **Test connection from Python:**
```bash
source venv/bin/activate
python -c "
from openai import OpenAI
client = OpenAI(base_url='http://localhost:8000/v1', api_key='local-key')
print(client.models.list())
"
```

---

### Issue: Request timeout

**Error:**
```
Error: Request timed out.
```

**Solutions:**

1. **Increase timeout in config:**
```python
# core/config.py
LLM_TIMEOUT = 600  # 10 minutes
```

2. **Check network latency:**
```bash
ping your-server.com
```

3. **Reduce model load:**
```bash
# Use smaller model or quantized version
vllm serve Qwen/Qwen3-Coder-30B-A3B-FP8 --port 8000
```

4. **Check server resources:**
```bash
# GPU memory
nvidia-smi

# System memory
free -h
```

---

### Issue: Model not found

**Error:**
```
Error: model 'qwen3-coder-30b-a3b-fp8' not found
```

**Solutions:**

1. **Check available models:**
```bash
curl http://localhost:8000/v1/models
```

2. **Update .env with correct model name:**
```bash
# Match the model name from vLLM output
VLLM_MODEL=qwen3-coder:latest
```

3. **Load model in vLLM:**
```bash
vllm serve Qwen/Qwen3-Coder-30B --port 8000
```

---

## Docker Issues

### Issue: Cannot connect to Docker daemon

**Error:**
```
Error: Cannot connect to the Docker daemon at unix:///var/run/docker.sock.
```

**Solutions:**

1. **Start Docker Desktop** (macOS/Windows)

2. **Start Docker service** (Linux):
```bash
sudo systemctl start docker
sudo systemctl enable docker  # Auto-start on boot
```

3. **Add user to docker group** (Linux):
```bash
sudo usermod -aG docker $USER
newgrp docker
```

4. **Test Docker:**
```bash
docker ps
docker run hello-world
```

---

### Issue: Container fails to start

**Error:**
```
Error: Container 'sworg_db_1' exited with code 1
```

**Solutions:**

1. **Check container logs:**
```bash
cd workspace
docker-compose logs db
docker-compose logs backend
```

2. **Check docker-compose.yml:**
```yaml
# Ensure correct syntax
version: '3.8'
services:
  db:
    image: postgres:13
    environment:
      POSTGRES_DB: appdb
      POSTGRES_USER: user
      POSTGRES_PASSWORD: password
```

3. **Rebuild containers:**
```bash
docker-compose down
docker-compose build --no-cache
docker-compose up -d
```

4. **Check port conflicts:**
```bash
# Check if port 5432 is in use
lsof -i :5432

# Change port in docker-compose.yml
ports:
  - "5433:5432"  # Use 5433 instead
```

---

### Issue: Database connection fails

**Error:**
```
psycopg2.OperationalError: could not connect to server
```

**Solutions:**

1. **Check DB container is running:**
```bash
docker-compose ps
```

2. **Verify connection string:**
```python
# Should use service name 'db', not 'localhost'
DATABASE_URL=postgresql://user:password@db:5432/appdb
```

3. **Wait for DB to be ready:**
```bash
# Check if DB accepts connections
docker exec sworg_db_1 pg_isready

# Wait script
until docker exec sworg_db_1 pg_isready; do
  sleep 1
done
```

4. **Check database logs:**
```bash
docker-compose logs db | tail -100
```

5. **Reset database:**
```bash
docker-compose down -v  # Remove volumes
docker-compose up -d db
```

---

### Issue: Docker compose command not found

**Error:**
```
bash: docker-compose: command not found
```

**Solutions:**

1. **Use new Docker Compose V2:**
```bash
docker compose up -d  # Note: no hyphen
```

2. **Install docker-compose:**
```bash
# macOS (Homebrew)
brew install docker-compose

# Linux
sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose
```

3. **Update code to use correct command:**
```python
# tools/docker_tools.py
# Use 'docker compose' (V2) instead of 'docker-compose' (V1)
```

---

## Agent Issues

### Issue: Agent doesn't create all files

**Symptoms:**
- Only `architecture.md` and `docker-compose.yml` created
- No backend code generated

**Solutions:**

1. **Check logs for `[📝 Write File]` messages:**
```bash
python main.py 2>&1 | grep "Write File"
```

2. **Increase max_tokens:**
```python
# core/config.py
LLM_MAX_TOKENS = 8192  # Increase from 4096
```

3. **Add explicit instructions in system prompt:**
```python
# agents/lead_coder.py
system_prompt = """
IMPORTANT: You must actually create ALL files using write_file tool.
Do not just describe what to do - USE THE TOOL!
"""
```

4. **Run again with more specific TOR:**
```txt
# tor.txt
Be sure to create:
- backend/main.py
- backend/models/user.py
- backend/api/auth.py
- backend/tests/test_auth.py
```

---

### Issue: Agent runs forever

**Symptoms:**
- Agent keeps making API calls
- Never completes Phase 2

**Solutions:**

1. **Set timeout in main.py:**
```python
import signal

def timeout_handler(signum, frame):
    raise TimeoutError("Agent took too long")

signal.signal(signal.SIGALRM, timeout_handler)
signal.alarm(600)  # 10 minutes timeout

try:
    result = run_lead_coder(arch_spec, workspace)
finally:
    signal.alarm(0)
```

2. **Reduce todo items:**
```python
# Limit todos in system prompt
"Create a todo list with maximum 10 items"
```

3. **Check for infinite loops:**
```bash
python main.py 2>&1 | grep -E "(task|todo)" | tail -50
```

---

### Issue: Sub-agents not working

**Symptoms:**
- Lead Coder doesn't spawn sub-agents
- All work done by main agent

**Solutions:**

1. **Enable SubAgentMiddleware:**
```python
from deepagents.middleware import SubAgentMiddleware

agent = create_deep_agent(
    model=llm,
    system_prompt=system_prompt,
    tools=all_tools,
    middleware=[SubAgentMiddleware()],
)
```

2. **Check DeepAgents version:**
```bash
pip show deepagents
# Should be >= 0.4.0
```

3. **Update system prompt:**
```python
system_prompt = """
Use the `task` tool to spawn sub-agents for each todo item.
Do not do all work yourself - delegate to sub-agents!
"""
```

---

## Testing Issues

### Issue: Tests fail with import errors

**Error:**
```
ModuleNotFoundError: No module named 'app'
```

**Solutions:**

1. **Install backend dependencies:**
```bash
cd workspace/backend
pip install -r requirements.txt
```

2. **Add backend to PYTHONPATH:**
```bash
export PYTHONPATH=/path/to/workspace/backend:$PYTHONPATH
```

3. **Run tests from correct directory:**
```bash
cd workspace/backend
pytest tests/ -v
```

4. **Check __init__.py files exist:**
```bash
find backend -name "__init__.py"
# Should exist in: backend/, backend/app/, backend/app/models/, etc.
```

---

### Issue: Tests hang forever

**Error:**
```
tests/test_auth.py::test_login
```

**Solutions:**

1. **Add timeout to pytest:**
```bash
pytest tests/ -v --timeout=60
```

2. **Check database connection:**
```bash
docker-compose ps
docker-compose logs db
```

3. **Run single test:**
```bash
pytest tests/test_auth.py::test_login -v -s
```

4. **Check for deadlocks:**
```bash
docker exec sworg_db_1 psql -U user -d appdb -c "SELECT * FROM pg_stat_activity;"
```

---

### Issue: Smoke tests fail

**Error:**
```
❌ Import test failed: No module named 'app'
```

**Solutions:**

1. **Fix smoke_test.py path:**
```python
# smoke_test.py
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'backend'))
```

2. **Install backend as package:**
```bash
cd workspace/backend
pip install -e .
```

3. **Run smoke test manually:**
```bash
cd workspace
python -c "import sys; sys.path.insert(0, 'backend'); from app.main import app; print('OK')"
```

---

## Performance Issues

### Issue: Slow code generation

**Symptoms:**
- Phase 2 takes > 30 minutes
- Many API timeouts

**Solutions:**

1. **Use faster model:**
```bash
# Use quantized model
vllm serve Qwen/Qwen3-Coder-30B-A3B-FP8 --port 8000
```

2. **Reduce context size:**
```python
# core/config.py
LLM_MAX_TOKENS = 2048  # Reduce from 4096
```

3. **Batch file creation:**
```python
# System prompt
"Create multiple files in single write_file call when possible"
```

4. **Check network latency:**
```bash
ping your-vllm-server.com
```

---

### Issue: Out of memory

**Error:**
```
CUDA out of memory
```

**Solutions:**

1. **Use smaller model:**
```bash
vllm serve Qwen/Qwen3-Coder-7B --port 8000
```

2. **Reduce GPU memory:**
```bash
vllm serve Qwen/Qwen3-Coder-30B --gpu-memory-utilization 0.8 --port 8000
```

3. **Use CPU offloading:**
```bash
vllm serve Qwen/Qwen3-Coder-30B --enforce-eager --port 8000
```

4. **Close other GPU applications:**
```bash
nvidia-smi
# Kill processes using GPU memory
```

---

## File System Issues

### Issue: Permission denied

**Error:**
```
PermissionError: [Errno 13] Permission denied: 'workspace/backend'
```

**Solutions:**

1. **Fix permissions:**
```bash
chmod -R u+w workspace/
```

2. **Run as owner:**
```bash
sudo chown -R $USER:$USER workspace/
```

3. **Check Docker volume permissions:**
```bash
docker-compose down
sudo chown -R $USER:$USER workspace/
docker-compose up -d
```

---

### Issue: File not created

**Error:**
```
FileNotFoundError: [Errno 2] No such file or directory
```

**Solutions:**

1. **Ensure parent directories exist:**
```python
# tools/filesystem_tools.py
path.parent.mkdir(parents=True, exist_ok=True)
```

2. **Check workspace path:**
```python
print(f"Workspace: {workspace}")
print(f"Exists: {os.path.exists(workspace)}")
```

3. **Create workspace manually:**
```bash
mkdir -p workspace/backend/app/models
mkdir -p workspace/backend/tests
```

---

## Getting Help

### Debug Mode

Enable debug logging:

```python
# main.py
import logging
logging.basicConfig(level=logging.DEBUG)
```

### Collect Logs

```bash
# Run and save logs
python main.py 2>&1 | tee sworg.log

# Search logs
grep -E "(ERROR|WARNING|Failed)" sworg.log
```

### System Information

```bash
# Collect system info
python -c "
import platform, sys
print(f'Python: {sys.version}')
print(f'OS: {platform.platform()}')
print(f'Architecture: {platform.architecture()}')
"

# Docker info
docker info

# GPU info
nvidia-smi
```

### Contact Support

If issues persist:
- Check GitHub Issues
- Join Discord community
- Email: support@sworg.example.com

---

## Quick Reference

| Issue | Quick Fix |
|-------|-----------|
| vLLM connection | `curl http://localhost:8000/v1/models` |
| Docker not running | `docker ps` |
| Import errors | `pip install -r requirements.txt` |
| Permission denied | `chmod -R u+w workspace/` |
| Tests hang | `pytest --timeout=60` |
| Agent loops | Check todos count |
| OOM error | Use smaller model |

---

## Additional Resources

- [Main Documentation](README.md)
- [Architecture Guide](ARCHITECTURE.md)
- [Testing Guide](TESTING.md)
- [API Reference](API.md)
