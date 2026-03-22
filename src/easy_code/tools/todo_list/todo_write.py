import json
import logging
from typing import List, Literal
from typing_extensions import TypedDict
from langchain_core.tools import tool

logger = logging.getLogger(__name__)

# Define the structure of a single Todo item
class TodoItem(TypedDict):
    id: str
    status: Literal["pending", "in_progress", "completed"]
    content: str
    priority: Literal["high", "medium", "low"]

# We use a global variable or in-memory dictionary to store the current todos during a session.
# In a real production environment, this should ideally be managed within the Agent's state or a database.
_current_todos: dict[str, TodoItem] = {}

@tool("todo_write", parse_docstring=True)
def todo_write_tool(
    todos: List[TodoItem],
    merge: bool = True
) -> str:
    """
    Use this tool to create and manage a structured task list for your current coding session. 
    This helps you track progress, organize complex tasks, and demonstrate thoroughness to the user.

    Task States: Use these states to track progress:
      - pending: Task not yet started
      - in_progress: Currently working on (limit to ONE task at a time)
      - completed: Task finished successfully

    Args:
        todos: Array of todo items to write to the workspace. Each item must have 'id', 'status', 'content', and 'priority'.
        merge: Whether to merge the new todos with the existing ones. 
               If True, it will update existing items based on their 'id' and add new ones.
               If False, the new todos will completely replace the existing list.
    """
    global _current_todos
    
    try:
        if not merge:
            _current_todos.clear()
            
        for item in todos:
            item_id = item.get("id")
            if not item_id:
                return "Error: Each todo item must have a valid 'id'."
            
            # If merging, update existing properties or add new
            if merge and item_id in _current_todos:
                _current_todos[item_id].update(item)
            else:
                _current_todos[item_id] = item
                
        # Format the output to show the agent the current state of the plan
        output_lines = ["Current TODO List:"]
        for _, todo in _current_todos.items():
            status_icon = {
                "pending": "⏳",
                "in_progress": "🔄",
                "completed": "✅"
            }.get(todo.get("status"), "❓")
            
            output_lines.append(
                f"[{todo.get('id')}] {status_icon} ({todo.get('priority')}) {todo.get('content')}"
            )
            
        result = "\n".join(output_lines)
        logger.info(f"Todo list updated. Current items: {len(_current_todos)}")
        return result
        
    except Exception as e:
        return f"Error executing todo_write tool: {str(e)}"
