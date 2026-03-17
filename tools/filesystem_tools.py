"""
Filesystem tools for DeepAgents
Allows agents to read, write, and edit files safely
"""
from langchain_core.tools import tool
import os
from pathlib import Path
from typing import Optional


@tool
def write_file(file_path: str, content: str, create_dirs: bool = True) -> str:
    """
    Write content to a file. Creates parent directories if needed.
    
    Args:
        file_path: Absolute path to the file to write
        content: Content to write to the file
        create_dirs: If True, create parent directories automatically
    
    Returns:
        Success message or error description
    """
    print(f"\n[📝 Write File] {file_path}")
    
    try:
        path = Path(file_path)
        
        if create_dirs:
            path.parent.mkdir(parents=True, exist_ok=True)
        
        path.write_text(content, encoding='utf-8')
        
        return f"✅ Successfully wrote {len(content)} characters to {file_path}"
        
    except Exception as e:
        return f"❌ Error writing file: {str(e)}"


@tool
def read_file(file_path: str, max_chars: int = 10000) -> str:
    """
    Read content from a file.
    
    Args:
        file_path: Absolute path to the file to read
        max_chars: Maximum characters to read (to prevent context overflow)
    
    Returns:
        File content or error description
    """
    print(f"\n[📖 Read File] {file_path}")
    
    try:
        path = Path(file_path)
        
        if not path.exists():
            return f"❌ File not found: {file_path}"
        
        content = path.read_text(encoding='utf-8')
        
        if len(content) > max_chars:
            return content[:max_chars] + f"\n\n...[TRUNCATED - {len(content) - max_chars} more characters]..."
        
        return content
        
    except Exception as e:
        return f"❌ Error reading file: {str(e)}"


@tool
def edit_file(file_path: str, old_text: str, new_text: str) -> str:
    """
    Edit a file by replacing old_text with new_text.
    
    Args:
        file_path: Absolute path to the file to edit
        old_text: Text to find and replace (must match exactly)
        new_text: Text to replace with
    
    Returns:
        Success message or error description
    """
    print(f"\n[✏️  Edit File] {file_path}")
    
    try:
        path = Path(file_path)
        
        if not path.exists():
            return f"❌ File not found: {file_path}"
        
        content = path.read_text(encoding='utf-8')
        
        if old_text not in content:
            return f"❌ Text to replace not found in file. Make sure old_text matches exactly."
        
        new_content = content.replace(old_text, new_text, 1)
        path.write_text(new_content, encoding='utf-8')
        
        return f"✅ Successfully edited {file_path}"
        
    except Exception as e:
        return f"❌ Error editing file: {str(e)}"


@tool
def list_directory(dir_path: str, pattern: str = "*") -> str:
    """
    List files and directories in a directory.
    
    Args:
        dir_path: Absolute path to the directory to list
        pattern: Glob pattern to filter files (e.g., "*.py", "*.txt")
    
    Returns:
        List of files and directories or error description
    """
    print(f"\n[📁 List Directory] {dir_path}")
    
    try:
        path = Path(dir_path)
        
        if not path.exists():
            return f"❌ Directory not found: {dir_path}"
        
        if not path.is_dir():
            return f"❌ Not a directory: {dir_path}"
        
        items = []
        for item in path.glob(pattern):
            prefix = "📁" if item.is_dir() else "📄"
            items.append(f"{prefix} {item.name}")
        
        if not items:
            return f"📭 Directory is empty"
        
        return "\n".join(items)
        
    except Exception as e:
        return f"❌ Error listing directory: {str(e)}"


@tool
def delete_file(file_path: str) -> str:
    """
    Delete a file.
    
    Args:
        file_path: Absolute path to the file to delete
    
    Returns:
        Success message or error description
    """
    print(f"\n[🗑️  Delete File] {file_path}")
    
    try:
        path = Path(file_path)
        
        if not path.exists():
            return f"❌ File not found: {file_path}"
        
        path.unlink()
        
        return f"✅ Successfully deleted {file_path}"
        
    except Exception as e:
        return f"❌ Error deleting file: {str(e)}"
