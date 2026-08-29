"""
DEBUG LOGGING FLOW VISUALIZATION
=================================

This shows what gets logged at each step when processing a task.

TASK: "list files in current directory"

┌─────────────────────────────────────────────────────────────────────────┐
│ 1. AGENT RECEIVES TASK                                                  │
│    Location: runtime/agent.py - process_task()                          │
│                                                                          │
│    LOG OUTPUT:                                                           │
│    ################################                                      │
│    NEW TASK STARTED                                                     │
│    ################################                                      │
│    Prompt: list files in current directory                              │
│    Max iterations: 10                                                    │
│    ################################                                      │
└─────────────────────────────────────────────────────────────────────────┘
                                    ↓
┌─────────────────────────────────────────────────────────────────────────┐
│ 2. ITERATION 1 BEGINS                                                   │
│    Location: runtime/agent.py - process_task() loop                     │
│                                                                          │
│    LOG OUTPUT:                                                           │
│    =====================================                                │
│    ITERATION 1/10                                                        │
│    =====================================                                │
│    Calling LLM.generate_response...                                     │
│      - Prompt: list files in current directory                          │
│      - Tool schemas: 25                                                  │
│      - Conversation history: 0 messages                                 │
└─────────────────────────────────────────────────────────────────────────┘
                                    ↓
┌─────────────────────────────────────────────────────────────────────────┐
│ 3. LLM CLIENT: GENERATE RESPONSE                                        │
│    Location: runtime/llm/client.py - generate_response()                │
│                                                                          │
│    LOG OUTPUT:                                                           │
│    =====================================                                │
│    GENERATE_RESPONSE CALLED                                             │
│    =====================================                                │
│    User prompt: list files in current...                                │
│    Tools: 25                                                             │
│    Conversation history: 0 messages                                     │
│                                                                          │
│    Base system prompt length: 1234 chars                                │
└─────────────────────────────────────────────────────────────────────────┘
                                    ↓
                           ┌────────┴────────┐
                           │  RAG ENABLED?   │
                           └────────┬────────┘
                                    │
                    ┌───────────────┴───────────────┐
                   YES                             NO
                    │                               │
                    ↓                               ↓
    ┌───────────────────────────────┐    ┌──────────────────┐
    │ 4a. RAG RETRIEVAL             │    │ 4b. NO RAG       │
    │ Location: runtime/rag/        │    │                  │
    │ retriever.py - retrieve()     │    │ LOG OUTPUT:      │
    │                               │    │ *** RAG IS       │
    │ LOG OUTPUT:                   │    │ DISABLED ***     │
    │ *** RAG IS ENABLED ***        │    └──────────────────┘
    │ Initializing RAG retriever... │              │
    │ Retrieving documents...       │              │
    │                               │              │
    │ ========================      │              │
    │ RAG RETRIEVE CALLED           │              │
    │ ========================      │              │
    │ Query: list files...          │              │
    │ k: 3                          │              │
    │                               │              │
    │ Retrieved 3 documents:        │              │
    │                               │              │
    │ --- Document 1 ---            │              │
    │ Content length: 245 chars     │              │
    │ Metadata: {source: ls.txt}    │              │
    │ Preview: The ls command...    │              │
    │                               │              │
    │ --- Document 2 ---            │              │
    │ ...                           │              │
    │                               │              │
    │ Total RAG context: 734 chars  │              │
    │ Enhanced system prompt        │              │
    └───────────────┬───────────────┘              │
                    │                               │
                    └───────────────┬───────────────┘
                                    ↓
┌─────────────────────────────────────────────────────────────────────────┐
│ 5. LLM CLIENT: SEND CHAT REQUEST                                        │
│    Location: runtime/llm/client.py - chat()                             │
│                                                                          │
│    LOG OUTPUT:                                                           │
│    =========================================                             │
│    LLM CHAT REQUEST                                                     │
│    =========================================                             │
│    Model: qwen2.5:1.5b-instruct                                         │
│    Temperature: 0.7                                                      │
│    Number of messages: 2                                                │
│    Tools provided: 25                                                    │
│                                                                          │
│    --- Message 1 (system) ---                                           │
│    You are an AI assistant...                                           │
│    RELEVANT CONTEXT FROM KNOWLEDGE BASE:                                │
│    [Document 1]                                                          │
│    The ls command lists directory contents...                           │
│    [Document 2]                                                          │
│    Use ls -la to show all files...                                      │
│                                                                          │
│    --- Message 2 (user) ---                                             │
│    list files in current directory                                      │
│                                                                          │
│    --- Tools (25) ---                                                   │
│      - list_directory: List all files and directories...                │
│      - read_file: Read and return the contents...                       │
│      ... and 23 more tools                                              │
│                                                                          │
│    Sending request to Ollama API: http://localhost:11434/api/chat       │
└─────────────────────────────────────────────────────────────────────────┘
                                    ↓
                        ┌──────────────────────┐
                        │   OLLAMA PROCESSES   │
                        │   REQUEST AND        │
                        │   GENERATES RESPONSE │
                        └──────────┬───────────┘
                                    ↓
┌─────────────────────────────────────────────────────────────────────────┐
│ 6. LLM CLIENT: RECEIVE RESPONSE                                         │
│    Location: runtime/llm/client.py - chat()                             │
│                                                                          │
│    LOG OUTPUT:                                                           │
│    =========================================                             │
│    LLM RESPONSE                                                         │
│    =========================================                             │
│    Role: assistant                                                       │
│                                                                          │
│    --- Content ---                                                      │
│    I'll help you list the files in the current directory.               │
│                                                                          │
│    --- Tool Calls (1) ---                                               │
│                                                                          │
│    Tool Call 1:                                                          │
│      ID: call_1                                                          │
│      Function: list_directory                                           │
│      Arguments: {"path": "."}                                           │
│    =========================================                             │
└─────────────────────────────────────────────────────────────────────────┘
                                    ↓
┌─────────────────────────────────────────────────────────────────────────┐
│ 7. AGENT: PROCESS TOOL CALL                                             │
│    Location: runtime/agent.py - process_task() loop                     │
│                                                                          │
│    LOG OUTPUT:                                                           │
│    Received LLM response:                                                │
│      - Role: assistant                                                   │
│      - Has content: True                                                │
│      - Has tool_calls: True                                             │
│                                                                          │
│    1 tool call(s) to execute:                                           │
│                                                                          │
│    --- Processing tool call 1/1 ---                                     │
│    Tool ID: call_1                                                       │
│    Tool name: list_directory                                            │
│    Parsed arguments from JSON string                                    │
│    Arguments: {                                                          │
│      "path": "."                                                         │
│    }                                                                     │
│    Logged tool call to database with ID: 123                            │
└─────────────────────────────────────────────────────────────────────────┘
                                    ↓
┌─────────────────────────────────────────────────────────────────────────┐
│ 8. AGENT: EXECUTE TOOL                                                  │
│    Location: runtime/agent.py - execute_tool()                          │
│                                                                          │
│    LOG OUTPUT:                                                           │
│    ========================                                             │
│    EXECUTE TOOL CALLED                                                  │
│    ========================                                             │
│    Tool name: list_directory                                            │
│    Arguments: {                                                          │
│      "path": "."                                                         │
│    }                                                                     │
│                                                                          │
│    Validating with policy guard...                                      │
│    Policy validation passed                                             │
│                                                                          │
│    Retrieving tool function for 'list_directory'...                     │
│    Tool function found: <function list_directory at 0x7f8b>             │
│                                                                          │
│    Executing tool 'list_directory' with arguments...                    │
│                                                                          │
│    Tool execution successful                                            │
│    Result type: <class 'str'>                                           │
│    Result length: 456 chars                                             │
│    Result preview: Files and directories in '.':                        │
│    - runtime/                                                            │
│    - examples/                                                           │
│    - test_debug_logging.py                                              │
│    ...                                                                   │
│    ========================                                             │
└─────────────────────────────────────────────────────────────────────────┘
                                    ↓
┌─────────────────────────────────────────────────────────────────────────┐
│ 9. AGENT: LOG EXECUTION                                                 │
│    Location: runtime/agent.py - process_task() loop                     │
│                                                                          │
│    LOG OUTPUT:                                                           │
│    Tool executed: list_directory                                        │
│    Result preview: Files and directories in '.':...                     │
└─────────────────────────────────────────────────────────────────────────┘
                                    ↓
┌─────────────────────────────────────────────────────────────────────────┐
│ 10. ITERATION 2 BEGINS                                                  │
│     Location: runtime/agent.py - process_task() loop                    │
│                                                                          │
│     LOG OUTPUT:                                                          │
│     =====================================                               │
│     ITERATION 2/10                                                       │
│     =====================================                               │
│     Calling LLM.generate_response...                                    │
│       - Prompt: (using conversation history)                            │
│       - Tool schemas: 25                                                 │
│       - Conversation history: 3 messages                                │
│                                                                          │
│     [LLM now sees: system prompt, user query, tool result]              │
└─────────────────────────────────────────────────────────────────────────┘
                                    ↓
┌─────────────────────────────────────────────────────────────────────────┐
│ 11. LLM PROVIDES FINAL ANSWER                                           │
│     Location: runtime/llm/client.py - chat()                            │
│                                                                          │
│     LOG OUTPUT:                                                          │
│     =========================================                            │
│     LLM RESPONSE                                                        │
│     =========================================                            │
│     Role: assistant                                                      │
│                                                                          │
│     --- Content ---                                                     │
│     Here are the files in the current directory:                        │
│     - runtime/ (directory)                                              │
│     - examples/ (directory)                                             │
│     - test_debug_logging.py (file)                                      │
│     ...                                                                  │
│                                                                          │
│     --- No Tool Calls ---                                               │
│     =========================================                            │
└─────────────────────────────────────────────────────────────────────────┘
                                    ↓
┌─────────────────────────────────────────────────────────────────────────┐
│ 12. AGENT: TASK COMPLETED                                               │
│     Location: runtime/agent.py - process_task()                         │
│                                                                          │
│     LOG OUTPUT:                                                          │
│     Received LLM response:                                               │
│       - Role: assistant                                                  │
│       - Has content: True                                               │
│       - Has tool_calls: False                                           │
│                                                                          │
│     *** TASK COMPLETED ***                                              │
│     Final response: Here are the files in the current directory:...     │
│     Total iterations: 2                                                  │
│     Total tool calls: 1                                                  │
└─────────────────────────────────────────────────────────────────────────┘

SUMMARY OF WHAT GETS LOGGED:
=============================

✓ Task initiation with full prompt
✓ Each iteration number and details
✓ RAG enable/disable status
✓ RAG document retrieval with previews
✓ Complete messages sent to LLM (including RAG context)
✓ All available tools
✓ Complete LLM response (content + tool calls)
✓ Tool call parsing and validation
✓ Tool execution with arguments and results
✓ Conversation history building
✓ Task completion or failure with summary

LOG FILES:
==========

Console (INFO level):
  - Task start/end
  - Iteration markers
  - Tool execution summaries
  - Final results

debug.log (DEBUG level):
  - Everything from console PLUS:
  - Complete message payloads
  - RAG document content
  - Full tool arguments
  - Detailed execution traces
  - Policy validation details
  - Error stack traces

GREP COMMANDS TO ANALYZE LOGS:
===============================

# See task flow
grep "ITERATION\|TASK\|Tool executed" debug.log

# See what LLM receives
grep -A 50 "LLM CHAT REQUEST" debug.log

# See what LLM returns
grep -A 20 "LLM RESPONSE" debug.log

# See RAG in action
grep "RAG\|Retrieved.*documents" debug.log

# See tool details
grep -A 10 "EXECUTE TOOL" debug.log

# Find errors
grep "ERROR\|Error\|Failed" debug.log

# Count iterations per task
grep "NEW TASK STARTED" debug.log -A 1000 | grep "ITERATION" | wc -l
"""

if __name__ == "__main__":
    print(__doc__)
