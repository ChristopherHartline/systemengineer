#!/usr/bin/env python3
"""
Quick test to verify all imports work correctly
"""

import sys

def test_imports():
    """Test that all main modules can be imported"""
    print("Testing imports...\n")

    tests = []

    # Test models
    try:
        from models.base import AgentState, AgentRole, DiagramType
        print("✓ models.base")
        tests.append(True)
    except Exception as e:
        print(f"✗ models.base: {e}")
        tests.append(False)

    try:
        from models.sysml import BlockDefinition, Requirement, Activity, StateMachine
        print("✓ models.sysml")
        tests.append(True)
    except Exception as e:
        print(f"✗ models.sysml: {e}")
        tests.append(False)

    try:
        from models.messages import ChatMessage, AgentMessage
        print("✓ models.messages")
        tests.append(True)
    except Exception as e:
        print(f"✗ models.messages: {e}")
        tests.append(False)

    # Test agents
    try:
        from agents.base import BaseAgent
        print("✓ agents.base")
        tests.append(True)
    except Exception as e:
        print(f"✗ agents.base: {e}")
        tests.append(False)

    try:
        from agents import (
            OrchestratorAgent,
            RequirementsEngineerAgent,
            SystemArchitectAgent,
            DiagramGeneratorAgent,
            VLMInterpreterAgent,
            ValidatorAgent,
        )
        print("✓ agents (all)")
        tests.append(True)
    except Exception as e:
        print(f"✗ agents: {e}")
        tests.append(False)

    # Test workflows
    try:
        from workflows import create_workflow, SystemEngineeringWorkflow
        print("✓ workflows")
        tests.append(True)
    except Exception as e:
        print(f"✗ workflows: {e}")
        tests.append(False)

    # Test utils
    try:
        from utils import (
            StorageManager,
            RequirementValidator,
            ArchitectureValidator,
            DiagramValidator,
        )
        print("✓ utils")
        tests.append(True)
    except Exception as e:
        print(f"✗ utils: {e}")
        tests.append(False)

    # Test API
    try:
        from api.main import app
        print("✓ api.main")
        tests.append(True)
    except Exception as e:
        print(f"✗ api.main: {e}")
        tests.append(False)

    # Summary
    print("\n" + "=" * 50)
    passed = sum(tests)
    total = len(tests)
    print(f"Results: {passed}/{total} imports successful")

    if passed == total:
        print("✅ All imports working!")
        return 0
    else:
        print("⚠️  Some imports failed. Check dependencies.")
        return 1


def test_environment():
    """Test environment configuration"""
    print("\n" + "=" * 50)
    print("Testing environment...\n")

    import os
    from pathlib import Path

    # Check for .env file
    if Path(".env").exists():
        print("✓ .env file exists")
    else:
        print("⚠️  .env file not found (copy from .env.example)")

    # Check for API key
    from dotenv import load_dotenv
    load_dotenv()

    api_key = os.getenv("ANTHROPIC_API_KEY")
    if api_key and api_key != "your_claude_api_key_here":
        print("✓ ANTHROPIC_API_KEY is set")
    else:
        print("⚠️  ANTHROPIC_API_KEY not configured")

    # Check storage directories
    storage_path = Path("./storage")
    if storage_path.exists():
        print("✓ storage directory exists")
        for subdir in ["requirements", "diagrams", "analysis"]:
            if (storage_path / subdir).exists():
                print(f"  ✓ storage/{subdir}")
            else:
                print(f"  ⚠️  storage/{subdir} missing")
    else:
        print("⚠️  storage directory not found")

    print()


def main():
    """Run all tests"""
    print("\n" + "=" * 50)
    print("SYSTEM ENGINEERING WORKFLOW - IMPORT TEST")
    print("=" * 50 + "\n")

    exit_code = test_imports()
    test_environment()

    print("=" * 50)
    print("\nTo run the system:")
    print("  CLI:    python main.py cli 'Your system description'")
    print("  Server: python main.py server")
    print("  Help:   python main.py --help")
    print("\n" + "=" * 50 + "\n")

    return exit_code


if __name__ == "__main__":
    sys.exit(main())
