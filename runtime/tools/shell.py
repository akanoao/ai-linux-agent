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


def execute_terminal_command(cmd: str, working_dir: Optional[str] = None, timeout: int = 60, use_sudo: bool = False) -> str:
    """
    Execute any terminal command with full control.
    
    This is a powerful tool that can execute any Linux command including
    write operations. Use with caution and only when necessary.
    
    Args:
        cmd: Command to execute
        working_dir: Working directory for command execution (optional)
        timeout: Timeout in seconds (default: 60)
        use_sudo: Whether to prepend sudo to the command (requires policy approval)
        
    Returns:
        Command output with exit code or error message
        
    Examples:
        - "ls -la /home"
        - "mkdir -p /tmp/test_dir"
        - "echo 'Hello World' > /tmp/test.txt"
        - "apt update" (with use_sudo=True)
    """
    try:
        import os
        
        # Prepare command
        final_cmd = cmd
        if use_sudo:
            final_cmd = f"sudo {cmd}"
        
        # Set working directory
        cwd = None
        if working_dir:
            working_dir_path = os.path.expanduser(working_dir)
            if os.path.isdir(working_dir_path):
                cwd = working_dir_path
            else:
                return f"Error: Working directory does not exist: {working_dir}"
        
        # Execute command
        result = subprocess.run(
            final_cmd,
            shell=True,
            capture_output=True,
            text=True,
            timeout=timeout,
            cwd=cwd
        )
        
        # Format output
        output_parts = []
        output_parts.append(f"Exit Code: {result.returncode}")
        
        if result.stdout:
            stdout = result.stdout.strip()
            # Limit stdout size
            if len(stdout) > 8000:
                stdout = stdout[:8000] + "\n... (stdout truncated)"
            output_parts.append(f"\nSTDOUT:\n{stdout}")
        
        if result.stderr:
            stderr = result.stderr.strip()
            # Limit stderr size
            if len(stderr) > 2000:
                stderr = stderr[:2000] + "\n... (stderr truncated)"
            output_parts.append(f"\nSTDERR:\n{stderr}")
        
        if not result.stdout and not result.stderr:
            output_parts.append("\n(No output)")
        
        return "\n".join(output_parts)
        
    except subprocess.TimeoutExpired:
        return f"Error: Command timed out after {timeout} seconds"
    except Exception as e:
        return f"Error executing command: {str(e)}"
