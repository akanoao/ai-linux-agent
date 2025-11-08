#!/usr/bin/env python3
"""Test script to verify AI Linux Agent installation and functionality."""
import sys
import requests
import time
from pathlib import Path


def print_header(text):
    """Print a formatted header."""
    print("\n" + "=" * 60)
    print(f"  {text}")
    print("=" * 60)


def print_status(test_name, passed, message=""):
    """Print test status."""
    status = "✓ PASS" if passed else "✗ FAIL"
    color = "\033[92m" if passed else "\033[91m"
    reset = "\033[0m"
    print(f"{color}{status}{reset} - {test_name}")
    if message:
        print(f"      {message}")


def test_python_version():
    """Test Python version."""
    version = sys.version_info
    passed = version.major == 3 and version.minor >= 10
    print_status(
        "Python Version",
        passed,
        f"Python {version.major}.{version.minor}.{version.micro}"
    )
    return passed


def test_imports():
    """Test required Python imports."""
    required = [
        "fastapi",
        "uvicorn",
        "pydantic",
        "requests",
        "typer",
        "rich",
        "sqlalchemy"
    ]
    
    all_passed = True
    for module in required:
        try:
            __import__(module)
            print_status(f"Import {module}", True)
        except ImportError:
            print_status(f"Import {module}", False, "Not installed")
            all_passed = False
    
    return all_passed


def test_ollama_connection():
    """Test Ollama connection."""
    try:
        response = requests.get("http://localhost:11434/api/tags", timeout=5)
        passed = response.status_code == 200
        
        if passed:
            data = response.json()
            models = [m["name"] for m in data.get("models", [])]
            has_model = any("qwen2.5" in m or "gemma" in m for m in models)
            
            print_status("Ollama Connection", True, "Connected")
            print_status("LLM Model Available", has_model, f"Models: {', '.join(models[:3])}")
            return has_model
        else:
            print_status("Ollama Connection", False, "Not responding")
            return False
    except Exception as e:
        print_status("Ollama Connection", False, str(e))
        return False


def test_file_structure():
    """Test project file structure."""
    required_files = [
        "runtime/main.py",
        "runtime/api.py",
        "runtime/agent.py",
        "runtime/llm/client.py",
        "runtime/tools/__init__.py",
        "runtime/policy/guard.py",
        "runtime/memory/db.py",
        "cli/agentctl.py",
        "webui/index.html",
        "requirements.txt",
        "README.md"
    ]
    
    all_passed = True
    for file_path in required_files:
        exists = Path(file_path).exists()
        if not exists:
            print_status(f"File: {file_path}", False, "Missing")
            all_passed = False
    
    if all_passed:
        print_status("File Structure", True, "All required files present")
    
    return all_passed


def test_database_directory():
    """Test database directory."""
    db_dir = Path.home() / ".ai-agent"
    exists = db_dir.exists()
    
    if not exists:
        db_dir.mkdir(exist_ok=True)
        print_status("Database Directory", True, "Created ~/.ai-agent")
    else:
        print_status("Database Directory", True, "~/.ai-agent exists")
    
    return True


def test_server_running():
    """Test if server is running."""
    try:
        response = requests.get("http://localhost:8000/health", timeout=2)
        passed = response.status_code == 200
        
        if passed:
            data = response.json()
            print_status("Server Running", True, f"Status: {data.get('status')}")
            print_status("LLM Connected", data.get("llm_connected", False))
            return True
        else:
            print_status("Server Running", False, "Not responding")
            return False
    except Exception:
        print_status("Server Running", False, "Not started")
        return False


def test_api_endpoints():
    """Test API endpoints."""
    endpoints = [
        ("/", "Root"),
        ("/health", "Health Check"),
        ("/tools", "Tools List"),
        ("/history", "History")
    ]
    
    all_passed = True
    for endpoint, name in endpoints:
        try:
            response = requests.get(f"http://localhost:8000{endpoint}", timeout=5)
            passed = response.status_code == 200
            print_status(f"Endpoint: {name}", passed)
            if not passed:
                all_passed = False
        except Exception as e:
            print_status(f"Endpoint: {name}", False, str(e))
            all_passed = False
    
    return all_passed


def test_simple_prompt():
    """Test a simple prompt."""
    try:
        response = requests.post(
            "http://localhost:8000/prompt",
            json={"prompt": "what is 2+2?", "allow_sudo": False},
            timeout=30
        )
        
        passed = response.status_code == 200
        
        if passed:
            data = response.json()
            print_status("Simple Prompt", True, f"Iterations: {data.get('iterations')}")
            return True
        else:
            print_status("Simple Prompt", False, f"Status: {response.status_code}")
            return False
    except Exception as e:
        print_status("Simple Prompt", False, str(e))
        return False


def main():
    """Run all tests."""
    print_header("AI Linux Agent - Installation Test")
    
    print("\n📋 Testing Prerequisites...")
    prereq_passed = test_python_version()
    
    print("\n📦 Testing Python Dependencies...")
    imports_passed = test_imports()
    
    print("\n🔌 Testing Ollama...")
    ollama_passed = test_ollama_connection()
    
    print("\n📁 Testing File Structure...")
    files_passed = test_file_structure()
    
    print("\n💾 Testing Database...")
    db_passed = test_database_directory()
    
    print("\n🌐 Testing Server...")
    server_running = test_server_running()
    
    if server_running:
        print("\n🔗 Testing API Endpoints...")
        api_passed = test_api_endpoints()
        
        print("\n🤖 Testing Agent Functionality...")
        prompt_passed = test_simple_prompt()
    else:
        print("\n⚠️  Server not running. Start it with: python3 -m runtime.main")
        api_passed = False
        prompt_passed = False
    
    # Summary
    print_header("Test Summary")
    
    all_tests = [
        ("Prerequisites", prereq_passed),
        ("Dependencies", imports_passed),
        ("Ollama", ollama_passed),
        ("File Structure", files_passed),
        ("Database", db_passed),
        ("Server", server_running),
        ("API Endpoints", api_passed),
        ("Agent Functionality", prompt_passed)
    ]
    
    passed_count = sum(1 for _, passed in all_tests if passed)
    total_count = len(all_tests)
    
    print(f"\nPassed: {passed_count}/{total_count} tests")
    
    if passed_count == total_count:
        print("\n✅ All tests passed! Your AI Linux Agent is ready to use.")
        print("\nNext steps:")
        print("  1. Use the web UI: http://localhost:8000/webui/index.html")
        print("  2. Use the CLI: ./cli/agentctl.py prompt 'your command'")
        print("  3. Read the README.md for more information")
        return 0
    else:
        print("\n⚠️  Some tests failed. Please review the output above.")
        print("\nCommon fixes:")
        if not imports_passed:
            print("  - Install dependencies: pip install -r requirements.txt")
        if not ollama_passed:
            print("  - Install Ollama: curl -fsSL https://ollama.com/install.sh | sh")
            print("  - Pull model: ollama pull qwen2.5:1.5b")
        if not server_running:
            print("  - Start server: python3 -m runtime.main")
        return 1


if __name__ == "__main__":
    sys.exit(main())
