# Quick Start Guide

## 🚀 Running SWORG-v2

### 1. Setup (One-time)

```bash
# Navigate to project
cd sworg-v2

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Configure vLLM

Edit `.env`:
```bash
VLLM_BASE_URL=http://localhost:8000/v1
VLLM_MODEL=qwen3-coder:30b
```

### 3. Start vLLM Server

```bash
vllm serve Qwen/Qwen3-Coder-30B --port 8000 --host 0.0.0.0
```

### 4. Run SWORG-v2

```bash
python main.py

# Optional: output to workspace/<name>/
python main.py --name test
```

---

## 📊 What Happens

```
Phase 1: Design (1-2 minutes)
├── SA Agent analyzes TOR
└── Architect creates specification
    └── workspace/architecture.md

Phase 1.5: Infrastructure (30 seconds)
├── Create docker-compose.yml
└── Start PostgreSQL + Redis

Phase 2: Implementation (5-10 minutes)
├── Lead Coder creates todo list
├── Sub-agents write code
├── Create models, APIs, tests
└── Generate 40+ files

Phase 3: Testing (2-3 minutes)
├── Start infrastructure
├── Run smoke tests
├── Run unit tests in Docker
└── Report results
```

---

## 🧪 Running Tests Manually

After generation completes:

```bash
# Navigate to workspace
cd workspace

# Start infrastructure
docker-compose up -d db redis

# Wait for services
sleep 10

# Run smoke tests
python smoke_test.py

# Run unit tests
cd backend
pytest tests/ -v

# Run integration tests
pytest tests/integration/ -v

# Stop infrastructure
cd ..
docker-compose down
```

---

## 📁 Generated Files

```
workspace/
├── architecture.md          # Design document
├── docker-compose.yml       # Infrastructure
├── smoke_test.py            # Smoke tests
├── README.md                # Project README
├── requirements.txt         # Dependencies
├── Dockerfile               # Backend container
└── backend/
    ├── app/
    │   ├── main.py          # FastAPI app
    │   ├── models/          # Database models
    │   ├── api/             # API endpoints
    │   ├── schemas/         # Pydantic schemas
    │   └── database/        # DB connection
    ├── tests/
    │   ├── test_auth.py     # Auth tests
    │   ├── test_users.py    # User tests
    │   ├── test_tasks.py    # Task tests
    │   └── integration/     # Integration tests
    └── requirements.txt
```

---

## 🎯 Next Steps

1. **Review generated code**: `cat workspace/architecture.md`
2. **Run tests**: `cd workspace && python smoke_test.py`
3. **Start backend**: `cd workspace && docker-compose up -d`
4. **Access API**: `http://localhost:8000/docs`
5. **Customize**: Edit generated code as needed

---

## 🆘 Troubleshooting

### vLLM Connection Error
```bash
# Check vLLM is running
curl http://localhost:8000/v1/models

# Update .env with correct URL
VLLM_BASE_URL=http://your-server:8000/v1
```

### Docker Error
```bash
# Start Docker Desktop
# Or on Linux: sudo systemctl start docker

# Test Docker
docker ps
```

### Test Failures
```bash
# Check infrastructure
docker-compose ps

# View logs
docker-compose logs db
docker-compose logs backend

# Re-run tests
cd workspace/backend && pytest tests/ -v
```

---

## 📚 Full Documentation

- [Main Documentation](docs/README.md)
- [Testing Guide](docs/TESTING.md)
