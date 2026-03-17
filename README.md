# SWORG-v2: AI-Powered Software Generation

Two-phase code generation system using DeepAgents and Qwen 30B with full infrastructure provisioning.

> **📚 Complete Documentation:** See [docs/](docs/) for detailed guides.

---

## 📖 Documentation

| Document | Description |
|----------|-------------|
| [**Quick Start**](docs/QUICKSTART.md) | Get started in 5 minutes |
| [**Architecture**](docs/ARCHITECTURE.md) | System design and components |
| [**Testing Guide**](docs/TESTING.md) | How to run tests in Docker |
| [**API Reference**](docs/API.md) | Generated API endpoints |
| [**Troubleshooting**](docs/TROUBLESHOOTING.md) | Common issues and solutions |

---

## Quick Overview

```
┌─────────────────────────────────────────────────────────────┐
│  PHASE 1: Requirement & Design (Linear Flow)                │
│  ┌──────────────┐     ┌──────────────┐                      │
│  │  TOR Input   │ ──> │  SA Agent    │                      │
│  │  (tor.txt)   │     │  (Tech Spec) │                      │
│  └──────────────┘     └──────┬───────┘                      │
│                              ▼                               │
│                       ┌──────────────┐                      │
│                       │  Architect   │                      │
│                       │  (Design)    │                      │
│                       └──────┬───────┘                      │
│                              │                               │
└──────────────────────────────┼───────────────────────────────┘
                               │
                               ▼
┌─────────────────────────────────────────────────────────────┐
│  PHASE 1.5: Infrastructure Provisioning                     │
│  ┌──────────────────────────────────────────────────────┐   │
│  │  Lead Coder creates docker-compose.yml               │   │
│  │  docker_compose_up() → DB, Redis, etc.               │   │
│  │  docker_check_service_health() → Verify ready        │   │
│  └──────────────────────────────────────────────────────┘   │
│                              │                               │
└──────────────────────────────┼───────────────────────────────┘
                               │
                               ▼
┌─────────────────────────────────────────────────────────────┐
│  PHASE 2: Execution & Coding (DeepAgents Loop)              │
│  ┌──────────────────────────────────────────────────────┐   │
│  │              Lead Coder (DeepAgent)                   │   │
│  │  ┌──────────────────────────────────────────────┐    │   │
│  │  │ 1. write_todos - Create micro-tasks          │    │   │
│  │  │ 2. task - Spawn sub-agents                   │    │   │
│  │  │ 3. docker_execute(target="backend") - Test   │    │   │
│  │  │ 4. Mark todos complete                       │    │   │
│  │  └──────────────────────────────────────────────┘    │   │
│  └──────────────────────────────────────────────────────┘   │
│                          │                                   │
│         ┌────────────────┼────────────────┐                 │
│         ▼                ▼                ▼                 │
│    ┌─────────┐     ┌─────────┐     ┌─────────┐             │
│    │Sub-Agent│     │Sub-Agent│     │Sub-Agent│             │
│    │   #1    │     │   #2    │     │   #3    │             │
│    └─────────┘     └─────────┘     └─────────┘             │
│         │                │                │                 │
│         ▼                ▼                ▼                 │
│    write_file       edit_file       docker_execute          │
│    read_file        task            (pytest, npm)           │
└─────────────────────────────────────────────────────────────┘
                               │
                               ▼
┌─────────────────────────────────────────────────────────────┐
│  PHASE 3: QA & Handover                                     │
│  ┌──────────────────────────────────────────────────────┐   │
│  │  QA Sub-agent runs smoke tests (real HTTP requests) │   │
│  │  Verify API ↔ Database integration                  │   │
│  │  🎉 HANDOVER COMPLETE                               │   │
│  └──────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
```

## Project Structure

```
sworg-v2/
├── main.py                  # Entry point
├── requirements.txt         # Python dependencies
├── tor.txt                  # Terms of Reference (input)
├── workspace/               # Generated code output
│   ├── docker-compose.yml   # Infrastructure (created by Agent)
│   ├── architecture.md      # Design document
│   ├── backend/             # Backend code
│   └── frontend/            # Frontend code
│
├── core/
│   ├── __init__.py
│   ├── config.py            # Configuration settings
│   └── llm.py               # Qwen 30B LLM setup
│
├── tools/
│   ├── __init__.py
│   └── docker_tools.py      # Docker sandbox tools (multi-target)
│
└── agents/
    ├── __init__.py
    ├── sa_architect.py      # Phase 1: SA + Architect
    └── lead_coder.py        # Phase 2: Lead Coder (DeepAgent)
```

## Quick Start

### 1. Install Dependencies

```bash
cd sworg-v2
pip install -r requirements.txt
```

### 2. Start vLLM Server

**Option A: Local Server**
```bash
vllm serve Qwen/Qwen3-Coder-30B-A3B-FP8 --port 8000 --host 0.0.0.0
```

**Option B: External/Remote Server**

If running vLLM on a different machine, set the environment variable:

```bash
# macOS/Linux
export VLLM_BASE_URL=http://192.168.1.100:8000/v1

# Windows (PowerShell)
$env:VLLM_BASE_URL="http://192.168.1.100:8000/v1"

# Or create a .env file from .env.example
cp .env.example .env
# Edit .env and set VLLM_BASE_URL
```

### 3. Configure vLLM Connection (Optional)

If using an external vLLM server, create a `.env` file:

```bash
cp .env.example .env
```

Edit `.env`:
```
VLLM_BASE_URL=http://your-server-ip:8000/v1
VLLM_API_KEY=your-api-key (if required)
```

### 4. Verify vLLM Connection

```bash
curl $VLLM_BASE_URL/models
# Or for default: curl http://localhost:8000/v1/models
```

Should return a list of models.

### 5. Run SWORG-v2

```bash
python main.py

# Optional: isolate this run in a subfolder
python main.py --name test
```

**Note:** Docker must be running. The Agent will automatically:
- Create `docker-compose.yml`
- Start infrastructure with `docker_compose_up()`
- Verify services are healthy
- Build and test application

## Configuration

Edit `core/config.py` to customize:

| Setting | Default | Description |
|---------|---------|-------------|
| `LLM_MODEL` | `qwen3-coder-30b-a3b-fp8` | Model name |
| `LLM_BASE_URL` | `http://localhost:8000/v1` | vLLM endpoint |
| `DOCKER_TIMEOUT` | `60` | Command timeout (seconds) |
| `MAX_OUTPUT_LENGTH` | `1500` | Output truncation limit |

## How It Works

### Phase 1: Design
1. **SA Agent** reads `tor.txt` and extracts requirements
2. **Architect Agent** designs:
   - System architecture
   - Database schema
   - API specification
   - Technology stack

### Phase 1.5: Infrastructure Provisioning ⭐ NEW
1. **Lead Coder** analyzes Architecture Spec
2. Creates `docker-compose.yml` with required services:
   ```yaml
   services:
     db:
       image: postgres:15
       environment:
         POSTGRES_PASSWORD: secret
     redis:
       image: redis:7-alpine
     backend:
       build: ./backend
       depends_on: [db, redis]
   ```
3. Runs `docker_compose_up()` to start services
4. Runs `docker_check_service_health("db")` to verify database
5. Runs `docker_check_service_health("redis")` to verify cache

### Phase 2: Execution
1. **Lead Coder** creates todo list with `write_todos`
2. Spawns **sub-agents** via `task` tool for each micro-task
3. Sub-agents write code and run tests:
   ```python
   docker_execute("pytest tests/", target="backend")
   ```
4. **Network-aware:** Sub-agents use Docker service names:
   - `DATABASE_URL=postgresql://user:pass@db:5432/appdb`
   - NOT `localhost`!
5. Lead Coder reviews and marks todos complete

### Phase 3: QA & Handover ⭐ NEW
1. **QA Sub-agent** creates `qa_smoke_test.py`
2. Runs real HTTP requests against running APIs
3. Verifies API ↔ Database integration:
   ```python
   # POST -> GET -> Verify
   response = requests.post("http://localhost:8000/api/users", json={...})
   assert response.status_code == 201
   ```
4. If tests pass → **"🎉 HANDOVER COMPLETE"**
5. If tests fail → Create bug-fix todos

## Key Features

| Feature | Benefit |
|---------|---------|
| `docker_compose_up` | Auto-provision DB, Redis, etc. |
| `docker_check_service_health` | Verify infrastructure ready |
| `docker_execute(target="...")` | Multi-container testing |
| `write_todos` | Lead Coder tracks progress |
| `task` (sub-agents) | Isolated context per task |
| `docker_logs` | Debug failing services |
| QA smoke tests | End-to-end verification |

## Available Tools

### Infrastructure Tools
| Tool | Description |
|------|-------------|
| `docker_compose_up(services)` | Start infrastructure services |
| `docker_compose_down()` | Stop all services |
| `docker_check_service_health(service)` | Verify service is ready |
| `docker_logs(service, lines)` | Get service logs |

### Development Tools
| Tool | Description |
|------|-------------|
| `docker_execute(command, target)` | Run command in specific container |
| `write_file(path, content)` | Write file |
| `edit_file(path, edits)` | Edit file surgically |
| `read_file(path)` | Read file |
| `write_todos(list)` | Create task checklist |
| `task(instruction)` | Spawn sub-agent |

### Target Options for `docker_execute`
| Target | Use Case |
|--------|----------|
| `host` | Docker compose commands, host operations |
| `backend` | Python code, pytest, pip install |
| `frontend` | Node.js, npm, React builds |
| `db` | PostgreSQL/MySQL commands |
| `redis` | Redis CLI commands |

## Example Input (tor.txt)

```
# Terms of Reference
Build a Task Management System with:
- User authentication (JWT)
- CRUD operations for tasks
- Project management
- PostgreSQL database
- Redis caching
```

## Output

Generated code in `workspace/`:
```
workspace/
├── docker-compose.yml     # Infrastructure
├── architecture.md        # Design document
├── backend/
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── main.py
│   ├── models/
│   ├── api/
│   └── tests/
├── frontend/
│   ├── Dockerfile
│   ├── package.json
│   └── src/
└── qa_smoke_test.py       # End-to-end tests
```

## Troubleshooting

### Docker daemon not running
```bash
# macOS: Start Docker Desktop
# Linux: sudo systemctl start docker
```

### Services fail to start
```bash
cd workspace
docker compose logs db    # Check database logs
docker compose logs redis # Check Redis logs
```

### LLM connection error
```bash
curl http://localhost:8000/v1/models
# Should return model list
```

### Backend can't connect to database
- Ensure `docker-compose.yml` uses service name `db` not `localhost`
- Check `DATABASE_URL=postgresql://user:pass@db:5432/appdb`

## License

MIT
