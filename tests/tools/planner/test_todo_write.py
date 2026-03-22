import pytest
from easy_code.tools.todo_list.todo_write import todo_write_tool
import easy_code.tools.todo_list.todo_write as todo_module

@pytest.fixture(autouse=True)
def reset_todos():
    """Reset the global _current_todos dictionary before each test."""
    todo_module._current_todos.clear()
    yield

def test_todo_write_add_new():
    result = todo_write_tool.invoke({
        "todos": [
            {"id": "1", "status": "pending", "content": "Task 1", "priority": "high"},
            {"id": "2", "status": "in_progress", "content": "Task 2", "priority": "medium"}
        ],
        "merge": False
    })
    
    assert "Current TODO List:" in result
    assert "[1] ⏳ (high) Task 1" in result
    assert "[2] 🔄 (medium) Task 2" in result
    
    assert len(todo_module._current_todos) == 2

def test_todo_write_merge_update():
    # Initial setup
    todo_write_tool.invoke({
        "todos": [
            {"id": "1", "status": "pending", "content": "Task 1", "priority": "high"}
        ],
        "merge": False
    })
    
    # Update and add
    result = todo_write_tool.invoke({
        "todos": [
            {"id": "1", "status": "completed", "content": "Task 1 Updated", "priority": "high"},
            {"id": "3", "status": "pending", "content": "Task 3", "priority": "low"}
        ],
        "merge": True
    })
    
    assert "[1] ✅ (high) Task 1 Updated" in result
    assert "[3] ⏳ (low) Task 3" in result
    
    # Check internal state
    assert len(todo_module._current_todos) == 2
    assert todo_module._current_todos["1"]["status"] == "completed"

def test_todo_write_no_merge_overwrite():
    # Initial setup
    todo_write_tool.invoke({
        "todos": [
            {"id": "1", "status": "pending", "content": "Task 1", "priority": "high"}
        ],
        "merge": False
    })
    
    # Overwrite
    result = todo_write_tool.invoke({
        "todos": [
            {"id": "2", "status": "pending", "content": "Task 2", "priority": "low"}
        ],
        "merge": False
    })
    
    assert "[1]" not in result
    assert "[2] ⏳ (low) Task 2" in result
    assert len(todo_module._current_todos) == 1

def test_todo_write_missing_id():
    import pytest
    from pydantic import ValidationError
    
    with pytest.raises(ValidationError):
        todo_write_tool.invoke({
            "todos": [
                {"status": "pending", "content": "Task without ID", "priority": "high"}
            ]
        })
