"""Core agent logic and tool execution."""
import json
from typing import Dict, Any, List, Optional
from .llm.client import LLMClient
from .tools import registry
from .policy.guard import PolicyGuard
from .memory.db import Database

# Import all tools to register them
from .tools import files, system, packages, browser, shell


class Agent:
    """AI Agent that executes tasks using LLM and tools."""
    
    def __init__(
        self,
        llm_client: LLMClient,
        policy_guard: PolicyGuard,
        database: Database
    ):
        """
        Initialize the agent.
        
        Args:
            llm_client: LLM client for generating responses
            policy_guard: Policy guard for safety checks
            database: Database for logging
        """
        self.llm = llm_client
        self.policy = policy_guard
        self.db = database
        self._register_tools()
    
    def _register_tools(self):
        """Register all available tools."""
        # File tools
        registry.register(files.create_file, "Create a new file with specified content")
        registry.register(files.read_file, "Read the contents of a file")
        registry.register(files.search_files, "Search for files matching a pattern")
        registry.register(files.list_directory, "List contents of a directory")
        registry.register(files.delete_file, "Delete a file")
        
        # System tools
        registry.register(system.open_app, "Open an application")
        registry.register(system.get_processes, "Get list of running processes")
        registry.register(system.kill_process, "Kill a process by PID")
        registry.register(system.get_system_info, "Get system information")
        registry.register(system.get_disk_usage, "Get disk usage information")
        
        # Package tools
        registry.register(packages.install_pkg, "Install a package")
        registry.register(packages.check_pkg_installed, "Check if a package is installed")
        registry.register(packages.search_pkg, "Search for packages")
        registry.register(packages.update_pkg_list, "Update package list")
        
        # Browser tools
        registry.register(browser.open_url, "Open a URL in web browser")
        registry.register(browser.search_web, "Perform a web search")
        
        # Shell tools
        registry.register(shell.run_command_readonly, "Run a read-only shell command")
        registry.register(shell.get_environment_variable, "Get environment variable value")
        registry.register(shell.get_current_directory, "Get current working directory")
    
    def execute_tool(self, tool_name: str, arguments: Dict[str, Any]) -> str:
        """
        Execute a tool with given arguments.
        
        Args:
            tool_name: Name of the tool to execute
            arguments: Tool arguments
            
        Returns:
            Tool execution result
        """
        # Validate with policy guard
        is_valid, error_msg = self.policy.validate_tool_call(tool_name, arguments)
        if not is_valid:
            return f"Policy violation: {error_msg}"
        
        # Get tool function
        tool_func = registry.get_tool(tool_name)
        if not tool_func:
            return f"Tool '{tool_name}' not found"
        
        try:
            # Execute tool
            result = tool_func(**arguments)
            return str(result)
        except TypeError as e:
            return f"Invalid arguments for tool '{tool_name}': {str(e)}"
        except Exception as e:
            return f"Error executing tool '{tool_name}': {str(e)}"
    
    def process_task(self, prompt: str, max_iterations: int = 10) -> Dict[str, Any]:
        """
        Process a task using the planner loop.
        
        Args:
            prompt: User prompt
            max_iterations: Maximum number of LLM iterations
            
        Returns:
            Task result with response and execution log
        """
        # Create task in database
        task_id = self.db.create_task(prompt)
        
        # Initialize conversation
        messages = []
        tool_schemas = registry.get_all_schemas()
        
        execution_log = []
        iteration = 0
        
        try:
            while iteration < max_iterations:
                iteration += 1
                
                # Get LLM response
                response = self.llm.generate_response(
                    prompt if iteration == 1 else "",
                    tools=tool_schemas,
                    conversation_history=messages if iteration > 1 else None
                )
                
                # Add assistant message to history
                messages.append(response)
                
                # Check if there are tool calls
                tool_calls = response.get("tool_calls", [])
                
                if not tool_calls:
                    # No more tool calls, we have the final answer
                    final_response = response.get("content", "Task completed")
                    self.db.update_task(task_id, final_response, "completed")
                    
                    return {
                        "success": True,
                        "response": final_response,
                        "execution_log": execution_log,
                        "iterations": iteration
                    }
                
                # Execute each tool call
                for tool_call in tool_calls:
                    tool_id = tool_call.get("id", f"call_{iteration}")
                    function = tool_call.get("function", {})
                    tool_name = function.get("name")
                    
                    # Get arguments - handle both string and dict formats
                    args_data = function.get("arguments", "{}")
                    if isinstance(args_data, str):
                        try:
                            arguments = json.loads(args_data)
                        except json.JSONDecodeError:
                            arguments = {}
                    elif isinstance(args_data, dict):
                        arguments = args_data
                    else:
                        arguments = {}
                    
                    # Log tool call
                    call_id = self.db.log_tool_call(task_id, tool_name, arguments)
                    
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
                    
                    # Add tool result to conversation
                    messages.append({
                        "role": "tool",
                        "content": result,
                        "tool_call_id": tool_id
                    })
            
            # Max iterations reached
            final_response = "Task incomplete: Maximum iterations reached"
            self.db.update_task(task_id, final_response, "incomplete")
            
            return {
                "success": False,
                "response": final_response,
                "execution_log": execution_log,
                "iterations": iteration
            }
        
        except Exception as e:
            error_msg = f"Error processing task: {str(e)}"
            self.db.update_task(task_id, error_msg, "error")
            self.db.log("error", error_msg, {"task_id": task_id})
            
            return {
                "success": False,
                "response": error_msg,
                "execution_log": execution_log,
                "iterations": iteration
            }
