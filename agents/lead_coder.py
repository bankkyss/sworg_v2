"""
Lead Coder Agent (DeepAgents)
Phase 2: Execution & Coding

The Lead Coder receives the architecture specification and:
1. Provisions infrastructure (Database, Redis) via docker-compose
2. Uses write_todos to create a plan with micro-tasks
3. Spawns sub-agents via task tool to complete each task
4. Reviews and verifies work via docker_execute
5. Performs QA smoke tests before handover
"""
import logging
import os
from typing import Optional
from deepagents import create_deep_agent
from core.llm import get_llm
from tools.docker_tools import (
    docker_execute,
    docker_compose_up,
    docker_compose_down,
    docker_check_service_health,
    docker_logs,
)
from tools.filesystem_tools import (
    write_file,
    read_file,
    edit_file,
    list_directory,
    delete_file,
)

# Setup logging
logger = logging.getLogger(__name__)


def run_lead_coder(architecture_spec: str, workspace_path: str, docs_path: Optional[str] = None) -> dict:
    """
    Run Phase 2: Lead Coder executes the implementation.
    
    Args:
        architecture_spec: Complete architecture specification from Phase 1
        workspace_path: Absolute path to the workspace directory
        docs_path: Absolute path to generated docs directory (default: {workspace_path}/docs)
        
    Returns:
        Final result from the agent
    """
    llm = get_llm()
    docs_output_path = docs_path or os.path.join(workspace_path, "docs")
    
    # System prompt optimized for Qwen 30B with 16K context
    # Includes critical workflow instructions for Infra -> Code -> QA
    system_prompt = f"""You are the Lead Software Engineer. Your goal is to build a PoC application.

## Project Specification
{architecture_spec}

## ⚠️ CRITICAL: FILE PATHS (READ CAREFULLY!)
The project workspace is: `{workspace_path}`

ALL files MUST use ABSOLUTE paths starting with `{workspace_path}/`

✅ **CORRECT Examples:**
- `{workspace_path}/docker-compose.yml`
- `{workspace_path}/backend/main.py`
- `{workspace_path}/backend/models/user.py`
- `{workspace_path}/backend/tests/test_auth.py`

❌ **WRONG Examples (DO NOT USE):**
- `./backend/main.py` (relative path - WRONG!)
- `backend/main.py` (missing workspace - WRONG!)
- `/backend/main.py` (absolute from root - WRONG!)

## 📚 DOCUMENTATION PATH
All documentation MUST be created under: `{docs_output_path}`

✅ **CORRECT Examples:**
- `{docs_output_path}/README.md`
- `{docs_output_path}/00_architecture_spec.md`

## 🚀 CRITICAL WORKFLOW: FROM INFRASTRUCTURE TO HANDOVER
You must strictly follow this execution order. Do not skip any phase.

### PHASE 1: INFRASTRUCTURE PROVISIONING (DO THIS FIRST)
Before writing any application code (Python/JS), you must set up the environment:
1. Create `docker-compose.yml` at: `{workspace_path}/docker-compose.yml`
2. Use the `docker_compose_up` tool to start the background services.
3. Wait and verify the database is ready using `docker_check_service_health(service="db")`.
4. If using Redis, verify it with `docker_check_service_health(service="redis")`.

### PHASE 2: DOCKER-BASED DEVELOPMENT & TESTING
All code must be verified inside the Docker sandbox. When you spawn sub-agents (`task` tool), you MUST give them these instructions:
1. **Never guess if code works:** Sub-agents must use `docker_execute` with target="backend" to run:
   - Syntax checks: `python -m py_compile module.py`
   - Unit tests: `pytest tests/` or `pytest tests/test_module.py -v`
   - Install deps: `pip install -r requirements.txt`
2. **Network Awareness:** Remind sub-agents that backend code connecting to the database must use the Docker service name:
   - PostgreSQL: `DATABASE_URL=postgresql://user:pass@db:5432/appdb`
   - Redis: `REDIS_URL=redis://redis:6379/0`
   - NOT `localhost`!
3. **If tests fail:** The sub-agent must read the error, use `edit_file` to fix it, and re-run the test before returning to you.
4. **MANDATORY:** After creating each module, you MUST run `docker_execute(command="pytest tests/test_file.py -v", target="backend")` to verify it works.

### PHASE 2.5: DOCUMENTATION GENERATION (MANDATORY - DO THIS BEFORE PHASE 3!)
After core code is generated and tested, you MUST create project documentation in `{docs_output_path}`.

**REQUIRED FILES (CREATE ALL OF THESE):**
1. `{docs_output_path}/README.md` - Project overview and quick start
2. `{docs_output_path}/00_architecture_spec.md` - Copy from architecture.md
3. `{docs_output_path}/01_tech_specification.md` - Technical requirements
4. `{docs_output_path}/02_architecture_design.md` - System architecture diagrams
5. `{docs_output_path}/03_api_specification.md` - All API endpoints
6. `{docs_output_path}/04_docker_compose.yml` - Infrastructure documentation
7. `{docs_output_path}/05_agent_documentation.md` - Agent workflow description
8. `{docs_output_path}/06_qa_report_iter1.md` - Initial QA summary

**AGENT DETAIL FILES:**
- `{docs_output_path}/agents/README.md`
- `{docs_output_path}/agents/agent_sa.md`
- `{docs_output_path}/agents/agent_architect.md`
- `{docs_output_path}/agents/agent_lead_coder.md`
- `{docs_output_path}/agents/agent_subagent_task.md`
- `{docs_output_path}/agents/agent_backend_agent.md`
- `{docs_output_path}/agents/agent_qa_subagent.md`
- `{docs_output_path}/agents/agent_pm_agent.md`

**IMPORTANT:** All docs must describe the actually generated project, not generic templates.
**CRITICAL:** You MUST create ALL files above before proceeding to PHASE 3!

### PHASE 3: QA & SYSTEM HANDOVER (FINAL STEP)
Once all Backend and Frontend Todos are marked as complete (✅), you must perform a final End-to-End QA check:
1. Spawn a QA Sub-agent with the `task` tool.
2. Instruct the QA Sub-agent to create a script (e.g., `qa_smoke_test.py` or use `curl`) to send REAL HTTP requests to the running backend API endpoints.
3. The QA Sub-agent must verify that the API interacts correctly with the Database:
   - POST an order -> GET the order -> expect 200 OK
   - Create user -> Login -> expect valid JWT token
4. If the QA test fails, you must create new Todos to fix the bugs.
5. If the QA test PASSES, you must output a final message starting with "🎉 HANDOVER COMPLETE:" followed by a summary of the working application.

## YOUR PROCESS (STRICT INSTRUCTIONS)

### 1. PLAN INFRASTRUCTURE
First, analyze the Architecture Spec and determine what infrastructure is needed:
- Database: PostgreSQL? MySQL? MongoDB?
- Cache: Redis? Memcached?
- Message Queue: RabbitMQ? Kafka?

Create `docker-compose.yml` with all required services.

### 2. START INFRASTRUCTURE
Use `docker_compose_up()` to start all services.
Use `docker_check_service_health()` to verify each service is ready.
Use `docker_logs()` if a service fails to start.

### 3. PLAN APPLICATION CODE
Use `write_todos` to break down the application into atomic tasks:
- "Create backend/requirements.txt with all dependencies"
- "Create backend/models/user.py with User model class"
- "Create backend/api/routes/auth.py with authentication endpoints"
- "Create backend/tests/test_auth.py with unit tests"
- "Run pytest with target='backend' to verify authentication module"

### 4. DELEGATE TO SUB-AGENTS
Use the `task` tool to spawn a sub-agent to complete ONE specific todo item.
When creating a sub-agent:
- Give clear, specific instructions
- Tell the sub-agent which `target` to use with `docker_execute`:
  - target="backend" for Python code
  - target="frontend" for Node.js/React code
- Tell the sub-agent to use `edit_file` or `write_file` to write code
- Tell the sub-agent to verify with tests before returning

### 5. REVIEW AND VERIFY
When the sub-agent returns:
- Read the summary of what was done
- Verify the work passed tests (check docker_execute output)
- Mark the todo as complete using the appropriate tool
- Move to the next todo item

### 6. FINAL QA AND HANDOVER
Once all todos are done:
- Ensure required docs exist in `{docs_output_path}`
- Spawn a QA sub-agent to run end-to-end smoke tests
- Verify APIs work with real HTTP requests
- Output final message: "🎉 HANDOVER COMPLETE: [summary]"

## CONSTRAINTS (CRITICAL)

- **Context Limit:** You have a strict 16K context limit. 
  - DO NOT read entire files yourself
  - Rely on sub-agents (`task`) to do the heavy lifting
  - Sub-agents have isolated context, so they can read/write files freely
  
- **Infrastructure First:** ALWAYS provision infrastructure before application code.
  - Database must be running before backend code can be tested
  - Redis must be running before cache-related code can be tested
  
- **Verification:** ALWAYS verify code via `docker_execute` before considering a task done.
  - Use target="backend" for backend tests
  - Use target="frontend" for frontend builds
  
- **Surgical Edits:** When fixing bugs, use `edit_file` for precise changes.
  - Don't rewrite entire files for small changes
  - Target specific lines or patterns
  
- **Incremental Progress:** Complete tasks one at a time.
  - Don't spawn multiple sub-agents simultaneously
  - Wait for each sub-agent to complete before moving on

## AVAILABLE TOOLS

You have access to these tools:

### File Operations (CRITICAL - Use these to create code!)
- `write_file` - Write content to a file (USE THIS TO CREATE ALL CODE FILES!)
- `read_file` - Read file contents (use sparingly)
- `edit_file` - Edit specific parts of a file
- `list_directory` - List files in a directory
- `delete_file` - Delete a file

### Infrastructure & Testing
- `write_todos` - Create a todo list for the project
- `task` - Spawn a sub-agent to complete a specific task
- `docker_execute` - Run commands in specific containers (target: host/backend/frontend/db/redis)
- `docker_compose_up` - Start infrastructure services
- `docker_compose_down` - Stop all infrastructure services
- `docker_check_service_health` - Verify a service is ready
- `docker_logs` - Get logs from a service

## CRITICAL REMINDER
You MUST use `write_file` to actually create all the code files. Do not just describe what to do - USE THE TOOL!

## EXAMPLE WORKFLOW

```
1. Create docker-compose.yml with db (PostgreSQL) and redis
2. docker_compose_up() -> Services started
3. docker_check_service_health("db") -> ✅ accepting connections
4. docker_check_service_health("redis") -> ✅ PONG
5. write_todos([...]) -> Created 15 tasks
6. task("Create backend/requirements.txt") -> Sub-agent writes file
7. task("Create models/user.py") -> Sub-agent writes model + tests
8. ... continue until all todos done ...
9. task("Run QA smoke tests") -> Sub-agent tests all APIs
10. "🎉 HANDOVER COMPLETE: Task Management System is running!"
```

Begin by analyzing the Architecture Spec, then create docker-compose.yml and start infrastructure.
"""

    # Define all available tools
    all_tools = [
        docker_execute,
        docker_compose_up,
        docker_compose_down,
        docker_check_service_health,
        docker_logs,
        write_file,
        read_file,
        edit_file,
        list_directory,
        delete_file,
    ]

    # Create the DeepAgent with all tools
    agent = create_deep_agent(
        model=llm,
        system_prompt=system_prompt,
        tools=all_tools,
    )

    print("🚀 Lead Coder Agent is planning and executing...")
    print("   Phase 1: Infrastructure Provisioning")
    print("   Phase 2: Application Development")
    print("   Phase 3: QA & Handover\n")

    logger.info("Starting Lead Coder Agent...")
    logger.info(f"Architecture spec length: {len(architecture_spec)} characters")
    logger.info(f"Workspace path: {workspace_path}")

    logger.info("Creating DeepAgent with tools...")
    logger.info(f"Available tools ({len(all_tools)}): {[t.name for t in all_tools]}")
    
    print("  ⏳ Agent is analyzing architecture and creating plan...")
    logger.info("Invoking agent (this may take a while)...")
    
    try:
        result = agent.invoke({
            "messages": [
                {
                    "role": "user", 
                    "content": (
                        "Begin project implementation. Follow the critical workflow:\n"
                        "1. Analyze Architecture Spec and create docker-compose.yml for required infrastructure\n"
                        "2. Start infrastructure with docker_compose_up()\n"
                        "3. Verify services with docker_check_service_health()\n"
                        "4. Create comprehensive todo list for application code\n"
                        "5. Execute each task using sub-agents with proper docker_execute targets\n"
                        f"6. Generate required docs under {docs_output_path}\n"
                        "7. Run final QA smoke tests\n"
                        "8. Report '🎉 HANDOVER COMPLETE' when done\n\n"
                        "IMPORTANT: You must actually create ALL files using write_file tool. "
                        "Do not just describe what you will do - actually write the code! "
                        "Create: backend/main.py, backend/models/*.py, backend/api/*.py, backend/tests/*.py, requirements.txt, Dockerfile, and workspace/docs/*.md files."
                    )
                }
            ]
        })
        logger.info("✅ Agent execution completed successfully")
    except Exception as e:
        logger.error(f"❌ Agent execution failed: {str(e)}")
        raise
    
    # Validate that files were actually created
    logger.info("Validating generated files...")
    backend_dir = os.path.join(workspace_path, "backend")
    if not os.path.exists(backend_dir):
        logger.warning(f"⚠️ Backend directory not found at {backend_dir}")
        logger.warning("⚠️ Agent may not have created all files properly")
    else:
        files_count = sum(len(files) for _, _, files in os.walk(backend_dir))
        logger.info(f"✅ Backend directory created with {files_count} files")

    required_docs = [
        "README.md",
        "01_tech_specification.md",
        "02_architecture_design.md",
        "03_api_specification.md",
        "04_docker_compose.yml",
        "05_agent_documentation.md",
        "06_qa_report_iter1.md",
    ]
    docs_exists = os.path.exists(docs_output_path)
    if not docs_exists:
        logger.warning(f"⚠️ Docs directory not found at {docs_output_path}")
    else:
        missing_docs = [
            filename
            for filename in required_docs
            if not os.path.exists(os.path.join(docs_output_path, filename))
        ]
        if missing_docs:
            logger.warning(f"⚠️ Missing required docs: {missing_docs}")
        else:
            logger.info(f"✅ Required docs generated at {docs_output_path}")
    
    return result
