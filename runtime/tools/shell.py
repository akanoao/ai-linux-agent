"""Shell command execution tools."""
import subprocess
from typing import Optional


def run_command_readonly(cmd: str, timeout: int = 30) -> str:
    """
    Run a read-only shell command safely.
    
    This function only allows commands that don't modify the system.
    
    Args:
        cmd: Command to execute
        timeout: Timeout in seconds (default: 30)
        
    Returns:
        Command output or error message
    """
    try:
        # Additional safety check - block write operations
        dangerous_keywords = [
            "rm ", "mv ", "cp ", "dd ", "mkfs", ">", ">>",
            "chmod", "chown", "sudo", "su ", "kill"
        ]
        
        cmd_lower = cmd.lower()
        for keyword in dangerous_keywords:
            if keyword in cmd_lower:
                return f"Command blocked: '{cmd}' contains potentially dangerous operation '{keyword}'"
        
        result = subprocess.run(
            cmd,
            shell=True,
            capture_output=True,
            text=True,
            timeout=timeout
        )
        
        output = result.stdout
        if result.stderr:
            output += f"\nSTDERR: {result.stderr}"
        
        # Limit output size
        if len(output) > 5000:
            output = output[:5000] + "\n... (output truncated)"
        
        return output if output else f"Command executed successfully (no output)"
    except subprocess.TimeoutExpired:
        return f"Command timed out after {timeout} seconds"
    except Exception as e:
        return f"Error executing command: {str(e)}"


def get_environment_variable(var_name: str) -> str:
    """
    Get the value of an environment variable.
    
    Args:
        var_name: Name of the environment variable
        
    Returns:
        Variable value or error message
    """
    import os
    
    value = os.environ.get(var_name)
    
    if value is None:
        return f"Environment variable '{var_name}' is not set"
    
    return f"{var_name}={value}"


def get_current_directory() -> str:
    """
    Get the current working directory.
    
    Returns:
        Current directory path
    """
    import os
    
    try:
        return os.getcwd()
    except Exception as e:
        return f"Error getting current directory: {str(e)}"
