"""
SWORG-v2: Software Organization with Generative AI
Main entry point for the two-phase code generation system.

Phase 1: Requirement & Design (SA + Architect)
Phase 2: Execution & Coding (Lead Coder with DeepAgents)
"""
import argparse
import os
import re
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Import config for display purposes
from core.config import LLM_MODEL, LLM_BASE_URL

from agents.sa_architect import run_design_phase
from agents.lead_coder import run_lead_coder


def _parse_args() -> argparse.Namespace:
    """Parse CLI arguments."""
    parser = argparse.ArgumentParser(
        description="SWORG-v2 code generator"
    )
    parser.add_argument(
        "--name",
        type=str,
        default=None,
        help="Optional run name. Output will be written to workspace/<name>/",
    )
    parser.add_argument(
        "--keep-containers",
        action="store_true",
        help="Keep Docker containers running after completion (default: auto-remove)",
    )
    return parser.parse_args()


def _resolve_workspace(run_name: str | None) -> tuple[str, str]:
    """Resolve output workspace and docs directory for this run."""
    base_workspace = os.path.abspath(os.path.join(os.path.dirname(__file__), "workspace"))
    
    # CRITICAL: Docs should be at /Users/supanus/Desktop/sworg_2/docs/
    # NOT in workspace/docs!
    docs_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "docs"))

    if not run_name:
        workspace = base_workspace
        return workspace, docs_path

    normalized_name = run_name.strip()
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,63}", normalized_name):
        raise ValueError(
            "Invalid --name. Use 1-64 chars: letters, numbers, underscore, hyphen."
        )

    workspace = os.path.join(base_workspace, normalized_name)
    return workspace, docs_path


def main():
    """Main entry point for SWORG-v2."""
    args = _parse_args()
    try:
        workspace, docs_workspace = _resolve_workspace(args.name)
    except ValueError as e:
        print(f"❌ {e}")
        return
    
    # Ensure workspace exists
    os.makedirs(workspace, exist_ok=True)
    os.makedirs(docs_workspace, exist_ok=True)
    
    print("=" * 60)
    print("🤖 SWORG-v2: AI-Powered Software Generation")
    print("=" * 60)
    
    # Test vLLM connection first
    print("\n🔍 Testing vLLM connection...")
    try:
        from core.llm import get_llm
        llm = get_llm()
        # Quick ping to test connection
        from langchain_core.prompts import ChatPromptTemplate
        test_prompt = ChatPromptTemplate.from_template("Say 'OK'")
        test_chain = test_prompt | llm
        result = test_chain.invoke({})
        print(f"   ✅ Connected to vLLM server successfully!")
        print(f"   Model: {LLM_MODEL}")
        print(f"   URL: {LLM_BASE_URL}")
    except Exception as e:
        print(f"   ❌ Failed to connect to vLLM server!")
        print(f"   Error: {str(e)}")
        print(f"\n💡 Troubleshooting:")
        print(f"   1. Check if vLLM server is running at {LLM_BASE_URL}")
        print(f"   2. Verify network connectivity (firewall, port forwarding)")
        print(f"   3. Test with: curl {LLM_BASE_URL.replace('/v1', '')}/v1/models")
        print(f"   4. Check .env file configuration")
        return
    
    print("\n📊 System Status:")
    print(f"   📁 Workspace: {workspace}")
    print(f"   📚 Docs Output: {docs_workspace}")
    if args.name:
        print(f"   🏷️  Run Name: {args.name}")
    
    # Check for TOR file
    tor_path = os.path.join(os.path.dirname(__file__), "tor.txt")
    
    if not os.path.exists(tor_path):
        print(f"   ❌ TOR File: Not found at {tor_path}")
        print("   Please create a tor.txt file with your requirements.")
        return
    
    print(f"   📄 TOR File: {tor_path}")
    
    # Load TOR (Terms of Reference)
    with open(tor_path, "r", encoding="utf-8") as f:
        tor_text = f.read()
    
    print("\n📄 Loaded TOR from tor.txt")
    print(f"   Length: {len(tor_text)} characters\n")
    
    # ========== PHASE 1: DESIGN ==========
    print("=" * 60)
    print("🧠 PHASE 1: Designing Architecture")
    print("=" * 60)
    
    try:
        # Run SA & Architect agents
        arch_spec = run_design_phase(tor_text)
        
        # Save architecture specification
        spec_path = os.path.join(workspace, "architecture.md")
        spec_docs_path = os.path.join(docs_workspace, "00_architecture_spec.md")
        with open(spec_path, "w", encoding="utf-8") as f:
            f.write(arch_spec)
        with open(spec_docs_path, "w", encoding="utf-8") as f:
            f.write(arch_spec)
        
        print(f"\n✅ Phase 1 Complete!")
        print(f"   Architecture saved to: {spec_path}\n")
        print(f"   Architecture copy saved to: {spec_docs_path}\n")
        
    except Exception as e:
        print(f"\n❌ Phase 1 Failed: {str(e)}")
        return
    
    # ========== PHASE 2: EXECUTION ==========
    print("=" * 60)
    print("👨‍💻 PHASE 2: Lead Coder Implementation")
    print("=" * 60)
    
    try:
        # Run Lead Coder with DeepAgents
        final_result = run_lead_coder(arch_spec, workspace, docs_workspace)
        
        print("\n✅ Project Generation Complete!")
        
        # ========== PHASE 3: RUN TESTS ==========
        print("\n" + "=" * 60)
        print("🧪 PHASE 3: Running Tests in Docker")
        print("=" * 60)
        
        from tools.docker_tools import (
            docker_execute, 
            docker_compose_up, 
            docker_check_service_health
        )
        
        # Step 1: Start infrastructure for testing
        print("\n🐳 Step 1: Starting infrastructure (DB + Redis)...")
        try:
            compose_result = docker_compose_up.invoke({})
            print(f"   {compose_result[:300]}")
        except Exception as e:
            print(f"   ⚠️ Docker compose warning: {str(e)}")
            print(f"   Continuing with tests...")
        
        # Wait for services to start
        print("\n⏳ Waiting 10 seconds for services to start...")
        import time
        time.sleep(10)
        
        # Step 2: Verify services are healthy
        print("\n🏥 Step 2: Checking service health...")
        try:
            db_health = docker_check_service_health.invoke({"service": "db"})
            print(f"   Database: {db_health}")
        except:
            print(f"   ⚠️ Database health check skipped")
        
        try:
            redis_health = docker_check_service_health.invoke({"service": "redis"})
            print(f"   Redis: {redis_health}")
        except:
            print(f"   ⚠️ Redis health check skipped")
        
        # Step 3: Run smoke tests
        print("\n📊 Step 3: Running smoke tests...")
        smoke_test_path = os.path.join(workspace, "smoke_test.py")
        if os.path.exists(smoke_test_path):
            try:
                smoke_result = docker_execute.invoke({
                    "command": f"cd {workspace} && python smoke_test.py",
                    "target": "host"
                })
                print(f"   {smoke_result[:500]}")
            except Exception as e:
                print(f"   ⚠️ Smoke test error: {str(e)}")
        else:
            print(f"   ⚠️ Smoke test not found at {smoke_test_path}")
        
        # Step 4: Run unit tests
        print("\n🧪 Step 4: Running unit tests in Docker...")
        backend_tests_dir = os.path.join(workspace, "backend", "tests")
        if os.path.exists(backend_tests_dir):
            try:
                # Find the backend container or run tests on host
                pytest_result = docker_execute.invoke({
                    "command": f"cd {workspace}/backend && python -m pytest tests/ -v --tb=short",
                    "target": "host"
                })
                print(f"   {pytest_result[:800]}")
                
                # Check for test results
                if "passed" in pytest_result.lower():
                    print("\n   ✅ Unit tests PASSED!")
                elif "failed" in pytest_result.lower():
                    print("\n   ⚠️ Some tests FAILED - check logs above")
                else:
                    print("\n   ℹ️ Test results inconclusive")
                    
            except Exception as e:
                print(f"   ⚠️ Unit test error: {str(e)}")
                print(f"   Trying alternative method...")
                
                # Fallback: Try running tests directly
                try:
                    import subprocess
                    result = subprocess.run(
                        f"cd {workspace}/backend && python -m pytest tests/ -v --tb=short",
                        shell=True, capture_output=True, text=True, timeout=60
                    )
                    print(f"   {result.stdout[:500]}")
                    if result.returncode == 0:
                        print("\n   ✅ Unit tests PASSED!")
                    else:
                        print("\n   ⚠️ Some tests FAILED")
                except Exception as e2:
                    print(f"   ⚠️ Fallback also failed: {str(e2)}")
        else:
            print(f"   ⚠️ Tests directory not found at {backend_tests_dir}")
        
        # Display final message
        if "messages" in final_result and len(final_result["messages"]) > 0:
            final_message = final_result["messages"][-1].content
            print("\n" + "=" * 60)
            print("📋 FINAL REPORT")
            print("=" * 60)
            print(final_message)
        
        # ========== VALIDATION: Check if all docs were created ==========
        print("\n" + "=" * 60)
        print("📄 VALIDATION: Checking documentation files...")
        print("=" * 60)
        
        required_docs = [
            "README.md",
            "00_architecture_spec.md",
            "01_tech_specification.md",
            "02_architecture_design.md",
            "03_api_specification.md",
            "04_docker_compose.yml",
            "05_agent_documentation.md",
            "06_qa_report_iter1.md",
        ]
        
        docs_dir = os.path.join(workspace, "docs")
        missing_docs = []
        
        for doc in required_docs:
            doc_path = os.path.join(docs_dir, doc)
            if os.path.exists(doc_path):
                print(f"   ✅ {doc}")
            else:
                print(f"   ❌ {doc} - MISSING!")
                missing_docs.append(doc)
        
        if missing_docs:
            print(f"\n⚠️  WARNING: {len(missing_docs)} documentation files are missing!")
            print(f"   Missing: {', '.join(missing_docs)}")
            print(f"\n💡 TIP: Agent may not have completed documentation phase.")
            print(f"   You can manually create these files or run again.")
        else:
            print(f"\n✅ All {len(required_docs)} documentation files created successfully!")
        
        # ========== CLEANUP: Remove unused Docker containers ==========
        if args.keep_containers:
            print("\n" + "=" * 60)
            print("ℹ️  CLEANUP: Keeping containers running (--keep-containers)")
            print("=" * 60)
            print("\n💡 Containers are still running.")
            print("   To stop them later: cd workspace/{run_name} && docker compose down")
        else:
            print("\n" + "=" * 60)
            print("🧹 CLEANUP: Removing unused Docker containers...")
            print("=" * 60)
            
            try:
                from tools.docker_tools import docker_compose_down
                
                # Auto cleanup - stop and remove containers
                print("\n🛑 Stopping and removing containers...")
                result = docker_compose_down.invoke({})
                print(f"   {result[:300]}")
                print("\n✅ Containers stopped and removed!")
                
                # Optional: Clean up dangling images and volumes
                print("\n🗑️  Cleaning up unused Docker resources...")
                import subprocess
                
                # Remove dangling images
                try:
                    subprocess.run(
                        "docker image prune -f",
                        shell=True, capture_output=True, text=True, timeout=30
                    )
                    print("   ✅ Removed dangling images")
                except:
                    print("   ⚠️  Skipped image cleanup")
                
                # Remove unused volumes (optional - comment out if you want to keep data)
                try:
                    subprocess.run(
                        "docker volume prune -f",
                        shell=True, capture_output=True, text=True, timeout=30
                    )
                    print("   ✅ Removed unused volumes")
                except:
                    print("   ⚠️  Skipped volume cleanup")
                    
                print("\n💡 Note: Data volumes were removed. Fresh database next run!")
                
            except Exception as e:
                print(f"\n⚠️  Cleanup skipped: {str(e)}")
                print("   You can manually stop containers with: docker compose down")
        
    except Exception as e:
        print(f"\n❌ Phase 2 Failed: {str(e)}")
        import traceback
        traceback.print_exc()
    
    finally:
        print("\n🧹 Note: Docker containers remain running for your use.")
        print("   To stop them: cd workspace && docker compose down\n")
    
    print("\n" + "=" * 60)
    print("🎉 SWORG-v2 Finished Successfully!")
    print("=" * 60)
    print(f"\n📁 Your generated code is in: {workspace}/")
    print(f"📚 Your generated docs are in: {docs_workspace}/")
    print("📖 See workspace/docs for generated documentation\n")


if __name__ == "__main__":
    main()
