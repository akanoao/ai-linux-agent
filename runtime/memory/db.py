"""Database for task history and logging."""
import sqlite3
import json
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any, Optional
import os


class Database:
    """SQLite database for storing task history and logs."""
    
    def __init__(self, db_path: str = None):
        """
        Initialize database connection.
        
        Args:
            db_path: Path to SQLite database file
        """
        if db_path is None:
            # Default to ~/.ai-agent/history.db
            db_dir = Path.home() / ".ai-agent"
            db_dir.mkdir(exist_ok=True)
            db_path = str(db_dir / "history.db")
        
        self.db_path = db_path
        self.conn = None
        self._init_db()
    
    def _init_db(self):
        """Initialize database schema."""
        self.conn = sqlite3.connect(self.db_path, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row
        
        cursor = self.conn.cursor()
        
        # Create tasks table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                prompt TEXT NOT NULL,
                response TEXT,
                status TEXT DEFAULT 'pending',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                completed_at TIMESTAMP
            )
        """)
        
        # Create tool_calls table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS tool_calls (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                task_id INTEGER,
                tool_name TEXT NOT NULL,
                arguments TEXT,
                result TEXT,
                status TEXT DEFAULT 'pending',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (task_id) REFERENCES tasks (id)
            )
        """)
        
        # Create logs table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                level TEXT NOT NULL,
                message TEXT NOT NULL,
                metadata TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        self.conn.commit()
    
    def create_task(self, prompt: str) -> int:
        """
        Create a new task entry.
        
        Args:
            prompt: User prompt
            
        Returns:
            Task ID
        """
        cursor = self.conn.cursor()
        cursor.execute(
            "INSERT INTO tasks (prompt, status) VALUES (?, ?)",
            (prompt, "running")
        )
        self.conn.commit()
        return cursor.lastrowid
    
    def update_task(self, task_id: int, response: str = None, status: str = None):
        """
        Update a task entry.
        
        Args:
            task_id: Task ID
            response: Final response
            status: Task status
        """
        cursor = self.conn.cursor()
        
        updates = []
        values = []
        
        if response is not None:
            updates.append("response = ?")
            values.append(response)
        
        if status is not None:
            updates.append("status = ?")
            values.append(status)
        
        if status == "completed":
            updates.append("completed_at = ?")
            values.append(datetime.now().isoformat())
        
        if updates:
            values.append(task_id)
            query = f"UPDATE tasks SET {', '.join(updates)} WHERE id = ?"
            cursor.execute(query, values)
            self.conn.commit()
    
    def log_tool_call(
        self,
        task_id: int,
        tool_name: str,
        arguments: Dict[str, Any],
        result: str = None,
        status: str = "pending"
    ) -> int:
        """
        Log a tool call.
        
        Args:
            task_id: Associated task ID
            tool_name: Name of the tool
            arguments: Tool arguments
            result: Tool execution result
            status: Execution status
            
        Returns:
            Tool call ID
        """
        cursor = self.conn.cursor()
        cursor.execute(
            """
            INSERT INTO tool_calls (task_id, tool_name, arguments, result, status)
            VALUES (?, ?, ?, ?, ?)
            """,
            (task_id, tool_name, json.dumps(arguments), result, status)
        )
        self.conn.commit()
        return cursor.lastrowid
    
    def update_tool_call(self, call_id: int, result: str, status: str):
        """
        Update a tool call result.
        
        Args:
            call_id: Tool call ID
            result: Execution result
            status: Execution status
        """
        cursor = self.conn.cursor()
        cursor.execute(
            "UPDATE tool_calls SET result = ?, status = ? WHERE id = ?",
            (result, status, call_id)
        )
        self.conn.commit()
    
    def get_task_history(self, limit: int = 10) -> List[Dict[str, Any]]:
        """
        Get recent task history.
        
        Args:
            limit: Maximum number of tasks to return
            
        Returns:
            List of task dictionaries
        """
        cursor = self.conn.cursor()
        cursor.execute(
            """
            SELECT id, prompt, response, status, created_at, completed_at
            FROM tasks
            ORDER BY created_at DESC
            LIMIT ?
            """,
            (limit,)
        )
        
        tasks = []
        for row in cursor.fetchall():
            tasks.append(dict(row))
        
        return tasks
    
    def get_task_details(self, task_id: int) -> Optional[Dict[str, Any]]:
        """
        Get detailed information about a task including tool calls.
        
        Args:
            task_id: Task ID
            
        Returns:
            Task details with tool calls
        """
        cursor = self.conn.cursor()
        
        # Get task
        cursor.execute(
            "SELECT * FROM tasks WHERE id = ?",
            (task_id,)
        )
        task_row = cursor.fetchone()
        
        if not task_row:
            return None
        
        task = dict(task_row)
        
        # Get tool calls
        cursor.execute(
            """
            SELECT tool_name, arguments, result, status, created_at
            FROM tool_calls
            WHERE task_id = ?
            ORDER BY created_at ASC
            """,
            (task_id,)
        )
        
        tool_calls = []
        for row in cursor.fetchall():
            call = dict(row)
            call['arguments'] = json.loads(call['arguments'])
            tool_calls.append(call)
        
        task['tool_calls'] = tool_calls
        return task
    
    def log(self, level: str, message: str, metadata: Dict[str, Any] = None):
        """
        Add a log entry.
        
        Args:
            level: Log level (info, warning, error)
            message: Log message
            metadata: Optional metadata dictionary
        """
        cursor = self.conn.cursor()
        cursor.execute(
            "INSERT INTO logs (level, message, metadata) VALUES (?, ?, ?)",
            (level, message, json.dumps(metadata) if metadata else None)
        )
        self.conn.commit()
    
    def get_logs(self, level: str = None, limit: int = 50) -> List[Dict[str, Any]]:
        """
        Get recent logs.
        
        Args:
            level: Optional filter by log level
            limit: Maximum number of logs to return
            
        Returns:
            List of log entries
        """
        cursor = self.conn.cursor()
        
        if level:
            cursor.execute(
                """
                SELECT level, message, metadata, created_at
                FROM logs
                WHERE level = ?
                ORDER BY created_at DESC
                LIMIT ?
                """,
                (level, limit)
            )
        else:
            cursor.execute(
                """
                SELECT level, message, metadata, created_at
                FROM logs
                ORDER BY created_at DESC
                LIMIT ?
                """,
                (limit,)
            )
        
        logs = []
        for row in cursor.fetchall():
            log = dict(row)
            if log['metadata']:
                log['metadata'] = json.loads(log['metadata'])
            logs.append(log)
        
        return logs
    
    def close(self):
        """Close database connection."""
        if self.conn:
            self.conn.close()
