#!/usr/bin/env python3
"""Test script for new features."""

import sys
sys.path.insert(0, '.')

from runtime.tools import shell, knowledge, external_llm

def test_terminal_command():
    """Test execute_terminal_command."""
    print("=" * 60)
    print("Testing: execute_terminal_command")
    print("=" * 60)
    
    # Test simple command
    result = shell.execute_terminal_command("echo 'Hello from terminal'")
    print(result)
    print()
    
    # Test with working directory
    result = shell.execute_terminal_command("pwd", working_dir="/tmp")
    print(result)
    print()

def test_knowledge_base():
    """Test Linux command knowledge base."""
    print("=" * 60)
    print("Testing: Linux Command Knowledge Base")
    print("=" * 60)
    
    # Test query
    result = knowledge.query_linux_commands("grep")
    print(result)
    print()
    
    # Test list categories
    result = knowledge.list_command_categories()
    print(result)
    print()
    
    # Test get examples
    result = knowledge.get_command_examples("ls")
    print(result)
    print()

def test_external_llm():
    """Test external LLM integration."""
    print("=" * 60)
    print("Testing: External LLM (Gemini)")
    print("=" * 60)
    
    # Test connection
    result = external_llm.test_gemini_connection()
    print(result)
    print()
    
    # Test sanitization
    from runtime.tools.external_llm import sanitize_query
    test_query = "My email is test@example.com and IP is 192.168.1.1"
    sanitized, redacted = sanitize_query(test_query)
    print(f"Original: {test_query}")
    print(f"Sanitized: {sanitized}")
    print(f"Redacted items: {redacted}")
    print()

if __name__ == "__main__":
    print("\n🧪 Testing New Features\n")
    
    try:
        test_terminal_command()
    except Exception as e:
        print(f"❌ Terminal command test failed: {e}\n")
    
    try:
        test_knowledge_base()
    except Exception as e:
        print(f"❌ Knowledge base test failed: {e}\n")
    
    try:
        test_external_llm()
    except Exception as e:
        print(f"❌ External LLM test failed: {e}\n")
    
    print("✅ All tests completed!")
