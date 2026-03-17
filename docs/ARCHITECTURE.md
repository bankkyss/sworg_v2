# Architecture Guide

## Overview

SWORG-v2 uses a multi-agent architecture built on DeepAgents framework to generate full-stack applications from Terms of Reference (TOR).

---

## System Architecture

### High-Level Flow

```
┌─────────────────────────────────────────────────────────────┐
│                    User Input (TOR)                         │
│              (Terms of Reference - tor.txt)                 │
└─────────────────────┬───────────────────────────────────────┘
                      │
                      ▼
┌─────────────────────────────────────────────────────────────┐
│  PHASE 1: Requirement & Design                              │
│  ┌───────────────────────────────────────────────────────┐ │
│  │  SA Agent (Systems Analyst)                           │ │
│  │  - Extract functional requirements                    │ │
│  │  - Extract non-functional requirements                │ │
│  │  - Define system boundaries                           │ │
│  └───────────────────┬───────────────────────────────────┘ │
│                      │                                      │
│                      ▼                                      │
│  ┌───────────────────────────────────────────────────────┐ │
│  │  Architect Agent                                      │ │
│  │  - Design system architecture                         │ │
│  │  - Create database schema                             │ │
│  │  - Define API specification                           │ │
│  │  - Choose technology stack                            │ │
│  └───────────────────┬───────────────────────────────────┘ │
└─────────────────────┼───────────────────────────────────────┘
                      │
                      ▼
          workspace/architecture.md
                      │
                      ▼
┌─────────────────────────────────────────────────────────────┐
│  PHASE 1.5: Infrastructure Provisioning                     │
│  ┌───────────────────────────────────────────────────────┐ │
│  │  Lead Coder analyzes infrastructure needs             │ │
│  │  - Database: PostgreSQL/MySQL                         │ │
│  │  - Cache: Redis                                       │ │
│  │  - Message Queue: RabbitMQ/Kafka (optional)           │ │
│  └───────────────────┬───────────────────────────────────┘ │
│                      │                                      │
│                      ▼                                      │
│  ┌───────────────────────────────────────────────────────┐ │
│  │  Create docker-compose.yml                            │ │
│  │  docker_compose_up() → Start containers               │ │
│  │  docker_check_service_health() → Verify ready         │ │
│  └───────────────────┬───────────────────────────────────┘ │
└─────────────────────┼───────────────────────────────────────┘
                      │
                      ▼
┌─────────────────────────────────────────────────────────────┐
│  PHASE 2: Implementation (DeepAgents Loop)                  │
│  ┌───────────────────────────────────────────────────────┐ │
│  │  Lead Coder (Main DeepAgent)                          │ │
│  │  - Create todo list (write_todos)                     │ │
│  │  - Coordinate sub-agents (task tool)                  │ │
│  │  - Review and verify work                             │ │
│  └─────────┬─────────────────────────────────────────────┘ │
│            │                                                │
│            ▼                                                │
│  ┌───────────────────────────────────────────────────────┐ │
│  │  Sub-Agent #1: Backend Setup                          │ │
│  │  - Create requirements.txt                            │ │
│  │  - Create project structure                           │ │
│  │  - Setup Dockerfile                                   │ │
│  └───────────────────────────────────────────────────────┘ │
│            │                                                │
│            ▼                                                │
│  ┌───────────────────────────────────────────────────────┐ │
│  │  Sub-Agent #2: Database Models                        │ │
│  │  - Create models/user.py                              │ │
│  │  - Create models/task.py                              │ │
│  │  - Create models/project.py                           │ │
│  │  - Run pytest to verify                               │ │
│  └───────────────────────────────────────────────────────┘ │
│            │                                                │
│            ▼                                                │
│  ┌───────────────────────────────────────────────────────┐ │
│  │  Sub-Agent #3: API Endpoints                          │ │
│  │  - Create api/v1/auth.py                              │ │
│  │  - Create api/v1/users.py                             │ │
│  │  - Create api/v1/tasks.py                             │ │
│  │  - Run pytest to verify                               │ │
│  └───────────────────────────────────────────────────────┘ │
│            │                                                │
│            ▼                                                │
│  ┌───────────────────────────────────────────────────────┐ │
│  │  Sub-Agent #4: Tests                                  │ │
│  │  - Create tests/test_auth.py                          │ │
│  │  - Create tests/test_users.py                         │ │
│  │  - Create smoke_test.py                               │ │
│  └───────────────────────────────────────────────────────┘ │
└─────────────────────┬───────────────────────────────────────┘
                      │
                      ▼
┌─────────────────────────────────────────────────────────────┐
│  PHASE 3: Testing & QA                                      │
│  ┌───────────────────────────────────────────────────────┐ │
│  │  Automated Test Suite                                 │ │
│  │  - docker-compose up (start infra)                    │ │
│  │  - Run smoke tests                                    │ │
│  │  - Run unit tests (pytest)                            │ │
│  │  - Run integration tests                              │ │
│  └───────────────────────────────────────────────────────┘ │
└─────────────────────┬───────────────────────────────────────┘
                      │
                      ▼
          🎉 HANDOVER COMPLETE
          workspace/ contains production-ready code
```

---

## Component Details

### 1. Core Module (`core/`)

#### `config.py`
```python
# Configuration settings
LLM_MODEL = os.getenv("VLLM_MODEL", "qwen3-coder-30b-a3b-fp8")
LLM_BASE_URL = os.getenv("VLLM_BASE_URL", "http://localhost:8000/v1")
LLM_API_KEY = os.getenv("VLLM_API_KEY", "local-key")
LLM_TEMPERATURE = 0.0  # Deterministic for tool calling
LLM_MAX_TOKENS = 4096
LLM_TIMEOUT = 300  # 5 minutes
```

#### `llm.py`
```python
# LLM setup
from langchain_openai import ChatOpenAI

def get_llm():
    return ChatOpenAI(
        model=LLM_MODEL,
        base_url=LLM_BASE_URL,
        api_key=LLM_API_KEY,
        temperature=LLM_TEMPERATURE,
        max_tokens=LLM_MAX_TOKENS,
        request_timeout=LLM_TIMEOUT,
        max_retries=LLM_MAX_RETRIES,
    )
```

---

### 2. Tools Module (`tools/`)

#### `docker_tools.py`
Provides Docker sandbox execution:

| Tool | Description |
|------|-------------|
| `docker_execute(command, target)` | Run command in specific container |
| `docker_compose_up(services)` | Start infrastructure |
| `docker_compose_down()` | Stop infrastructure |
| `docker_check_service_health(service)` | Verify service ready |
| `docker_logs(service)` | Get container logs |

**Targets:**
- `host` - Run on host machine
- `backend` - Run in backend container
- `db` - Run in database container
- `redis` - Run in Redis container
- `frontend` - Run in frontend container

#### `filesystem_tools.py`
Provides file operations:

| Tool | Description |
|------|-------------|
| `write_file(path, content)` | Write file |
| `read_file(path)` | Read file |
| `edit_file(path, old, new)` | Edit file |
| `list_directory(path)` | List directory |
| `delete_file(path)` | Delete file |

---

### 3. Agents Module (`agents/`)

#### `sa_architect.py`
**Purpose**: Convert TOR to Technical Specification

**Process:**
1. Read `tor.txt`
2. Extract requirements (Functional, Non-Functional)
3. Design architecture
4. Create database schema
5. Define API specification
6. Output: `workspace/architecture.md`

**LLM Chain:**
```python
design_prompt = ChatPromptTemplate.from_template("""
You are an expert Software Architect and Systems Analyst.

## TASK
Analyze the Terms of Reference (TOR) and produce a comprehensive 
Technical Specification and Architecture Document.

## INPUT
{tor_text}

## OUTPUT FORMAT
1. Executive Summary
2. Functional Requirements
3. Non-Functional Requirements
4. System Architecture
5. Database Schema
6. API Specification
7. Security Considerations
8. Testing Strategy
9. Deployment Plan
""")

chain = design_prompt | llm | StrOutputParser()
```

#### `lead_coder.py`
**Purpose**: Implement the application using DeepAgents

**Process:**
1. Read `architecture.md`
2. Create todo list with `write_todos`
3. Spawn sub-agents with `task` tool
4. Each sub-agent:
   - Uses `write_file` to create code
   - Uses `docker_execute` to run tests
   - Reports back when done
5. Mark todos complete
6. Run final QA tests
7. Output: Complete application in `workspace/`

**System Prompt Structure:**
```python
system_prompt = f"""
You are the Lead Software Engineer.

## Project Specification
{architecture_spec}

## CRITICAL WORKFLOW

### PHASE 1: INFRASTRUCTURE PROVISIONING
1. Create docker-compose.yml
2. docker_compose_up()
3. docker_check_service_health("db")

### PHASE 2: DOCKER-BASED DEVELOPMENT
1. write_todos([...])
2. task(sub-agent) for each todo
3. Verify with docker_execute(target="backend")

### PHASE 3: QA & HANDOVER
1. Run smoke tests
2. Run integration tests
3. Report "🎉 HANDOVER COMPLETE"

## AVAILABLE TOOLS
- write_file, read_file, edit_file, list_directory, delete_file
- docker_execute, docker_compose_up, docker_check_service_health
- write_todos, task
"""
```

---

## Data Flow

### Input → Output

```
tor.txt (Input)
    │
    ▼
[SA Agent]
    │
    ▼
Extract Requirements
    │
    ├──→ Functional Requirements (FR-001, FR-002, ...)
    ├──→ Non-Functional Requirements (NFR-001, NFR-002, ...)
    └──→ Technology Stack
            │
            ▼
        [Architect Agent]
            │
            ▼
        Design System
            │
            ├──→ System Architecture Diagram
            ├──→ Database Schema (SQL)
            ├──→ API Specification (REST)
            └──→ Security Model
                    │
                    ▼
                architecture.md (Output 1)
                    │
                    ▼
                [Lead Coder]
                    │
                    ▼
                Create Infrastructure
                    │
                    ├──→ docker-compose.yml
                    ├──→ Dockerfile
                    └──→ .env
                            │
                            ▼
                        Start Containers
                            │
                            ▼
                        Implement Code
                            │
                            ├──→ backend/app/main.py
                            ├──→ backend/app/models/*.py
                            ├──→ backend/app/api/*.py
                            ├──→ backend/tests/*.py
                            └──── smoke_test.py
                                    │
                                    ▼
                                workspace/ (Output 2)
```

---

## Agent Communication

### Lead Coder ↔ Sub-Agents

```
Lead Coder                          Sub-Agent
    │                                   │
    │── task("Create models/user.py")──▶│
    │                                   │
    │                           [Reads instruction]
    │                                   │
    │                           write_file("models/user.py", ...)
    │                                   │
    │                           docker_execute("pytest tests/test_user.py")
    │                                   │
    │◀────── "✅ Created user model, tests passed"────│
    │                                   │
    │
    │── task("Create api/v1/users.py")─▶│
    │                                   │
    │                           [Creates API endpoints]
    │                                   │
    │                           docker_execute("pytest tests/test_users_api.py")
    │                                   │
    │◀────── "✅ Created users API, 5 endpoints"──────│
    │
    ▼
[Continue until all todos complete]
```

---

## Testing Architecture

### Test Layers

```
┌─────────────────────────────────────────┐
│  Layer 3: End-to-End (Smoke Tests)      │
│  - Full workflow testing                │
│  - Real HTTP requests                   │
│  - Requires: Full stack running         │
│  - File: smoke_test.py                  │
└─────────────────┬───────────────────────┘
                  │
                  ▼
┌─────────────────────────────────────────┐
│  Layer 2: Integration Tests             │
│  - API + Database                       │
│  - Requires: DB container               │
│  - Directory: tests/integration/        │
└─────────────────┬───────────────────────┘
                  │
                  ▼
┌─────────────────────────────────────────┐
│  Layer 1: Unit Tests                    │
│  - Individual functions                 │
│  - No external dependencies             │
│  - Directory: tests/test_*.py           │
└─────────────────────────────────────────┘
```

### Test Execution Flow

```
main.py (Phase 3)
    │
    ▼
docker_compose_up()
    │
    ├──→ db container (PostgreSQL)
    ├──→ redis container
    └──→ backend container
            │
            ▼
    Wait 10 seconds
            │
            ▼
    docker_check_service_health("db")
            │
            ▼
    docker_check_service_health("redis")
            │
            ▼
    Run Smoke Tests
            │
            ├──→ docker_execute("python smoke_test.py", target="host")
            │       │
            │       ├──→ Test imports
            │       ├──→ Test API structure
            │       └──→ Output: PASSED/FAILED
            │
            ▼
    Run Unit Tests
            │
            ├──→ docker_execute("pytest tests/ -v", target="host")
            │       │
            │       ├──→ test_auth.py
            │       ├──→ test_users.py
            │       ├──→ test_tasks.py
            │       └──→ Output: 15 passed in 2.34s
            │
            ▼
    Run Integration Tests
            │
            ├──→ docker_execute("pytest tests/integration/ -v", target="backend")
            │       │
            │       ├──→ test_db.py
            │       └──→ test_api.py
            │
            ▼
    Report Results
```

---

## Infrastructure

### Docker Compose Structure

```yaml
version: '3.8'

services:
  db:
    image: postgres:13
    environment:
      POSTGRES_DB: appdb
      POSTGRES_USER: user
      POSTGRES_PASSWORD: password
    ports:
      - "5432:5432"
    volumes:
      - postgres_data:/var/lib/postgresql/data
    healthcheck:
      test: ["CMD", "pg_isready", "-U", "user", "-d", "appdb"]
      interval: 10s
      timeout: 5s
      retries: 5

  redis:
    image: redis:6-alpine
    ports:
      - "6379:6379"
    healthcheck:
      test: ["CMD", "redis-cli", "ping"]
      interval: 10s
      timeout: 5s
      retries: 5

  backend:
    build: ./backend
    ports:
      - "8000:8000"
    depends_on:
      - db
      - redis
    environment:
      DATABASE_URL: postgresql://user:password@db:5432/appdb
      REDIS_URL: redis://redis:6379/0

volumes:
  postgres_data:
```

### Network Topology

```
┌────────────────────────────────────────────────────┐
│              Docker Network (bridge)               │
│                                                    │
│  ┌──────────────┐     ┌──────────────┐            │
│  │   backend    │────▶│      db      │            │
│  │  :8000       │     │   :5432      │            │
│  └──────┬───────┘     └──────────────┘            │
│         │                                         │
│         │────▶┌──────────────┐                    │
│         │     │    redis     │                    │
│         │     │   :6379      │                    │
│         │     └──────────────┘                    │
│         │                                         │
│         ▼                                         │
│  ┌──────────────┐                                 │
│  │  Host Access │                                 │
│  │  :8000       │                                 │
│  └──────────────┘                                 │
└────────────────────────────────────────────────────┘
```

---

## Security Considerations

### Authentication Flow

```
User Registration
    │
    ▼
POST /api/v1/auth/register
    │
    ├──→ Validate input
    ├──→ Hash password (bcrypt)
    ├──→ Create user in DB
    └──→ Return JWT token
            │
            ▼
User Login
    │
    ▼
POST /api/v1/auth/login
    │
    ├──→ Verify credentials
    ├──→ Generate JWT token
    └──→ Return token
            │
            ▼
Authenticated Request
    │
    ▼
GET /api/v1/users/profile
    │
    ├──→ Extract JWT from Authorization header
    ├──→ Verify token signature
    ├──→ Decode user ID
    └──→ Return user data
```

### Security Layers

1. **Password Hashing**: bcrypt with salt rounds
2. **JWT Authentication**: RS256/HS256 signed tokens
3. **Input Validation**: Pydantic schemas
4. **Rate Limiting**: Per-endpoint limits
5. **CORS**: Configured origins
6. **SQL Injection Prevention**: SQLAlchemy ORM
7. **XSS Prevention**: FastAPI auto-escaping

---

## Performance Optimization

### Caching Strategy

```
Request
    │
    ▼
Check Redis Cache
    │
    ├──→ Hit: Return cached data (5ms)
    │
    └──→ Miss: Query Database (50ms)
            │
            ▼
        Store in Redis
            │
            ▼
        Return data
```

### Database Connection Pooling

```python
# backend/app/database/session.py
from sqlalchemy import create_engine
from sqlalchemy.pool import QueuePool

engine = create_engine(
    DATABASE_URL,
    poolclass=QueuePool,
    pool_size=20,          # Max connections
    max_overflow=40,       # Extra connections
    pool_pre_ping=True,    # Health check
    pool_recycle=3600,     # Recycle after 1 hour
)
```

---

## Monitoring & Logging

### Application Logs

```python
# backend/app/main.py
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)

@app.get("/health")
def health_check():
    logger.info("Health check requested")
    return {"status": "healthy"}
```

### Docker Logs

```bash
# View all logs
docker-compose logs -f

# View specific service
docker-compose logs -f backend
docker-compose logs -f db

# Filter logs
docker-compose logs --tail=100 backend
```

---

## Scalability

### Horizontal Scaling

```yaml
# docker-compose.prod.yml
services:
  backend:
    deploy:
      replicas: 3
      resources:
        limits:
          cpus: '1'
          memory: 1G
```

### Load Balancing

```
                    ┌──────────────┐
         ┌─────────▶│  Backend #1  │
         │          └──────────────┘
Request ─┼─────────▶┌──────────────┐
         │          │  Backend #2  │
         │          └──────────────┘
         │          ┌──────────────┐
         └─────────▶│  Backend #3  │
                    └──────────────┘
```

---

## File Structure Reference

```
sworg-v2/
├── main.py                  # Entry point
├── requirements.txt         # Dependencies
├── tor.txt                  # Input requirements
├── .env                     # Configuration
├── .gitignore
│
├── core/
│   ├── __init__.py
│   ├── config.py            # Settings
│   └── llm.py               # LLM setup
│
├── tools/
│   ├── __init__.py
│   ├── docker_tools.py      # Docker tools
│   └── filesystem_tools.py  # File tools
│
├── agents/
│   ├── __init__.py
│   ├── sa_architect.py      # Phase 1
│   └── lead_coder.py        # Phase 2
│
├── docs/
│   ├── README.md            # Main docs
│   ├── ARCHITECTURE.md      # This file
│   ├── TESTING.md           # Testing guide
│   ├── QUICKSTART.md        # Quick start
│   └── API.md               # API reference
│
└── workspace/
    ├── architecture.md      # Generated spec
    ├── docker-compose.yml   # Infrastructure
    ├── smoke_test.py        # Smoke tests
    ├── README.md            # Project README
    ├── requirements.txt     # Dependencies
    ├── Dockerfile           # Backend container
    └── backend/
        ├── app/
        │   ├── __init__.py
        │   ├── main.py
        │   ├── models/
        │   ├── api/
        │   ├── schemas/
        │   └── database/
        ├── tests/
        │   ├── conftest.py
        │   ├── test_*.py
        │   └── integration/
        └── requirements.txt
```

---

## Version History

| Version | Date | Changes |
|---------|------|---------|
| 2.0 | Mar 2026 | DeepAgents integration, Docker testing |
| 1.5 | Feb 2026 | Infrastructure provisioning |
| 1.0 | Jan 2026 | Initial release |

---

## Contributing

1. Fork the repository
2. Create feature branch
3. Make changes
4. Run tests
5. Submit pull request

---

## License

MIT License
