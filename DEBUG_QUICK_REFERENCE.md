# Quick Reference: Debug Logging

## Files Modified

| File                       | Purpose                 | Key Changes                                  |
| -------------------------- | ----------------------- | -------------------------------------------- |
| `runtime/llm/client.py`    | LLM interaction logging | Logs messages, tools, RAG context, responses |
| `runtime/rag/retriever.py` | RAG retrieval logging   | Logs queries, retrieved docs, scores         |
| `runtime/agent.py`         | Agent execution logging | Logs iterations, tool calls, results         |
| `runtime/main.py`          | Logging setup           | Configures handlers, formatters, levels      |

## Files Created

| File                        | Purpose                            |
| --------------------------- | ---------------------------------- |
| `test_debug_logging.py`     | Test script with full debug output |
| `DEBUG_LOGGING.md`          | Complete documentation             |
| `IMPLEMENTATION_SUMMARY.md` | Summary of changes                 |
| `DEBUG_FLOW_DIAGRAM.py`     | Visual flow diagram                |
| `DEBUG_QUICK_REFERENCE.md`  | This file                          |

## Key Log Messages

### RAG

- `*** RAG IS ENABLED ***` - RAG is active
- `*** RAG IS DISABLED ***` - RAG is not active
- `Retrieved X documents from RAG` - Documents found
- `RAG RETRIEVE CALLED` - Starting retrieval

### LLM

- `LLM CHAT REQUEST` - Sending to Ollama
- `LLM RESPONSE` - Received from Ollama
- `GENERATE_RESPONSE CALLED` - Building request

### Agent

- `NEW TASK STARTED` - Task begins
- `ITERATION X/Y` - Loop iteration
- `EXECUTE TOOL CALLED` - Tool execution
- `Tool executed: X` - Tool completed
- `*** TASK COMPLETED ***` - Success
- `*** INFINITE LOOP DETECTED ***` - Stuck
- `*** MAX ITERATIONS REACHED ***` - Incomplete

## Quick Commands

```bash
# Start server with debug logging
python3 -m runtime.main
# Logs to: debug.log

# Run test script
python3 test_debug_logging.py
# Logs to: test_debug.log

# Watch logs in real-time
tail -f debug.log

# See all tool executions
grep "Tool executed:" debug.log

# See RAG activity
grep "RAG\|Retrieved" debug.log

# See LLM inputs
grep -A 30 "LLM CHAT REQUEST" debug.log

# See LLM outputs
grep -A 20 "LLM RESPONSE" debug.log

# Find errors
grep "ERROR" debug.log

# Count iterations
grep "ITERATION" debug.log | wc -l
```

## What You'll See

### When RAG is Working

```
*** RAG IS ENABLED ***
Retrieving documents for query: 'list files'
Retrieved 3 documents from RAG

--- Document 1 ---
Content length: 245 chars
Metadata: {'source': 'ls.txt'}
Preview: The ls command lists...

Enhanced system prompt with RAG context (new length: 2345 chars)
```

### When LLM Gets Context

```
--- Message 1 (system) ---
You are an AI assistant...
RELEVANT CONTEXT FROM KNOWLEDGE BASE:
[Document 1]
The ls command lists directory contents...
```

### When Tool is Called

```
Tool Call 1:
  ID: call_1
  Function: list_directory
  Arguments: {"path": "."}
```

### When Tool Executes

```
EXECUTE TOOL CALLED
Tool name: list_directory
Arguments: {"path": "."}
Policy validation passed
Tool execution successful
Result: Files and directories in '.'...
```

## Log Levels

| Level   | Where          | What                      |
| ------- | -------------- | ------------------------- |
| DEBUG   | File only      | Everything - full details |
| INFO    | Console + File | Important events          |
| WARNING | Console + File | Issues, loops             |
| ERROR   | Console + File | Failures                  |

## Typical Flow

1. **Task starts** → `NEW TASK STARTED`
2. **Iteration begins** → `ITERATION 1/10`
3. **Check RAG** → `RAG IS ENABLED` or `RAG IS DISABLED`
4. **RAG retrieves** → `Retrieved 3 documents`
5. **Build request** → `LLM CHAT REQUEST` with full context
6. **LLM responds** → `LLM RESPONSE` with tool calls
7. **Execute tool** → `EXECUTE TOOL CALLED`
8. **Tool completes** → `Tool executed: list_directory`
9. **Next iteration** → `ITERATION 2/10`
10. **Final answer** → `TASK COMPLETED`

## Debugging Scenarios

### "RAG not working"

Look for: `RAG IS DISABLED` or missing `Retrieved X documents`

### "Wrong tool called"

Check: `LLM RESPONSE` section for tool_calls

### "Tool failing"

Check: `EXECUTE TOOL CALLED` section for errors

### "Stuck in loop"

Look for: `INFINITE LOOP DETECTED`

### "Taking too long"

Count: `ITERATION` occurrences, check for max iterations

## Performance Impact

Debug logging adds:

- ~5-10% overhead from logging calls
- ~1-5 MB/hour disk usage
- Negligible memory impact

For production:

- Set level to INFO or WARNING
- Disable file logging
- Reduce preview sizes in code

## Testing

```bash
# Quick test
python3 test_debug_logging.py

# Check if it works
grep "TASK COMPLETED" test_debug.log

# Count tool calls
grep "Tool executed" test_debug.log | wc -l
```

## Customization

Edit `runtime/main.py` to change:

- Log levels: `console_handler.setLevel(logging.WARNING)`
- Log file: `log_file = Path("custom.log")`
- Formatters: Modify `detailed_formatter` pattern

Add to any module:

```python
import logging
logger = logging.getLogger(__name__)
logger.debug("Your message here")
```
