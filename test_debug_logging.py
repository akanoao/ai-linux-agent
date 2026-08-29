#!/usr/bin/env python3
"""Test script to verify debug logging for RAG and tool calling."""

import sys
import logging
from pathlib import Path

# Add runtime to path
sys.path.insert(0, str(Path(__file__).parent))

from runtime.llm.client import LLMClient
from runtime.agent import Agent
from runtime.policy.guard import PolicyGuard
from runtime.memory.db import Database


def setup_logging():
    """Configure detailed logging."""
    # Create formatters
    detailed_formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - [%(filename)s:%(lineno)d]\n%(message)s\n',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    # Setup console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.DEBUG)
    console_handler.setFormatter(detailed_formatter)
    
    # Setup file handler
    log_file = Path(__file__).parent / "test_debug.log"
    file_handler = logging.FileHandler(log_file, mode='w')
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(detailed_formatter)
    
    # Configure root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(logging.DEBUG)
    root_logger.addHandler(console_handler)
    root_logger.addHandler(file_handler)
    
    # Configure specific loggers
    logging.getLogger('runtime.llm.client').setLevel(logging.DEBUG)
    logging.getLogger('runtime.rag.retriever').setLevel(logging.DEBUG)
    logging.getLogger('runtime.agent').setLevel(logging.DEBUG)
    
    print(f"\n{'='*80}")
    print(f"Debug logging enabled. Log file: {log_file}")
    print(f"{'='*80}\n")
    
    return log_file


def test_rag_and_tool_calling():
    """Test RAG retrieval and tool calling with debug output."""
    print("\n" + "="*80)
    print("TESTING RAG AND TOOL CALLING WITH DEBUG LOGGING")
    print("="*80 + "\n")
    
    # Initialize components
    print("1. Initializing components...")
    llm = LLMClient(
        base_url="http://localhost:11434",
        model="qwen2.5:1.5b-instruct"
    )
    
    # Check if RAG is available
    vectorstore_path = Path(__file__).parent / "vectorstore"
    if vectorstore_path.exists():
        print(f"2. Enabling RAG with vectorstore: {vectorstore_path}")
        llm.enable_rag(str(vectorstore_path))
    else:
        print(f"2. RAG vectorstore not found at {vectorstore_path}")
        print("   RAG will be disabled for this test")
    
    policy = PolicyGuard()
    db = Database()
    
    agent = Agent(
        llm_client=llm,
        policy_guard=policy,
        database=db
    )
    
    print("\n" + "="*80)
    print("RUNNING TEST TASK")
    print("="*80 + "\n")
    
    # Test with a simple task that should trigger tool calling
    test_prompt = "list the files in the current directory"
    
    print(f"Task: {test_prompt}\n")
    
    result = agent.process_task(test_prompt, max_iterations=5)
    
    print("\n" + "="*80)
    print("TEST RESULTS")
    print("="*80)
    print(f"Success: {result['success']}")
    print(f"Iterations: {result['iterations']}")
    print(f"Tool calls: {len(result['execution_log'])}")
    print(f"\nResponse:\n{result['response']}")
    
    if result['execution_log']:
        print(f"\nExecution Log:")
        for i, log in enumerate(result['execution_log'], 1):
            print(f"\n{i}. Tool: {log['tool']}")
            print(f"   Args: {log['arguments']}")
            print(f"   Result: {log['result'][:200]}...")
    
    print("\n" + "="*80)
    print("TEST COMPLETED")
    print("="*80 + "\n")


def test_rag_query():
    """Test RAG query separately."""
    print("\n" + "="*80)
    print("TESTING RAG QUERY")
    print("="*80 + "\n")
    
    vectorstore_path = Path(__file__).parent / "vectorstore"
    if not vectorstore_path.exists():
        print(f"RAG vectorstore not found at {vectorstore_path}")
        print("Skipping RAG query test")
        return
    
    llm = LLMClient(
        base_url="http://localhost:11434",
        model="qwen2.5:1.5b-instruct",
        rag_vectorstore_path=str(vectorstore_path)
    )
    
    test_question = "How do I list files in Linux?"
    
    print(f"Question: {test_question}\n")
    
    result = llm.query_with_rag(test_question, k=3, return_sources=True)
    
    print("\n" + "="*80)
    print("RAG QUERY RESULTS")
    print("="*80)
    print(f"\nAnswer:\n{result['answer']}")
    
    if result.get('sources'):
        print(f"\nSources ({len(result['sources'])}):")
        for i, source in enumerate(result['sources'], 1):
            print(f"\n{i}. {source['metadata']}")
            print(f"   {source['content'][:150]}...")
    
    print("\n" + "="*80 + "\n")


if __name__ == "__main__":
    # Setup logging first
    log_file = setup_logging()
    
    print("\nThis test will show detailed debug output for:")
    print("  1. RAG document retrieval")
    print("  2. LLM input (messages, tools, context)")
    print("  3. LLM output (content, tool calls)")
    print("  4. Tool execution")
    print()
    input("Press Enter to start the test...")
    
    try:
        # Test RAG query if available
        test_rag_query()
        
        # Test full agent with tool calling
        test_rag_and_tool_calling()
        
        print(f"\n{'='*80}")
        print(f"All tests completed!")
        print(f"Check the log file for detailed debug output: {log_file}")
        print(f"{'='*80}\n")
        
    except KeyboardInterrupt:
        print("\n\nTest interrupted by user")
        sys.exit(0)
    except Exception as e:
        print(f"\n\nError during test: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
