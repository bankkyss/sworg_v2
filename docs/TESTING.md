# Testing Guide

## 📋 Overview

This guide explains how SWORG-v2 runs unit tests in Docker containers.

---

## 🏗️ Testing Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Host Machine (macOS)                     │
│                                                             │
│  ┌───────────────────────────────────────────────────────┐ │
│  │              Docker Desktop / Hypervisor              │ │
│  │                                                       │ │
│  │  ┌─────────────────────────────────────────────────┐ │ │
│  │  │           Docker Network (bridge)               │ │ │
│  │  │                                                 │ │ │
│  │  │  ┌──────────────┐  ┌──────────────┐            │ │ │
│  │  │  │   backend    │  │  smoke_test  │            │ │ │
│  │  │  │   Container  │  │    (host)    │            │ │ │
│  │  │  │  :8000       │  │              │            │ │ │
│  │  │  └──────┬───────┘  └──────┬───────┘            │ │ │
│  │  │         │                 │                     │ │ │
│  │  │         └────────┬────────┘                     │ │ │
│  │  │                  │                              │ │ │
│  │  │         ┌────────▼────────┐                     │ │ │
│  │  │         │  PostgreSQL DB  │                     │ │ │
│  │  │         │    :5432        │                     │ │ │
│  │  │         └────────┬────────┘                     │ │ │
│  │  │                  │                              │ │ │
│  │  │         ┌────────▼────────┐                     │ │ │
│  │  │         │     Redis       │                     │ │ │
│  │  │         │    :6379        │                     │ │ │
│  │  │         └─────────────────┘                     │ │ │
│  │  │                                                 │ │ │
│  │  └─────────────────────────────────────────────────┘ │ │
│  └───────────────────────────────────────────────────────┘ │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

---

## 🧪 Test Layers

### Layer 1: Unit Tests

**Location**: `workspace/backend/tests/test_*.py`

**Purpose**: Test individual functions and classes

**Requirements**: Python only (no Docker needed)

**Example**:
```python
# workspace/backend/tests/test_users.py
import pytest
from app.models import User

def test_user_creation():
    user = User(username="test", email="test@example.com")
    assert user.username == "test"
    assert user.email == "test@example.com"

def test_password_hashing():
    user = User(username="test", password="secret123")
    assert user.password_hash != "secret123"
    assert len(user.password_hash) > 50
```

**Run Command**:
```bash
# On host (no Docker)
cd workspace/backend
pytest tests/test_users.py -v

# Or in Docker
docker exec sworg_backend_1 sh -c "cd /workspace/backend && pytest tests/test_users.py -v"
```

---

### Layer 2: Integration Tests

**Location**: `workspace/backend/tests/integration/test_*.py`

**Purpose**: Test API endpoints with database

**Requirements**: Docker + PostgreSQL container

**Example**:
```python
# workspace/backend/tests/integration/test_api.py
import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.database.session import get_db

client = TestClient(app)

def test_create_user():
    response = client.post(
        "/api/v1/auth/register",
        json={"username": "test", "password": "test123", "email": "test@example.com"}
    )
    assert response.status_code == 201
    assert "access_token" in response.json()

def test_authenticated_endpoint():
    # First login
    login_response = client.post(
        "/api/v1/auth/login",
        json={"username": "test", "password": "test123"}
    )
    token = login_response.json()["access_token"]
    
    # Then access protected endpoint
    headers = {"Authorization": f"Bearer {token}"}
    response = client.get("/api/v1/users/profile", headers=headers)
    assert response.status_code == 200
```

**Run Command**:
```bash
# Start infrastructure
cd workspace
docker-compose up -d db redis

# Wait for DB to be ready
sleep 10

# Run integration tests in Docker
docker exec sworg_backend_1 sh -c "cd /workspace/backend && pytest tests/integration/ -v"

# Stop infrastructure
docker-compose down
```

---

### Layer 3: Smoke Tests (End-to-End)

**Location**: `workspace/smoke_test.py`

**Purpose**: Verify entire system works together

**Requirements**: Full stack (Backend + DB + Redis)

**Example**:
```python
# workspace/smoke_test.py
#!/usr/bin/env python3
import requests
import time

BASE_URL = "http://localhost:8000"

def test_health():
    response = requests.get(f"{BASE_URL}/health")
    assert response.status_code == 200
    print("✅ Health endpoint OK")

def test_full_workflow():
    # Register
    r = requests.post(f"{BASE_URL}/api/v1/auth/register", 
                      json={"username": "test", "password": "test123", "email": "test@example.com"})
    assert r.status_code == 201
    
    # Login
    r = requests.post(f"{BASE_URL}/api/v1/auth/login",
                      json={"username": "test", "password": "test123"})
    assert r.status_code == 200
    token = r.json()["access_token"]
    
    # Create task
    headers = {"Authorization": f"Bearer {token}"}
    r = requests.post(f"{BASE_URL}/api/v1/tasks",
                      headers=headers,
                      json={"title": "Test Task", "description": "Test"})
    assert r.status_code == 201
    task_id = r.json()["id"]
    
    # Get task
    r = requests.get(f"{BASE_URL}/api/v1/tasks/{task_id}", headers=headers)
    assert r.status_code == 200
    
    print("✅ Full workflow test PASSED")

if __name__ == "__main__":
    test_health()
    test_full_workflow()
    print("🎉 All smoke tests PASSED!")
```

**Run Command**:
```bash
# Start full stack
cd workspace
docker-compose up -d

# Wait for backend to start
sleep 15

# Run smoke tests on host
python smoke_test.py

# Stop all
docker-compose down
```

---

## 🔄 Automated Test Flow in SWORG-v2

When you run `python main.py`, tests are executed automatically:

### Step-by-Step Flow

```python
# 1. Generate code (Phase 1-2)
# ... Agent creates backend/, tests/, etc. ...

# 2. Start infrastructure (Phase 3)
print("🐳 Starting infrastructure...")
docker_compose_up.invoke({})
# → Creates and starts: db, redis, backend containers

# 3. Verify services
print("🏥 Checking service health...")
docker_check_service_health.invoke({"service": "db"})
# → Returns: "✅ Service 'db' is healthy"
docker_check_service_health.invoke({"service": "redis"})
# → Returns: "✅ Service 'redis' is healthy"

# 4. Run smoke tests
print("📊 Running smoke tests...")
smoke_result = docker_execute.invoke({
    "command": "cd /workspace && python smoke_test.py",
    "target": "host"
})
# → Returns test output

# 5. Run unit tests
print("🧪 Running unit tests...")
pytest_result = docker_execute.invoke({
    "command": "cd /workspace/backend && pip install -q pytest && pytest tests/ -v",
    "target": "backend"
})
# → Returns: "15 passed in 2.34s"

# 6. Run integration tests
print("🔗 Running integration tests...")
integration_result = docker_execute.invoke({
    "command": "cd /workspace/backend && pytest tests/integration/ -v",
    "target": "backend"
})
# → Returns: "8 passed in 1.56s"

# 7. Report results
print("✅ All tests passed!")
```

---

## 🛠️ Manual Testing Commands

### Check Container Status

```bash
# List all containers
docker ps -a

# Expected output:
# CONTAINER ID   IMAGE                  COMMAND                  STATUS
# abc123456789   sworg_backend_1        "uvicorn app.main:app"   Up 2 minutes
# def123456789   postgres:13            "docker-entrypoint.s…"   Up 2 minutes
# ghi123456789   redis:6-alpine         "docker-entrypoint.s…"   Up 2 minutes
```

### View Logs

```bash
# Backend logs
docker logs sworg_backend_1

# Database logs
docker logs sworg_db_1

# Redis logs
docker logs sworg_redis_1

# All logs (docker-compose)
cd workspace
docker-compose logs -f
```

### Execute Commands in Container

```bash
# Open shell in backend container
docker exec -it sworg_backend_1 sh

# Run pytest interactively
docker exec -it sworg_backend_1 sh -c "cd /workspace/backend && pytest tests/ -v"

# Check database connection
docker exec -it sworg_db_1 psql -U user -d appdb -c "SELECT * FROM users;"

# Check Redis
docker exec -it sworg_redis_1 redis-cli ping
```

### Run Specific Test Files

```bash
# All tests
docker exec sworg_backend_1 sh -c "cd /workspace/backend && pytest tests/ -v"

# Specific test file
docker exec sworg_backend_1 sh -c "cd /workspace/backend && pytest tests/test_auth.py -v"

# Specific test function
docker exec sworg_backend_1 sh -c "cd /workspace/backend && pytest tests/test_auth.py::test_login_success -v"

# With coverage
docker exec sworg_backend_1 sh -c "cd /workspace/backend && pytest --cov=app tests/"
```

---

## 📊 Test Output Interpretation

### Passing Tests

```bash
============================= test session starts ==============================
collected 15 items

tests/test_auth.py::test_register_user PASSED                            [  6%]
tests/test_auth.py::test_login_success PASSED                            [ 13%]
tests/test_tasks.py::test_create_task PASSED                             [ 20%]

============================== 15 passed in 2.34s ==============================
```

**Interpretation**: ✅ All tests passed!

### Failing Tests

```bash
============================= test session starts ==============================
collected 15 items

tests/test_auth.py::test_register_user PASSED                            [  6%]
tests/test_auth.py::test_login_success FAILED                            [ 13%]
tests/test_tasks.py::test_create_task PASSED                             [ 20%]

=================================== FAILURES ===================================
_____________________________ test_login_success ______________________________

    def test_login_success():
        response = client.post("/api/v1/auth/login", 
                               json={"username": "test", "password": "test123"})
>       assert response.status_code == 200
E       assert 401 == 200

tests/test_auth.py:25: AssertionError
=========================== short test summary info ============================
FAILED tests/test_auth.py::test_login_success - assert 401 == 200
========================= 1 failed, 14 passed in 2.56s =========================
```

**Interpretation**: ❌ One test failed - login endpoint returning 401 instead of 200

**Action**: Check authentication logic, verify user exists in database

---

## 🐛 Common Issues

### Issue 1: Database Connection Error

**Error**: `psycopg2.OperationalError: could not connect to server`

**Solution**:
```bash
# 1. Check if DB container is running
docker ps | grep sworg_db_1

# 2. Check DB logs
docker logs sworg_db_1

# 3. Verify connection string in .env
# Should be: DATABASE_URL=postgresql://user:pass@db:5432/appdb
# NOT: DATABASE_URL=postgresql://user:pass@localhost:5432/appdb

# 4. Wait for DB to be ready
docker exec sworg_db_1 pg_isready
```

### Issue 2: Tests Hang Forever

**Solution**:
```bash
# Add timeout to pytest
docker exec sworg_backend_1 sh -c "cd /workspace/backend && pytest tests/ -v --timeout=60"

# Or kill stuck container
docker kill sworg_backend_1
docker-compose up -d backend
```

### Issue 3: Module Not Found

**Error**: `ModuleNotFoundError: No module named 'app'`

**Solution**:
```bash
# Install dependencies in container
docker exec sworg_backend_1 sh -c "cd /workspace/backend && pip install -r requirements.txt"

# Or rebuild container
docker-compose build backend
docker-compose up -d backend
```

---

## 📚 Additional Resources

- [Pytest Documentation](https://docs.pytest.org/)
- [FastAPI Testing](https://fastapi.tiangolo.com/tutorial/testing/)
- [Docker Networking](https://docs.docker.com/network/)
- [TestContainers](https://www.testcontainers.org/)
