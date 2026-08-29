"""Core agent logic and tool execution."""
import json
import logging
from typing import Dict, Any, List, Optional
from .llm.client import LLMClient
from .tools import registry
from .policy.guard import PolicyGuard
from .memory.db import Database

# Import all tools to register them
from .tools import files, system, packages, browser, shell, knowledge, external_llm

# Setup logger
logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)


class Agent:
    """AI Agent that executes tasks using LLM and tools."""
    
    def __init__(
        self,
        llm_client: LLMClient,
        policy_guard: PolicyGuard,
        database: Database,
        disable_file_tools: bool = False
    ):
        """
        Initialize the agent.
        
        Args:
            llm_client: LLM client for generating responses
            policy_guard: Policy guard for safety checks
            database: Database for logging
            disable_file_tools: If True, disable create_file and delete_file tools (use bash commands instead)
        """
        self.llm = llm_client
        self.policy = policy_guard
        self.db = database
        self.disable_file_tools = disable_file_tools
        self._register_tools()
    
    def _register_tools(self):
        """Register all available tools with detailed schemas."""
        # File tools (conditionally register create_file and delete_file)
        if not self.disable_file_tools:
            registry.register(
                files.create_file,
                description="Create a new file with specified content. Use this to write text files, scripts, or configuration files.",
                parameter_descriptions={
                    "path": "Full or relative path where the file should be created (e.g., '/tmp/test.txt', '~/notes.txt')",
                    "content": "Text content to write into the file"
                },
                examples=[
                    {"description": "Create text file: create_file(path='/tmp/test.txt', content='Hello World')"},
                    {"description": "Create script: create_file(path='script.sh', content='#!/bin/bash\\necho test')"}
                ]
            )
        
        registry.register(
            files.read_file,
            description="Read and return the contents of a text file. Use this to view file contents before editing or processing.",
            parameter_descriptions={
                "path": "Full or relative path to the file to read (e.g., '/etc/hosts', '~/config.txt')"
            },
            examples=[
                {"description": "Read config: read_file(path='/etc/hosts')"},
                {"description": "Read user file: read_file(path='~/notes.txt')"}
            ]
        )
        
        registry.register(
            files.search_files,
            description="Search for files matching a glob pattern in a directory. Use this to find files by name or extension.",
            parameter_descriptions={
                "pattern": "Glob pattern to match files (e.g., '*.py' for Python files, 'test_*' for files starting with test_)",
                "directory": "Directory to search in, defaults to current directory (e.g., '/home/user', '/var/log')"
            },
            examples=[
                {"description": "Find Python files: search_files(pattern='*.py', directory='.')"},
                {"description": "Find logs: search_files(pattern='*.log', directory='/var/log')"}
            ]
        )
        
        registry.register(
            files.list_directory,
            description="List all files and directories in a given path. Use this to see what's inside a directory.",
            parameter_descriptions={
                "path": "Directory path to list, defaults to current directory (e.g., '/home/user', '/tmp')"
            },
            examples=[
                {"description": "List home: list_directory(path='/home/user')"},
                {"description": "List current: list_directory(path='.')"}
            ]
        )
        
        if not self.disable_file_tools:
            registry.register(
                files.delete_file,
                description="Delete a file permanently. Use with caution - this cannot be undone.",
                parameter_descriptions={
                    "path": "Full or relative path to the file to delete (e.g., '/tmp/old.txt')"
                },
                examples=[
                    {"description": "Delete temp file: delete_file(path='/tmp/test.txt')"}
                ]
            )
        
        # System tools
        registry.register(
            system.open_app,
            description="Launch a GUI application. Use this to open programs like browsers, text editors, or system utilities.",
            parameter_descriptions={
                "app_name": "Name of the application to open (e.g., 'firefox', 'gedit', 'code')"
            },
            examples=[
                {"description": "Open browser: open_app(app_name='firefox')"},
                {"description": "Open editor: open_app(app_name='gedit')"}
            ]
        )
        
        registry.register(
            system.get_processes,
            description="Get a list of all currently running processes with their PIDs and names.",
            parameter_descriptions={},
            examples=[
                {"description": "List all processes: get_processes()"}
            ]
        )
        
        registry.register(
            system.kill_process,
            description="Terminate a running process by its PID. Use with caution.",
            parameter_descriptions={
                "pid": "Process ID (PID) of the process to kill (e.g., 1234)"
            },
            examples=[
                {"description": "Kill process: kill_process(pid=1234)"}
            ]
        )
        
        registry.register(
            system.get_system_info,
            description="Get detailed system information including OS, kernel, CPU, and memory.",
            parameter_descriptions={},
            examples=[
                {"description": "Get system info: get_system_info()"}
            ]
        )
        
        registry.register(
            system.get_disk_usage,
            description="Get disk space usage information for all mounted filesystems.",
            parameter_descriptions={},
            examples=[
                {"description": "Check disk space: get_disk_usage()"}
            ]
        )
        
        # Package tools
        registry.register(
            packages.install_pkg,
            description="Install a software package using the system package manager (apt/dnf/snap).",
            parameter_descriptions={
                "package_name": "Name of the package to install (e.g., 'vim', 'curl', 'python3-pip')"
            },
            examples=[
                {"description": "Install vim: install_pkg(package_name='vim')"}
            ]
        )
        
        registry.register(
            packages.check_pkg_installed,
            description="Check if a specific package is installed on the system.",
            parameter_descriptions={
                "package_name": "Name of the package to check (e.g., 'git', 'docker')"
            },
            examples=[
                {"description": "Check if git installed: check_pkg_installed(package_name='git')"}
            ]
        )
        
        registry.register(
            packages.search_pkg,
            description="Search for available packages in the package repository.",
            parameter_descriptions={
                "query": "Search term or package name (e.g., 'python', 'editor')"
            },
            examples=[
                {"description": "Search for python: search_pkg(query='python')"}
            ]
        )
        
        registry.register(
            packages.update_pkg_list,
            description="Update the package manager's list of available packages (like 'apt update').",
            parameter_descriptions={},
            examples=[
                {"description": "Update package list: update_pkg_list()"}
            ]
        )
        
        # Browser tools
        registry.register(
            browser.open_url,
            description="Open a URL in the default web browser.",
            parameter_descriptions={
                "url": "Full URL to open (e.g., 'https://google.com', 'https://github.com')"
            },
            examples=[
                {"description": "Open website: open_url(url='https://google.com')"}
            ]
        )
        
        registry.register(
            browser.search_web,
            description="Perform a web search using the default search engine.",
            parameter_descriptions={
                "query": "Search query string (e.g., 'python tutorial', 'linux commands')"
            },
            examples=[
                {"description": "Search web: search_web(query='python tutorial')"}
            ]
        )
        
        # Shell tools
        registry.register(
            shell.run_command_readonly,
            description="Execute a safe read-only shell command that doesn't modify the system. Use for viewing info only.",
            parameter_descriptions={
                "cmd": "Read-only command to execute (e.g., 'ls -la', 'cat file.txt', 'ps aux')",
                "timeout": "Maximum seconds to wait for command (default: 30)"
            },
            examples=[
                {"description": "List files: run_command_readonly(cmd='ls -la /home')"},
                {"description": "View file: run_command_readonly(cmd='cat /etc/hosts')"}
            ]
        )
        
        registry.register(
            shell.get_environment_variable,
            description="Get the value of a system environment variable.",
            parameter_descriptions={
                "var_name": "Name of the environment variable (e.g., 'PATH', 'HOME', 'USER')"
            },
            examples=[
                {"description": "Get PATH: get_environment_variable(var_name='PATH')"}
            ]
        )
        
        registry.register(
            shell.get_current_directory,
            description="Get the current working directory path.",
            parameter_descriptions={},
            examples=[
                {"description": "Get current dir: get_current_directory()"}
            ]
        )
        
        registry.register(
            shell.execute_terminal_command,
            description="Execute ANY Linux terminal command with full control including write operations. Use for: creating directories, moving files, running scripts, system operations. Returns exit code, stdout, and stderr.",
            parameter_descriptions={
                "cmd": "The exact Linux command to execute (e.g., 'mkdir -p /tmp/test', 'cp file.txt backup.txt', 'tar -czf archive.tar.gz /path')",
                "working_dir": "Optional: Directory to run the command in (e.g., '/home/user/project')",
                "timeout": "Optional: Maximum seconds to wait (default: 60)",
                "use_sudo": "Optional: Set to true for privileged operations requiring root (default: false)"
            },
            examples=[
                {"description": "Create directory: execute_terminal_command(cmd='mkdir -p /tmp/mydir')"},
                {"description": "Copy files: execute_terminal_command(cmd='cp source.txt dest.txt')"},
                {"description": "List with details: execute_terminal_command(cmd='ls -lah /home')"}
            ]
        )
        
        # Knowledge base tools
        registry.register(
            knowledge.query_linux_commands,
            description="Search the built-in Linux command knowledge base for usage, options, and examples. Use this when you need to learn how to use a Linux command.",
            parameter_descriptions={
                "query": "Command name or search term (e.g., 'grep', 'tar', 'copy files')",
                "category": "Optional: Filter by category (file_operations, system_info, networking, package_management, text_processing, permissions, compression)"
            },
            examples=[
                {"description": "Learn grep: query_linux_commands(query='grep')"},
                {"description": "Find copy command: query_linux_commands(query='copy files')"}
            ]
        )
        
        registry.register(
            knowledge.list_command_categories,
            description="List all available Linux command categories in the knowledge base.",
            parameter_descriptions={},
            examples=[
                {"description": "List categories: list_command_categories()"}
            ]
        )
        
        registry.register(
            knowledge.get_command_examples,
            description="Get practical usage examples for a specific Linux command.",
            parameter_descriptions={
                "command": "Linux command name (e.g., 'ls', 'grep', 'find')"
            },
            examples=[
                {"description": "Get tar examples: get_command_examples(command='tar')"}
            ]
        )
        
        # External LLM tools
        registry.register(
            external_llm.query_gemini,
            description="Query Google Gemini AI for complex problems requiring advanced reasoning, code generation, or detailed explanations. Automatically filters sensitive data.",
            parameter_descriptions={
                "question": "Question or problem to ask Gemini (e.g., 'How do I optimize a Python script?')",
                "context": "Optional: Additional context for the question",
                "sanitize": "Optional: Enable privacy filtering (default: true)",
                "model": "Optional: Gemini model to use (default: gemini-2.5-flash)"
            },
            examples=[
                {"description": "Ask for help: query_gemini(question='How do I debug memory leaks in Python?')"}
            ]
        )
        
        registry.register(
            external_llm.query_external_llm,
            description="Query external LLM with automatic task-specific formatting and context.",
            parameter_descriptions={
                "question": "Question to ask",
                "task_type": "Optional: Type of task (general, coding, system_admin, troubleshooting, explanation)",
                "include_system_context": "Optional: Include system information (default: false)"
            },
            examples=[
                {"description": "Get coding help: query_external_llm(question='implement binary search', task_type='coding')"}
            ]
        )
        
        registry.register(
            external_llm.test_gemini_connection,
            description="Test if Gemini API is configured and working correctly.",
            parameter_descriptions={},
            examples=[
                {"description": "Test Gemini: test_gemini_connection()"}
            ]
        )
    
    def execute_tool(self, tool_name: str, arguments: Dict[str, Any]) -> str:
        """
        Execute a tool with given arguments.
        
        Args:
            tool_name: Name of the tool to execute
            arguments: Tool arguments
            
        Returns:
            Tool execution result
        """
        logger.debug(f"\n{'='*60}")
        logger.debug(f"EXECUTE TOOL CALLED")
        logger.debug(f"{'='*60}")
        logger.debug(f"Tool name: {tool_name}")
        logger.debug(f"Arguments: {json.dumps(arguments, indent=2)}")
        
        # Validate with policy guard
        logger.debug("\nValidating with policy guard...")
        is_valid, error_msg = self.policy.validate_tool_call(tool_name, arguments)
        if not is_valid:
            logger.warning(f"Policy violation: {error_msg}")
            return f"Policy violation: {error_msg}"
        logger.debug("Policy validation passed")
        
        # Get tool function
        logger.debug(f"\nRetrieving tool function for '{tool_name}'...")
        tool_func = registry.get_tool(tool_name)
        if not tool_func:
            available_tools = registry.list_tools()
            logger.error(f"Tool '{tool_name}' not found. Available: {available_tools[:10]}")
            return (f"Tool '{tool_name}' not found.\n"
                   f"Available tools: {', '.join(available_tools[:10])}...")
        logger.debug(f"Tool function found: {tool_func}")
        
        try:
            # Execute tool
            logger.debug(f"\nExecuting tool '{tool_name}' with arguments...")
            result = tool_func(**arguments)
            logger.debug(f"\nTool execution successful")
            logger.debug(f"Result type: {type(result)}")
            logger.debug(f"Result length: {len(str(result))} chars")
            logger.debug(f"Result preview: {str(result)[:200]}...")
            logger.debug(f"{'='*60}\n")
            return str(result)
        except TypeError as e:
            # Enhanced error message with schema info
            logger.error(f"TypeError during tool execution: {str(e)}")
            schema = registry.get_schema(tool_name)
            if schema:
                expected_params = list(schema.parameters.get("properties", {}).keys())
                required_params = schema.parameters.get("required", [])
                provided_params = list(arguments.keys())
                
                error_details = [
                    f"Invalid arguments for tool '{tool_name}':",
                    f"Error: {str(e)}",
                    f"",
                    f"Expected parameters: {expected_params}",
                    f"Required parameters: {required_params}",
                    f"Provided parameters: {provided_params}",
                    f"",
                    f"Tool description: {schema.description}"
                ]
                
                # Show parameter descriptions
                if schema.parameters.get("properties"):
                    error_details.append("\nParameter details:")
                    for param, details in schema.parameters["properties"].items():
                        error_details.append(f"  - {param}: {details.get('description', 'No description')}")
                
                error_msg = "\n".join(error_details)
                logger.error(error_msg)
                logger.debug(f"{'='*60}\n")
                return error_msg
            else:
                error_msg = f"Invalid arguments for tool '{tool_name}': {str(e)}"
                logger.error(error_msg)
                logger.debug(f"{'='*60}\n")
                return error_msg
        except Exception as e:
            error_msg = f"Error executing tool '{tool_name}': {str(e)}"
            logger.error(error_msg, exc_info=True)
            logger.debug(f"{'='*60}\n")
            return error_msg
    
    def process_task(self, prompt: str, max_iterations: int = 10) -> Dict[str, Any]:
        """
        Process a task using the planner loop.
        
        Args:
            prompt: User prompt
            max_iterations: Maximum number of LLM iterations
            
        Returns:
            Task result with response and execution log
        """
        logger.info(f"\n{'#'*80}")
        logger.info(f"NEW TASK STARTED")
        logger.info(f"{'#'*80}")
        logger.info(f"Prompt: {prompt}")
        logger.info(f"Max iterations: {max_iterations}")
        logger.info(f"{'#'*80}\n")
        
        # Create task in database
        task_id = self.db.create_task(prompt)
        logger.debug(f"Created task in database with ID: {task_id}")
        
        # Initialize conversation
        messages = []
        tool_schemas = registry.get_all_schemas()
        logger.debug(f"Loaded {len(tool_schemas)} tool schemas")
        
        execution_log = []
        iteration = 0
        last_tool_calls = []  # Track recent tool calls to detect loops
        
        try:
            while iteration < max_iterations:
                iteration += 1
                logger.info(f"\n{'='*80}")
                logger.info(f"ITERATION {iteration}/{max_iterations}")
                logger.info(f"{'='*80}")
                
                # Get LLM response
                logger.debug(f"Calling LLM.generate_response...")
                logger.debug(f"  - Prompt: {prompt if iteration == 1 else '(using conversation history)'}")
                logger.debug(f"  - Tool schemas: {len(tool_schemas)}")
                logger.debug(f"  - Conversation history: {len(messages)} messages")
                
                response = self.llm.generate_response(
                    prompt if iteration == 1 else "",
                    tools=tool_schemas,
                    conversation_history=messages if iteration > 1 else None
                )
                
                logger.debug(f"\nReceived LLM response:")
                logger.debug(f"  - Role: {response.get('role')}")
                logger.debug(f"  - Has content: {bool(response.get('content'))}")
                logger.debug(f"  - Has tool_calls: {bool(response.get('tool_calls'))}")
                
                # Add assistant message to history
                messages.append(response)
                
                # Check if there are tool calls
                tool_calls = response.get("tool_calls", [])
                
                if not tool_calls:
                    # No more tool calls, we have the final answer
                    final_response = response.get("content", "Task completed")
                    logger.info(f"\n*** TASK COMPLETED ***")
                    logger.info(f"Final response: {final_response[:200]}...")
                    logger.info(f"Total iterations: {iteration}")
                    logger.info(f"Total tool calls: {len(execution_log)}")
                    
                    self.db.update_task(task_id, final_response, "completed")
                    
                    return {
                        "success": True,
                        "response": final_response,
                        "execution_log": execution_log,
                        "iterations": iteration
                    }
                
                logger.debug(f"\n{len(tool_calls)} tool call(s) to execute:")
                
                # Detect infinite loops - same tool called 3+ times in a row
                current_call_signature = str(tool_calls)
                last_tool_calls.append(current_call_signature)
                if len(last_tool_calls) > 3:
                    last_tool_calls.pop(0)
                
                if len(last_tool_calls) >= 3 and len(set(last_tool_calls)) == 1:
                    # Same tool call repeated 3 times - likely stuck
                    logger.warning(f"\n*** INFINITE LOOP DETECTED ***")
                    logger.warning(f"Same tool call repeated {len(last_tool_calls)} times")
                    loop_response = (
                        f"Detected infinite loop: Same tool call repeated {len(last_tool_calls)} times.\n"
                        f"Tool: {tool_calls[0].get('function', {}).get('name', 'unknown')}\n"
                        f"The LLM appears to be stuck. Try a different approach or simplify the task."
                    )
                    self.db.update_task(task_id, loop_response, "incomplete")
                    return {
                        "success": False,
                        "response": loop_response,
                        "execution_log": execution_log,
                        "iterations": iteration
                    }
                
                # Execute each tool call
                for i, tool_call in enumerate(tool_calls):
                    logger.debug(f"\n--- Processing tool call {i+1}/{len(tool_calls)} ---")
                    
                    tool_id = tool_call.get("id", f"call_{iteration}")
                    function = tool_call.get("function", {})
                    tool_name = function.get("name")
                    
                    logger.debug(f"Tool ID: {tool_id}")
                    logger.debug(f"Tool name: {tool_name}")
                    
                    # Get arguments - handle both string and dict formats
                    args_data = function.get("arguments", "{}")
                    if isinstance(args_data, str):
                        try:
                            arguments = json.loads(args_data)
                            logger.debug(f"Parsed arguments from JSON string")
                        except json.JSONDecodeError:
                            logger.warning(f"Failed to parse arguments JSON, using empty dict")
                            arguments = {}
                    elif isinstance(args_data, dict):
                        arguments = args_data
                        logger.debug(f"Arguments already in dict format")
                    else:
                        logger.warning(f"Unexpected arguments type: {type(args_data)}")
                        arguments = {}
                    
                    logger.debug(f"Arguments: {json.dumps(arguments, indent=2)}")
                    
                    # Log tool call
                    call_id = self.db.log_tool_call(task_id, tool_name, arguments)
                    logger.debug(f"Logged tool call to database with ID: {call_id}")
                    
                    # Execute tool
                    result = self.execute_tool(tool_name, arguments)
                    
                    # Update tool call in database
                    self.db.update_tool_call(call_id, result, "completed")
                    
                    # Add to execution log
                    execution_log.append({
                        "tool": tool_name,
                        "arguments": arguments,
                        "result": result
                    })
                    
                    logger.info(f"\nTool executed: {tool_name}")
                    logger.info(f"Result preview: {result[:150]}...")
                    
                    # Add tool result to conversation
                    messages.append({
                        "role": "tool",
                        "content": result,
                        "tool_call_id": tool_id
                    })
            
            # Max iterations reached - provide helpful summary
            logger.warning(f"\n*** MAX ITERATIONS REACHED ***")
            logger.warning(f"Task incomplete after {max_iterations} iterations")
            
            summary_parts = [
                f"Task incomplete: Maximum iterations ({max_iterations}) reached.",
                f"\nCompleted {len(execution_log)} tool calls:",
            ]
            
            # Show what was accomplished
            for i, call in enumerate(execution_log[-5:], 1):  # Last 5 calls
                summary_parts.append(f"  {i}. {call['tool']}: {call['result'][:100]}...")
            
            summary_parts.append(f"\nThe task may be too complex or the LLM is stuck in a loop.")
            summary_parts.append(f"Try: 1) Simplify the request, 2) Break into smaller tasks, 3) Use a larger model")
            
            final_response = "\n".join(summary_parts)
            logger.info(final_response)
            
            self.db.update_task(task_id, final_response, "incomplete")
            
            return {
                "success": False,
                "response": final_response,
                "execution_log": execution_log,
                "iterations": iteration
            }
        
        except Exception as e:
            logger.error(f"\n*** ERROR PROCESSING TASK ***", exc_info=True)
            error_msg = f"Error processing task: {str(e)}"
            self.db.update_task(task_id, error_msg, "error")
            self.db.log("error", error_msg, {"task_id": task_id})
            
            return {
                "success": False,
                "response": error_msg,
                "execution_log": execution_log,
                "iterations": iteration
            }
