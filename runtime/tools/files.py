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
        
        # Search for files using a set to avoid duplicates
        matches_set = set()
        
        # Search in current directory level
        search_pattern = str(search_dir / pattern)
        for file_path in glob.glob(search_pattern, recursive=False):
            matches_set.add(file_path)
        
        # Also search recursively with **
        recursive_pattern = str(search_dir / "**" / pattern)
        for file_path in glob.glob(recursive_pattern, recursive=True):
            matches_set.add(file_path)
        
        if not matches_set:
            return f"No files found matching pattern '{pattern}' in {directory}"
        
        # Convert to sorted list and add type indicators
        formatted_matches = []
        for file_path in sorted(matches_set):
            path_obj = Path(file_path)
            if path_obj.is_dir():
                formatted_matches.append(f"DIR:  {file_path}")
            else:
                formatted_matches.append(f"FILE: {file_path}")
        
        total_count = len(formatted_matches)
        
        # Limit results
        if total_count > 50:
            limited_matches = formatted_matches[:50]
            result = "\n".join(limited_matches)
            result += f"\n\n... and {total_count - 50} more results not shown"
            result += f"\nTotal found: {total_count} items"
            return result
        
        result = "\n".join(formatted_matches)
        result += f"\n\nTotal found: {total_count} item{'s' if total_count != 1 else ''}"
        return result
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
