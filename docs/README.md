# SWORG-v2 Documentation

## 📋 Table of Contents

1. [Overview](#overview)
2. [Architecture](#architecture)
3. [Getting Started](#getting-started)
4. [Running Tests](#running-tests)
5. [API Reference](#api-reference)
6. [Troubleshooting](#troubleshooting)

---

## Overview

SWORG-v2 is an AI-powered software generation system that uses DeepAgents and Qwen 30B to automatically create full-stack applications from Terms of Reference (TOR).

### Key Features

- **Two-Phase Generation**: Design → Implementation
- **Infrastructure Provisioning**: Auto-creates Docker Compose for DB, Redis
- **Automated Testing**: Runs unit tests and smoke tests in Docker sandbox
- **Multi-Agent System**: Lead Coder coordinates sub-agents for each task

---

## Architecture

### System Flow

```
┌─────────────────────────────────────────────────────────────┐
│  PHASE 1: Requirement & Design                              │
│  tor.txt → SA Agent → Architect → architecture.md          │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│  PHASE 1.5: Infrastructure Provisioning                     │
│  Create docker-compose.yml → Start DB + Redis              │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│  PHASE 2: Execution & Coding (DeepAgents)                   │
│  Lead Coder → write_todos → task(sub-agents) → Code        │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│  PHASE 3: Testing & QA                                      │
│  docker-compose up → pytest → smoke tests → ✅             │
└─────────────────────────────────────────────────────────────┘
```

### Project Structure

```
sworg-v2/
├── main.py                  # Entry point
├── requirements.txt         # Python dependencies
├── tor.txt                  # Input requirements
├── .env                     # Configuration (vLLM URL, etc.)
│
├── core/
│   ├── config.py            # Settings
│   └── llm.py               # Qwen 30B setup
│
├── tools/
│   ├── docker_tools.py      # Docker execution tools
│   └── filesystem_tools.py  # File read/write/edit tools
│
├── agents/
│   ├── sa_architect.py      # Phase 1: SA + Architect
│   └── lead_coder.py        # Phase 2: Lead Coder (DeepAgent)
│
└── workspace/               # Generated code output
    ├── architecture.md      # Design document
    ├── docker-compose.yml   # Infrastructure
    ├── backend/             # Generated backend code
    │   ├── app/
    │   │   ├── main.py
    │   │   ├── models/
    │   │   ├── api/
    │   │   └── tests/
    │   └── requirements.txt
    └── smoke_test.py        # Integration tests
```

---

## Getting Started

### Prerequisites

1. **Docker Desktop** installed and running
2. **Python 3.10+** installed
3. **vLLM server** running Qwen model

### Installation

```bash
# Clone or navigate to project
cd sworg-v2

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # macOS/Linux
# or: .\venv\Scripts\Activate  # Windows

# Install dependencies
pip install -r requirements.txt
```

### Configure vLLM Connection

Edit `.env` file:

```bash
# Local vLLM server
VLLM_BASE_URL=http://localhost:8000/v1

# External vLLM server (WSL2, remote, etc.)
VLLM_BASE_URL=http://192.168.1.100:8000/v1

# Model name (must match what's loaded in vLLM)
VLLM_MODEL=qwen3-coder:30b

# API key (if required)
VLLM_API_KEY=local-key
```

### Run SWORG-v2

```bash
# Make sure vLLM is running
vllm serve Qwen/Qwen3-Coder-30B --port 8000 --host 0.0.0.0

# Run the generator
python main.py

# Optional: isolate output to workspace/<name>/
python main.py --name test
```

---

## Running Tests

### Understanding the Testing Strategy

SWORG-v2 uses a **3-layer testing approach**:

```
┌─────────────────────────────────────────┐
│  Layer 3: End-to-End (Smoke Tests)      │
│  - Full API integration tests           │
│  - Requires: Docker + DB + Redis        │
└─────────────────────────────────────────┘
              ↑
┌─────────────────────────────────────────┐
│  Layer 2: Integration Tests             │
│  - API endpoint tests                   │
│  - Database interaction tests           │
│  - Requires: Docker + DB                │
└─────────────────────────────────────────┘
              ↑
┌─────────────────────────────────────────┐
│  Layer 1: Unit Tests                    │
│  - Individual function tests            │
│  - Model validation tests               │
│  - Requires: Python only                │
└─────────────────────────────────────────┘
```

### How Tests Run in Docker

#### 1. Infrastructure Setup

When `main.py` runs, it automatically:

```python
# Phase 1.5: Start infrastructure
docker_compose_up.invoke({})
# → Starts: PostgreSQL, Redis

# Verify services are ready
docker_check_service_health.invoke({"service": "db"})
docker_check_service_health.invoke({"service": "redis"})
```

#### 2. Test Execution Flow

```python
# Phase 3: Run tests
# 1. Smoke tests (import verification)
docker_execute.invoke({
    "command": "cd /workspace && python smoke_test.py",
    "target": "host"
})

# 2. Unit tests (pytest)
docker_execute.invoke({
    "command": "cd /workspace/backend && pytest tests/ -v",
    "target": "backend"  # Runs inside backend container
})

# 3. Integration tests (API + DB)
docker_execute.invoke({
    "command": "cd /workspace/backend && pytest tests/integration/ -v",
    "target": "backend"
})
```

#### 3. Docker Container Targets

The `docker_execute` tool supports multiple targets:

| Target | Container | Use Case |
|--------|-----------|----------|
| `host` | N/A | Docker compose, file operations |
| `backend` | `sworg_backend_1` | Run pytest, pip install |
| `db` | `sworg_db_1` | psql, database checks |
| `redis` | `sworg_redis_1` | redis-cli ping |

### Manual Testing

After generation completes, you can run tests manually:

```bash
# Navigate to workspace
cd workspace

# Start infrastructure
docker-compose up -d db redis

# Wait for services to be ready
sleep 10

# Run smoke tests
python smoke_test.py

# Run unit tests in Docker
docker exec sworg_backend_1 sh -c "cd /workspace/backend && pytest tests/ -v"

# Run integration tests
docker exec sworg_backend_1 sh -c "cd /workspace/backend && pytest tests/integration/ -v"

# View test coverage
docker exec sworg_backend_1 sh -c "cd /workspace/backend && pytest --cov=app tests/"

# Stop infrastructure
docker-compose down
```

### Test File Structure

```
workspace/
├── smoke_test.py              # End-to-end smoke tests
└── backend/
    └── tests/
        ├── __init__.py
        ├── conftest.py        # Pytest fixtures
        ├── test_main.py       # Basic tests
        ├── test_auth.py       # Authentication tests
        ├── test_users.py      # User API tests
        ├── test_tasks.py      # Task API tests
        ├── test_projects.py   # Project API tests
        └── integration/
            ├── test_db.py     # Database integration
            └── test_api.py    # Full API integration
```

### Example Test Output

```bash
$ docker exec sworg_backend_1 pytest tests/ -v

============================= test session starts ==============================
platform linux -- Python 3.11.0, pytest-8.0.0, pluggy-1.6.0
rootdir: /workspace/backend
plugins: anyio-4.12.1, asyncio-1.3.0
collected 15 items

tests/test_main.py::test_basic_functionality PASSED                      [  6%]
tests/test_auth.py::test_register_user PASSED                            [ 13%]
tests/test_auth.py::test_login_success PASSED                            [ 20%]
tests/test_auth.py::test_login_failure PASSED                            [ 26%]
tests/test_users.py::test_get_profile PASSED                             [ 33%]
tests/test_users.py::test_update_profile PASSED                          [ 40%]
tests/test_tasks.py::test_create_task PASSED                             [ 46%]
tests/test_tasks.py::test_get_tasks PASSED                               [ 53%]
tests/test_tasks.py::test_update_task_status PASSED                      [ 60%]
tests/test_tasks.py::test_delete_task PASSED                             [ 67%]
tests/test_projects.py::test_create_project PASSED                       [ 73%]
tests/test_projects.py::test_add_task_to_project PASSED                  [ 80%]
tests/test_projects.py::test_get_project_tasks PASSED                    [ 86%]
tests/integration/test_db.py::test_database_connection PASSED            [ 93%]
tests/integration/test_api.py::test_full_workflow PASSED                 [100%]

============================== 15 passed in 2.34s ==============================
```

---

## API Reference

### Generated API Endpoints

After generation, your application will have these endpoints:

#### Authentication

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/auth/register` | Register new user |
| POST | `/api/v1/auth/login` | User login |
| POST | `/api/v1/auth/logout` | User logout |
| GET | `/api/v1/auth/me` | Get current user |

#### Users

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/v1/users/profile` | Get user profile |
| PUT | `/api/v1/users/profile` | Update profile |

#### Tasks

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/v1/tasks` | List tasks |
| POST | `/api/v1/tasks` | Create task |
| GET | `/api/v1/tasks/{id}` | Get task by ID |
| PUT | `/api/v1/tasks/{id}` | Update task |
| DELETE | `/api/v1/tasks/{id}` | Delete task |

#### Projects

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/v1/projects` | List projects |
| POST | `/api/v1/projects` | Create project |
| GET | `/api/v1/projects/{id}` | Get project |
| PUT | `/api/v1/projects/{id}` | Update project |
| DELETE | `/api/v1/projects/{id}` | Delete project |

---

## Troubleshooting

### vLLM Connection Issues

**Error**: `Connection error` or `Request timed out`

**Solutions**:
```bash
# 1. Verify vLLM is running
curl http://localhost:8000/v1/models

# 2. Check firewall/port forwarding (for WSL2)
netsh interface portproxy add v4tov4 listenport=8000 connectport=8000 connectaddress=172.20.12.7

# 3. Update .env with correct URL
VLLM_BASE_URL=http://your-server-ip:8000/v1
```

### Docker Issues

**Error**: `Cannot connect to the Docker daemon`

**Solutions**:
```bash
# macOS: Start Docker Desktop
# Linux: sudo systemctl start docker

# Verify Docker is running
docker ps

# Test docker-compose
cd workspace
docker-compose up -d
```

### Test Failures

**Error**: Tests fail with database connection errors

**Solutions**:
```bash
# 1. Ensure DB container is running
docker-compose ps

# 2. Check DB logs
docker-compose logs db

# 3. Verify connection string
# Should be: postgresql://user:pass@db:5432/appdb
# NOT: postgresql://user:pass@localhost:5432/appdb

# 4. Wait for DB to be ready
docker exec sworg_db_1 pg_isready
```

### Agent Doesn't Create All Files

**Symptoms**: Only `docker-compose.yml` and `architecture.md` created

**Solutions**:
1. Check logs for `[📝 Write File]` messages
2. Increase `LLM_MAX_TOKENS` in `core/config.py`
3. Add more explicit instructions in system prompt
4. Run again with more specific TOR

---

## License

MIT License
