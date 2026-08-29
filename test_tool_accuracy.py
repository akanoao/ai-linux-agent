#!/usr/bin/env python3
"""Test script to verify tool calling accuracy improvements."""

import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from runtime.llm.client import LLMClient
from runtime.policy.guard import PolicyGuard
from runtime.memory.db import Database
from runtime.agent import Agent
from runtime.tools import registry


def print_section(title):
    """Print a formatted section header."""
    print("\n" + "="*60)
    print(f"  {title}")
    print("="*60)


def test_tool_schemas():
    """Test that tool schemas are properly enhanced."""
    print_section("Testing Tool Schemas")
    
    schemas = registry.get_all_schemas()
    print(f"\nTotal tools registered: {len(schemas)}")
    
    # Check a few key tools
    test_tools = ["execute_terminal_command", "create_file", "query_linux_commands"]
    
    for tool_name in test_tools:
        schema = registry.get_schema(tool_name)
        if schema:
            print(f"\n✅ Tool: {tool_name}")
            print(f"   Description length: {len(schema.description)} chars")
            print(f"   Parameters: {list(schema.parameters.get('properties', {}).keys())}")
            print(f"   Required: {schema.parameters.get('required', [])}")
            print(f"   Has examples: {schema.examples is not None}")
            
            # Check if parameters have descriptions
            props = schema.parameters.get('properties', {})
            has_descriptions = all('description' in p for p in props.values())
            print(f"   All params have descriptions: {has_descriptions}")
        else:
            print(f"\n❌ Tool not found: {tool_name}")


def test_basic_tasks():
    """Test basic task execution."""
    print_section("Testing Basic Task Execution")
    
    # Initialize agent
    llm_client = LLMClient()
    policy_guard = PolicyGuard()
    database = Database()
    agent = Agent(llm_client, policy_guard, database)
    
    test_cases = [
        {
            "name": "List directory",
            "prompt": "list files in /tmp",
            "expected_tool": "execute_terminal_command"
        },
        {
            "name": "Create file",
            "prompt": "create a file /tmp/test_accuracy.txt with content 'test'",
            "expected_tool": "create_file"
        },
        {
            "name": "Read file",
            "prompt": "read the file /tmp/test_accuracy.txt",
            "expected_tool": "read_file"
        },
        {
            "name": "Query knowledge",
            "prompt": "how do I use the grep command?",
            "expected_tool": "query_linux_commands"
        }
    ]
    
    print("\nRunning test cases...")
    print("Note: This will make actual LLM calls\n")
    
    for i, test in enumerate(test_cases, 1):
        print(f"\n[Test {i}/{len(test_cases)}] {test['name']}")
        print(f"Prompt: {test['prompt']}")
        print(f"Expected tool: {test['expected_tool']}")
        
        try:
            result = agent.process_task(test['prompt'], max_iterations=3)
            
            if result['success']:
                # Check which tools were called
                tools_used = [call['tool'] for call in result['execution_log']]
                print(f"✅ Task completed")
                print(f"   Tools used: {tools_used}")
                print(f"   Iterations: {result['iterations']}")
                
                if test['expected_tool'] in tools_used:
                    print(f"   ✅ Correct tool was used!")
                else:
                    print(f"   ⚠️  Expected tool not used")
            else:
                print(f"❌ Task failed: {result['response']}")
                
        except Exception as e:
            print(f"❌ Error: {str(e)}")


def test_parameter_accuracy():
    """Test parameter passing accuracy."""
    print_section("Testing Parameter Accuracy")
    
    llm_client = LLMClient()
    policy_guard = PolicyGuard()
    database = Database()
    agent = Agent(llm_client, policy_guard, database)
    
    # Test with specific parameter requirements
    test_prompt = "create a file at /tmp/param_test.txt with the content 'parameter test'"
    
    print(f"\nPrompt: {test_prompt}")
    print("Expected: create_file(path='/tmp/param_test.txt', content='parameter test')")
    
    try:
        result = agent.process_task(test_prompt, max_iterations=2)
        
        if result['execution_log']:
            for call in result['execution_log']:
                print(f"\nTool called: {call['tool']}")
                print(f"Arguments: {call['arguments']}")
                
                # Check if parameters are correct
                if call['tool'] == 'create_file':
                    args = call['arguments']
                    if 'path' in args and 'content' in args:
                        print("✅ All required parameters provided")
                        if '/tmp/param_test.txt' in args['path']:
                            print("✅ Path parameter is correct")
                        if 'parameter test' in args['content']:
                            print("✅ Content parameter is correct")
                    else:
                        print("❌ Missing required parameters")
    except Exception as e:
        print(f"❌ Error: {str(e)}")


def main():
    """Run all tests."""
    print("\n" + "="*60)
    print("  TOOL ACCURACY TEST SUITE")
    print("="*60)
    
    # Test 1: Schema enhancements
    test_tool_schemas()
    
    # Test 2: Basic task execution (requires LLM)
    print("\n\nDo you want to run LLM-based tests? (y/n): ", end="")
    response = input().strip().lower()
    
    if response == 'y':
        if not LLMClient().check_connection():
            print("\n❌ Error: Cannot connect to Ollama. Make sure it's running.")
            print("   Run: ollama serve")
            return
        
        test_basic_tasks()
        test_parameter_accuracy()
    else:
        print("\nSkipping LLM-based tests.")
    
    print("\n" + "="*60)
    print("  TEST SUITE COMPLETE")
    print("="*60)
    print("\nNext steps:")
    print("1. Review the tool schemas above")
    print("2. If LLM tests were run, check tool selection accuracy")
    print("3. Consider upgrading to a larger model (llama3.1:8b) for better results")
    print("4. Run: ./cli/agentctl.py prompt 'list files in /tmp' to test manually")


if __name__ == "__main__":
    main()
