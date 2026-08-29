#!/usr/bin/env python3
"""Test script to verify WebUI executes commands instead of giving instructions."""

import requests
import json
import time

API_URL = "http://localhost:8000"

def test_file_creation():
    """Test creating files with specific names."""
    print("=" * 60)
    print("Testing: Create 3 files ab.txt, bc.txt, btc.txt in Pictures")
    print("=" * 60)
    
    payload = {
        "prompt": "create 3 files ab.txt, bc.txt, btc.txt in Pictures",
        "allow_sudo": False,
        "use_rag": True,
        "disable_file_tools": True
    }
    
    try:
        response = requests.post(f"{API_URL}/prompt", json=payload, timeout=30)
        response.raise_for_status()
        result = response.json()
        
        print("\n✓ Request successful")
        print(f"\nSuccess: {result.get('success')}")
        print(f"\nResponse: {result.get('response')[:200]}...")
        
        print("\n" + "=" * 60)
        print("EXECUTION LOG:")
        print("=" * 60)
        
        execution_log = result.get('execution_log', [])
        for i, entry in enumerate(execution_log, 1):
            print(f"\n{i}. {entry.get('tool', 'unknown')}")
            print(f"   Arguments: {json.dumps(entry.get('arguments', {}), indent=6)}")
            result_str = str(entry.get('result', ''))
            print(f"   Result: {result_str[:200]}...")
        
        print("\n" + "=" * 60)
        print("ANALYSIS:")
        print("=" * 60)
        
        # Check for forbidden responses
        response_text = result.get('response', '').lower()
        forbidden_phrases = [
            "sure! i can help",
            "here's how",
            "please provide",
            "to do this",
            "i can help you"
        ]
        
        found_forbidden = False
        for phrase in forbidden_phrases:
            if phrase in response_text:
                print(f"❌ FAIL: Found forbidden phrase: '{phrase}'")
                found_forbidden = True
        
        if not found_forbidden:
            print("✅ PASS: No forbidden explanation phrases found")
        
        # Check if execute_terminal_command was called
        has_execute_cmd = any(
            entry.get('tool') == 'execute_terminal_command' 
            for entry in execution_log
        )
        
        if has_execute_cmd:
            print("✅ PASS: execute_terminal_command was called")
            
            # Check the command
            for entry in execution_log:
                if entry.get('tool') == 'execute_terminal_command':
                    cmd = entry.get('arguments', {}).get('cmd', '')
                    print(f"\n   Command: {cmd}")
                    
                    if 'touch' in cmd and 'Pictures' in cmd:
                        print("✅ PASS: Correct command (touch with Pictures path)")
                    else:
                        print("❌ FAIL: Command doesn't match expected pattern")
                    
                    if 'ab.txt' in cmd and 'bc.txt' in cmd and 'btc.txt' in cmd:
                        print("✅ PASS: All 3 filenames present")
                    else:
                        print("❌ FAIL: Not all filenames present")
        else:
            print("❌ FAIL: execute_terminal_command was NOT called")
            print(f"   Instead called: {[e.get('tool') for e in execution_log]}")
        
        print("\n" + "=" * 60)
        print("VERDICT:")
        print("=" * 60)
        
        if has_execute_cmd and not found_forbidden:
            print("✅ TEST PASSED: WebUI is executing commands correctly!")
        else:
            print("❌ TEST FAILED: WebUI is still giving instructions instead of executing")
            print("\nPossible issues:")
            print("1. Model (qwen2.5:1.5b) may be too small")
            print("2. Server may not have been restarted")
            print("3. System prompt changes not taking effect")
            print("\nRecommendations:")
            print("- Try larger model: ollama pull qwen2.5:3b-instruct")
            print("- Restart server: python3 -m runtime.main")
        
    except requests.exceptions.RequestException as e:
        print(f"❌ ERROR: {e}")
        print("\nMake sure:")
        print("1. Server is running: python3 -m runtime.main")
        print("2. Ollama is running: ollama run qwen2.5:1.5b")

if __name__ == "__main__":
    print("\n" + "=" * 60)
    print("WebUI Execution Test")
    print("=" * 60)
    print("\nThis test verifies that the WebUI:")
    print("1. Executes commands instead of giving instructions")
    print("2. Uses execute_terminal_command tool")
    print("3. Generates correct bash commands")
    print("\n")
    
    test_file_creation()
    
    print("\n" + "=" * 60)
    print("Test Complete")
    print("=" * 60)
