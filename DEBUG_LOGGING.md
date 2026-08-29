# Debug Logging Documentation

## Overview

This AI agent now includes comprehensive debug logging to track:

1. **RAG (Retrieval-Augmented Generation)** - What documents are retrieved and how they're used
2. **LLM Interactions** - Exactly what the LLM receives and outputs
3. **Tool Calling** - Which tools are called, with what arguments, and what results they return
4. **Agent Processing Loop** - How the agent iterates through task completion

## Quick Start

### Running with Debug Logging

```bash
# Start the server (debug logs to debug.log)
python3 -m runtime.main

# Or run the test script
python3 test_debug_logging.py
```

### Log Files

- **Server mode**: `debug.log` in the project root
- **Test mode**: `test_debug.log` in the project root

## What Gets Logged

### 1. RAG Retrieval (runtime/rag/retriever.py)

When RAG retrieves documents, you'll see:

```
============================================================
RAG RETRIEVE CALLED
============================================================
Query: How do I list files?
Number of docs to retrieve (k): 3

Retrieved 3 documents:

--- Document 1 ---
Content length: 245 chars
Metadata: {'source': 'example.txt'}
Content preview: The ls command lists directory contents...

--- Document 2 ---
Content length: 189 chars
Metadata: {'source': 'commands.txt'}
Content preview: Use ls -la to show all files including hidden...
============================================================
```

### 2. LLM Input (runtime/llm/client.py)

Before sending to the LLM:

```
================================================================================
LLM CHAT REQUEST
================================================================================
Model: qwen2.5:1.5b-instruct
Temperature: 0.7
Number of messages: 3
Tools provided: 25

--- Message 1 (system) ---
You are an AI assistant with access to Linux tools...
RELEVANT CONTEXT FROM KNOWLEDGE BASE:
[Document 1]
The ls command lists directory contents...
(Shows exactly what RAG context was added)

--- Message 2 (user) ---
list the files in the current directory

--- Tools (25) ---
  - list_directory: List all files and directories in a given path...
  - read_file: Read and return the contents of a text file...
  ... and 23 more tools

Sending request to Ollama API: http://localhost:11434/api/chat
```

### 3. LLM Output (runtime/llm/client.py)

After receiving LLM response:

```
================================================================================
LLM RESPONSE
================================================================================
Role: assistant

--- Content ---
I'll help you list the files in the current directory.

--- Tool Calls (1) ---

Tool Call 1:
  ID: call_1
  Function: list_directory
  Arguments: {"path": "."}
================================================================================
```

### 4. Tool Execution (runtime/agent.py)

When a tool is executed:

```
============================================================
EXECUTE TOOL CALLED
============================================================
Tool name: list_directory
Arguments: {
  "path": "."
}

Validating with policy guard...
Policy validation passed

Retrieving tool function for 'list_directory'...
Tool function found: <function list_directory at 0x7f8b9c>

Executing tool 'list_directory' with arguments...

Tool execution successful
Result type: <class 'str'>
Result length: 456 chars
Result preview: Files and directories in '.':
- runtime/
- examples/
- test_debug_logging.py
...
============================================================
```

### 5. Agent Iteration Loop (runtime/agent.py)

Track the agent's progress:

```
################################################################################
NEW TASK STARTED
################################################################################
Prompt: list the files in the current directory
Max iterations: 10
################################################################################

================================================================================
ITERATION 1/10
================================================================================

Calling LLM.generate_response...
  - Prompt: list the files in the current directory
  - Tool schemas: 25
  - Conversation history: 0 messages

Received LLM response:
  - Role: assistant
  - Has content: True
  - Has tool_calls: True

1 tool call(s) to execute:

--- Processing tool call 1/1 ---
Tool ID: call_1
Tool name: list_directory
Arguments: {
  "path": "."
}

Tool executed: list_directory
Result preview: Files and directories in '.':...

================================================================================
ITERATION 2/10
================================================================================

(Shows final answer with no more tool calls)

*** TASK COMPLETED ***
Final response: Here are the files in the current directory:...
Total iterations: 2
Total tool calls: 1
```

## Log Levels

### DEBUG (File Only)

- Detailed RAG retrieval information
- Complete message payloads sent to LLM
- Full tool arguments and results
- Iteration details

### INFO (Console + File)

- Task start/completion
- Tool execution summaries
- Major state changes

### WARNING (Console + File)

- Policy violations
- Infinite loop detection
- Missing tools or arguments

### ERROR (Console + File)

- LLM communication errors
- Tool execution failures
- Unexpected exceptions

## Debugging Specific Issues

### Issue: RAG not working

Look for in logs:

```
*** RAG IS ENABLED ***
Initializing RAG retriever...
Retrieving documents for query: '...'
Retrieved 3 documents from RAG
```

If you see `*** RAG IS DISABLED ***`, check if vectorstore path is set correctly.

### Issue: Wrong tools being called

Check the LLM CHAT REQUEST section:

- Are the right tools being sent?
- Is the system prompt clear?
- Is RAG context confusing the LLM?

Check the LLM RESPONSE section:

- What tool did it choose?
- What arguments did it provide?

### Issue: Tool execution failing

Check the EXECUTE TOOL section:

- Are arguments in the correct format?
- Did policy validation pass?
- What was the actual error?

### Issue: Infinite loops

Look for:

```
*** INFINITE LOOP DETECTED ***
Same tool call repeated 3 times
```

This indicates the LLM is stuck calling the same tool repeatedly.

## Customizing Logging

### Change Log Level

Edit `runtime/main.py`:

```python
# For more verbose console output
console_handler.setLevel(logging.DEBUG)

# For specific modules
logging.getLogger('runtime.llm.client').setLevel(logging.INFO)
```

### Add Custom Logging

In any module:

```python
import logging

logger = logging.getLogger(__name__)
logger.debug("Detailed debug message")
logger.info("Informational message")
logger.warning("Warning message")
logger.error("Error message", exc_info=True)  # Include stack trace
```

## Performance Considerations

Debug logging adds overhead:

- **File I/O**: Writing to log files
- **String formatting**: Creating detailed messages
- **Memory**: Storing large context strings

For production:

1. Set log level to INFO or WARNING
2. Reduce context preview sizes
3. Disable file logging if not needed

## Log Analysis Tips

### Find all tool calls:

```bash
grep "Tool executed:" debug.log
```

### Find RAG retrievals:

```bash
grep "Retrieved.*documents" debug.log
```

### Find errors:

```bash
grep "ERROR\|Error" debug.log
```

### Count iterations per task:

```bash
grep "ITERATION" debug.log | wc -l
```

### See what LLM is receiving:

```bash
grep -A 20 "LLM CHAT REQUEST" debug.log
```

## Troubleshooting

### Log file not created

Check write permissions:

```bash
touch debug.log
chmod 644 debug.log
```

### Too much output

Reduce verbosity:

```python
logging.getLogger('runtime').setLevel(logging.INFO)
```

### Missing log entries

Ensure handlers are configured before importing modules:

```python
setup_logging()  # Call this first
from runtime.agent import Agent  # Then import
```

## Example Output

See `test_debug_logging.py` for a complete example that demonstrates:

1. RAG document retrieval with scores
2. Full LLM request/response cycle
3. Tool execution with results
4. Multi-iteration task completion

Run it with:

```bash
python3 test_debug_logging.py
```

The output shows exactly what the LLM sees and produces at each step, making it easy to debug issues with tool calling, RAG integration, or task execution.
