"""System operation tools."""
import subprocess
import os
import signal
from typing import Optional


def open_app(app_name: str, file: str = "") -> str:
    """
    Open an application, optionally with a file.
    
    Args:
        app_name: Name of the application to open
        file: Optional file to open with the application
        
    Returns:
        Success message or error
    """
    try:
        cmd = [app_name]
        if file:
            cmd.append(file)
        
        # Start the process in the background
        process = subprocess.Popen(
            cmd,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            start_new_session=True
        )
        
        return f"Opened {app_name}" + (f" with {file}" if file else "")
    except FileNotFoundError:
        return f"Application not found: {app_name}"
    except Exception as e:
        return f"Error opening application: {str(e)}"


def get_processes() -> str:
    """
    Get list of running processes.
    
    Returns:
        List of processes or error message
    """
    try:
        result = subprocess.run(
            ["ps", "aux"],
            capture_output=True,
            text=True,
            timeout=5
        )
        
        if result.returncode != 0:
            return f"Error getting processes: {result.stderr}"
        
        # Parse and format output
        lines = result.stdout.strip().split('\n')
        
        # Limit output
        if len(lines) > 30:
            lines = lines[:30]
            return "\n".join(lines) + "\n... (truncated, showing first 30 processes)"
        
        return "\n".join(lines)
    except Exception as e:
        return f"Error getting processes: {str(e)}"


def kill_process(pid: int) -> str:
    """
    Kill a process by PID.
    
    Args:
        pid: Process ID to kill
        
    Returns:
        Success message or error
    """
    try:
        # Check if process exists
        try:
            os.kill(pid, 0)
        except OSError:
            return f"Process {pid} does not exist"
        
        # Try graceful termination first
        os.kill(pid, signal.SIGTERM)
        
        return f"Sent termination signal to process {pid}"
    except PermissionError:
        return f"Permission denied: Cannot kill process {pid} (may require sudo)"
    except Exception as e:
        return f"Error killing process: {str(e)}"


def get_system_info() -> str:
    """
    Get basic system information.
    
    Returns:
        System information or error message
    """
    try:
        info = []
        
        # OS info
        try:
            with open('/etc/os-release', 'r') as f:
                for line in f:
                    if line.startswith('PRETTY_NAME='):
                        os_name = line.split('=')[1].strip().strip('"')
                        info.append(f"OS: {os_name}")
                        break
        except:
            info.append("OS: Unknown")
        
        # Kernel version
        try:
            result = subprocess.run(
                ["uname", "-r"],
                capture_output=True,
                text=True,
                timeout=2
            )
            if result.returncode == 0:
                info.append(f"Kernel: {result.stdout.strip()}")
        except:
            pass
        
        # Hostname
        try:
            result = subprocess.run(
                ["hostname"],
                capture_output=True,
                text=True,
                timeout=2
            )
            if result.returncode == 0:
                info.append(f"Hostname: {result.stdout.strip()}")
        except:
            pass
        
        # Uptime
        try:
            result = subprocess.run(
                ["uptime", "-p"],
                capture_output=True,
                text=True,
                timeout=2
            )
            if result.returncode == 0:
                info.append(f"Uptime: {result.stdout.strip()}")
        except:
            pass
        
        return "\n".join(info) if info else "Could not retrieve system information"
    except Exception as e:
        return f"Error getting system info: {str(e)}"


def get_disk_usage(path: str = "/") -> str:
    """
    Get disk usage information for a path.
    
    Args:
        path: Path to check disk usage for
        
    Returns:
        Disk usage information or error message
    """
    try:
        result = subprocess.run(
            ["df", "-h", path],
            capture_output=True,
            text=True,
            timeout=5
        )
        
        if result.returncode != 0:
            return f"Error getting disk usage: {result.stderr}"
        
        return result.stdout.strip()
    except Exception as e:
        return f"Error getting disk usage: {str(e)}"
