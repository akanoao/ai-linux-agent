"""Package management tools."""
import subprocess
import shutil
from typing import Optional


def detect_package_manager() -> Optional[str]:
    """
    Detect the system's package manager.
    
    Returns:
        Package manager name (apt, dnf, pacman) or None
    """
    if shutil.which("apt"):
        return "apt"
    elif shutil.which("dnf"):
        return "dnf"
    elif shutil.which("pacman"):
        return "pacman"
    elif shutil.which("yum"):
        return "yum"
    return None


def install_pkg(name: str) -> str:
    """
    Install a package using the system's package manager.
    
    Args:
        name: Name of the package to install
        
    Returns:
        Success message or error
    """
    pkg_manager = detect_package_manager()
    
    if not pkg_manager:
        return "No supported package manager found (apt, dnf, pacman, yum)"
    
    try:
        if pkg_manager == "apt":
            cmd = ["sudo", "apt", "install", "-y", name]
        elif pkg_manager == "dnf":
            cmd = ["sudo", "dnf", "install", "-y", name]
        elif pkg_manager == "pacman":
            cmd = ["sudo", "pacman", "-S", "--noconfirm", name]
        elif pkg_manager == "yum":
            cmd = ["sudo", "yum", "install", "-y", name]
        else:
            return f"Unsupported package manager: {pkg_manager}"
        
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=300  # 5 minutes timeout
        )
        
        if result.returncode == 0:
            return f"Package '{name}' installed successfully"
        else:
            return f"Error installing package: {result.stderr}"
    except subprocess.TimeoutExpired:
        return f"Installation timed out for package '{name}'"
    except Exception as e:
        return f"Error installing package: {str(e)}"


def check_pkg_installed(name: str) -> str:
    """
    Check if a package is installed.
    
    Args:
        name: Name of the package to check
        
    Returns:
        Installation status message
    """
    pkg_manager = detect_package_manager()
    
    if not pkg_manager:
        return "No supported package manager found"
    
    try:
        if pkg_manager == "apt":
            cmd = ["dpkg", "-l", name]
        elif pkg_manager in ["dnf", "yum"]:
            cmd = ["rpm", "-q", name]
        elif pkg_manager == "pacman":
            cmd = ["pacman", "-Q", name]
        else:
            return f"Unsupported package manager: {pkg_manager}"
        
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=10
        )
        
        if result.returncode == 0:
            return f"Package '{name}' is installed"
        else:
            return f"Package '{name}' is not installed"
    except Exception as e:
        return f"Error checking package: {str(e)}"


def search_pkg(query: str) -> str:
    """
    Search for packages matching a query.
    
    Args:
        query: Search query
        
    Returns:
        List of matching packages or error message
    """
    pkg_manager = detect_package_manager()
    
    if not pkg_manager:
        return "No supported package manager found"
    
    try:
        if pkg_manager == "apt":
            cmd = ["apt", "search", query]
        elif pkg_manager == "dnf":
            cmd = ["dnf", "search", query]
        elif pkg_manager == "pacman":
            cmd = ["pacman", "-Ss", query]
        elif pkg_manager == "yum":
            cmd = ["yum", "search", query]
        else:
            return f"Unsupported package manager: {pkg_manager}"
        
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=30
        )
        
        if result.returncode == 0:
            output = result.stdout.strip()
            
            # Limit output
            lines = output.split('\n')
            if len(lines) > 20:
                lines = lines[:20]
                output = "\n".join(lines) + "\n... (truncated, showing first 20 results)"
            
            return output
        else:
            return f"Error searching packages: {result.stderr}"
    except Exception as e:
        return f"Error searching packages: {str(e)}"


def update_pkg_list() -> str:
    """
    Update the package manager's package list.
    
    Returns:
        Success message or error
    """
    pkg_manager = detect_package_manager()
    
    if not pkg_manager:
        return "No supported package manager found"
    
    try:
        if pkg_manager == "apt":
            cmd = ["sudo", "apt", "update"]
        elif pkg_manager == "dnf":
            cmd = ["sudo", "dnf", "check-update"]
        elif pkg_manager == "pacman":
            cmd = ["sudo", "pacman", "-Sy"]
        elif pkg_manager == "yum":
            cmd = ["sudo", "yum", "check-update"]
        else:
            return f"Unsupported package manager: {pkg_manager}"
        
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=120
        )
        
        return f"Package list updated successfully"
    except Exception as e:
        return f"Error updating package list: {str(e)}"
