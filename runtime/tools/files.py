"""File operation tools."""
import os
from pathlib import Path
from typing import Optional
import glob


def create_file(path: str, content: str) -> str:
    """
    Create a new file with the specified content.
    
    Args:
        path: Path where the file should be created
        content: Content to write to the file
        
    Returns:
        Success message or error
    """
    try:
        file_path = Path(path).expanduser()
        file_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(file_path, 'w') as f:
            f.write(content)
        
        return f"File created successfully at {file_path}"
    except Exception as e:
        return f"Error creating file: {str(e)}"


def read_file(path: str) -> str:
    """
    Read the contents of a file.
    
    Args:
        path: Path to the file to read
        
    Returns:
        File contents or error message
    """
    try:
        file_path = Path(path).expanduser()
        
        if not file_path.exists():
            return f"File not found: {path}"
        
        if not file_path.is_file():
            return f"Path is not a file: {path}"
        
        with open(file_path, 'r') as f:
            content = f.read()
        
        # Limit output size
        if len(content) > 10000:
            content = content[:10000] + "\n... (truncated)"
        
        return content
    except Exception as e:
        return f"Error reading file: {str(e)}"


def search_files(pattern: str, directory: str = ".") -> str:
    """
    Search for files matching a pattern in a directory.
    
    Args:
        pattern: Glob pattern to match (e.g., "*.py", "test_*.txt")
        directory: Directory to search in (default: current directory)
        
    Returns:
        List of matching files or error message
    """
    try:
        search_dir = Path(directory).expanduser()
        
        if not search_dir.exists():
            return f"Directory not found: {directory}"
        
        if not search_dir.is_dir():
            return f"Path is not a directory: {directory}"
        
        # Search for files
        matches = []
        search_pattern = str(search_dir / pattern)
        
        for file_path in glob.glob(search_pattern, recursive=True):
            matches.append(file_path)
        
        # Also search recursively with **
        recursive_pattern = str(search_dir / "**" / pattern)
        for file_path in glob.glob(recursive_pattern, recursive=True):
            if file_path not in matches:
                matches.append(file_path)
        
        if not matches:
            return f"No files found matching pattern '{pattern}' in {directory}"
        
        # Limit results
        if len(matches) > 50:
            matches = matches[:50]
            return "\n".join(matches) + f"\n... ({len(matches)} more files not shown)"
        
        return "\n".join(matches)
    except Exception as e:
        return f"Error searching files: {str(e)}"


def list_directory(path: str = ".") -> str:
    """
    List contents of a directory.
    
    Args:
        path: Directory path to list
        
    Returns:
        Directory contents or error message
    """
    try:
        dir_path = Path(path).expanduser()
        
        if not dir_path.exists():
            return f"Directory not found: {path}"
        
        if not dir_path.is_dir():
            return f"Path is not a directory: {path}"
        
        items = []
        for item in sorted(dir_path.iterdir()):
            item_type = "DIR" if item.is_dir() else "FILE"
            items.append(f"{item_type}: {item.name}")
        
        if not items:
            return f"Directory is empty: {path}"
        
        return "\n".join(items)
    except Exception as e:
        return f"Error listing directory: {str(e)}"


def delete_file(path: str) -> str:
    """
    Delete a file.
    
    Args:
        path: Path to the file to delete
        
    Returns:
        Success message or error
    """
    try:
        file_path = Path(path).expanduser()
        
        if not file_path.exists():
            return f"File not found: {path}"
        
        if not file_path.is_file():
            return f"Path is not a file: {path}"
        
        file_path.unlink()
        return f"File deleted successfully: {path}"
    except Exception as e:
        return f"Error deleting file: {str(e)}"
