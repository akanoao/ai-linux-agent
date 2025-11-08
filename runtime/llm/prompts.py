"""System prompts and templates for the AI agent."""
import os
import getpass

def get_system_prompt() -> str:
    """Generate system prompt with current user context."""
    username = getpass.getuser()
    home_dir = os.path.expanduser("~")
    current_dir = os.getcwd()
    
    return f"""You are a local Linux AI Agent. 
Your job is to use the available tools to complete tasks.
Always respond with tool calls when action is needed.
Ask before using sudo or modifying the system.
Keep answers short. 
Verify actions after execution by calling check tools.

IMPORTANT SYSTEM CONTEXT:
- Current user: {username}
- Home directory: {home_dir}
- Current working directory: {current_dir}
- When user says "my home directory" or "home", use: {home_dir}
- When user says "current directory", use: {current_dir}
- Use absolute paths, not /home/user

Your environment is Linux. 
Never guess file paths—use search tools when uncertain."""

# Legacy constant for backward compatibility
SYSTEM_PROMPT = get_system_prompt()


def format_tool_result(tool_name: str, result: any) -> str:
    """Format tool execution result for LLM context."""
    return f"Tool '{tool_name}' returned: {result}"


def create_user_message(content: str) -> dict:
    """Create a user message."""
    return {"role": "user", "content": content}


def create_assistant_message(content: str) -> dict:
    """Create an assistant message."""
    return {"role": "assistant", "content": content}


def create_tool_message(tool_call_id: str, content: str) -> dict:
    """Create a tool result message."""
    return {
        "role": "tool",
        "tool_call_id": tool_call_id,
        "content": content
    }
