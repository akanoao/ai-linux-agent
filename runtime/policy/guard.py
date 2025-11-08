"""Safety and policy enforcement for tool execution."""
import os
from pathlib import Path
from typing import List, Set


class PolicyGuard:
    """Enforces safety policies for tool execution."""
    
    # Dangerous paths that require sudo permission
    PROTECTED_PATHS = {
        "/etc",
        "/var",
        "/usr",
        "/bin",
        "/sbin",
        "/boot",
        "/sys",
        "/proc",
        "/root"
    }
    
    # Tools that require sudo permission
    SUDO_TOOLS = {
        "install_pkg",
        "kill_process"
    }
    
    # Dangerous commands that should never be allowed
    BLOCKED_COMMANDS = {
        "rm -rf /",
        "dd if=/dev/zero",
        "mkfs",
        ":(){ :|:& };:",  # Fork bomb
        "chmod -R 777 /",
        "> /dev/sda"
    }
    
    def __init__(self, allow_sudo: bool = False):
        """
        Initialize policy guard.
        
        Args:
            allow_sudo: Whether to allow sudo-requiring operations
        """
        self.allow_sudo = allow_sudo
    
    def is_path_safe(self, path: str) -> bool:
        """
        Check if a file path is safe to access.
        
        Args:
            path: File path to check
            
        Returns:
            True if path is safe, False otherwise
        """
        try:
            abs_path = os.path.abspath(path)
            
            # Check if path is in protected directories
            for protected in self.PROTECTED_PATHS:
                if abs_path.startswith(protected):
                    return self.allow_sudo
            
            return True
        except:
            return False
    
    def is_tool_allowed(self, tool_name: str) -> bool:
        """
        Check if a tool is allowed to execute.
        
        Args:
            tool_name: Name of the tool
            
        Returns:
            True if tool is allowed, False otherwise
        """
        if tool_name in self.SUDO_TOOLS:
            return self.allow_sudo
        return True
    
    def is_command_safe(self, command: str) -> bool:
        """
        Check if a shell command is safe to execute.
        
        Args:
            command: Shell command to check
            
        Returns:
            True if command is safe, False otherwise
        """
        command_lower = command.lower().strip()
        
        # Check against blocked commands
        for blocked in self.BLOCKED_COMMANDS:
            if blocked in command_lower:
                return False
        
        # Block arbitrary bash -c execution
        if "bash -c" in command_lower or "sh -c" in command_lower:
            return False
        
        # Block pipe to bash/sh
        if "| bash" in command_lower or "| sh" in command_lower:
            return False
        
        # Block dangerous redirects
        if "> /dev/" in command_lower:
            return False
        
        return True
    
    def validate_file_operation(self, operation: str, path: str) -> tuple[bool, str]:
        """
        Validate a file operation.
        
        Args:
            operation: Type of operation (read, write, delete)
            path: File path
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        if not self.is_path_safe(path):
            return False, f"Path '{path}' is protected and requires sudo permission"
        
        if operation in ["write", "delete"]:
            # Extra validation for write operations
            if path == "/" or path == "/home":
                return False, "Cannot modify root directories"
        
        return True, ""
    
    def validate_tool_call(self, tool_name: str, arguments: dict) -> tuple[bool, str]:
        """
        Validate a tool call before execution.
        
        Args:
            tool_name: Name of the tool
            arguments: Tool arguments
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        # Check if tool is allowed
        if not self.is_tool_allowed(tool_name):
            return False, f"Tool '{tool_name}' requires sudo permission"
        
        # Validate file paths in arguments
        path_args = ["path", "file_path", "directory", "file"]
        for arg_name in path_args:
            if arg_name in arguments:
                path = arguments[arg_name]
                if not self.is_path_safe(path):
                    return False, f"Path '{path}' is protected and requires sudo permission"
        
        # Validate commands
        if "command" in arguments or "cmd" in arguments:
            cmd = arguments.get("command") or arguments.get("cmd")
            if not self.is_command_safe(cmd):
                return False, f"Command '{cmd}' is not allowed for safety reasons"
        
        return True, ""
    
    def require_confirmation(self, tool_name: str) -> bool:
        """
        Check if a tool requires user confirmation.
        
        Args:
            tool_name: Name of the tool
            
        Returns:
            True if confirmation is required
        """
        # Sudo tools always require confirmation
        if tool_name in self.SUDO_TOOLS:
            return True
        
        # Destructive operations require confirmation
        destructive_tools = {"kill_process", "run_command_readonly"}
        return tool_name in destructive_tools
