import pytest
from pathlib import Path
from easy_code.tools.editor.text_editor import text_editor_tool

def test_text_editor_create(tmp_path):
    file_path = tmp_path / "test.txt"
    result = text_editor_tool.invoke({
        "command": "create",
        "path": str(file_path),
        "file_text": "line 1\nline 2\nline 3"
    })
    
    assert "Successfully created file" in result
    assert file_path.exists()
    with open(file_path, "r") as f:
        assert f.read() == "line 1\nline 2\nline 3"

def test_text_editor_create_exists(tmp_path):
    file_path = tmp_path / "existing.txt"
    file_path.touch()
    
    result = text_editor_tool.invoke({
        "command": "create",
        "path": str(file_path),
        "file_text": "new content"
    })
    
    assert "already exists" in result

def test_text_editor_view(tmp_path):
    file_path = tmp_path / "view.txt"
    with open(file_path, "w") as f:
        f.write("A\nB\nC\nD\nE")
        
    # Test viewing full file (1-based lines)
    result = text_editor_tool.invoke({
        "command": "view",
        "path": str(file_path)
    })
    
    assert "     1\tA" in result
    assert "     5\tE" in result
    
    # Test viewing specific range (lines 2 to 4)
    result_range = text_editor_tool.invoke({
        "command": "view",
        "path": str(file_path),
        "view_range": [2, 4]
    })
    
    assert "     2\tB" in result_range
    assert "     4\tD" in result_range
    assert "     1\tA" not in result_range
    assert "     5\tE" not in result_range

def test_text_editor_insert(tmp_path):
    file_path = tmp_path / "insert.txt"
    with open(file_path, "w") as f:
        f.write("line 0\nline 1\nline 2\n")
        
    # Test inserting at 0-based index (inserting at index 1 means it becomes the new line 1)
    result = text_editor_tool.invoke({
        "command": "insert",
        "path": str(file_path),
        "insert_line": 1,
        "file_text": "inserted line"
    })
    
    assert "Successfully inserted text" in result
    
    with open(file_path, "r") as f:
        lines = f.readlines()
        assert lines[0] == "line 0\n"
        assert lines[1] == "inserted line\n"
        assert lines[2] == "line 1\n"

def test_text_editor_str_replace(tmp_path):
    file_path = tmp_path / "replace.txt"
    with open(file_path, "w") as f:
        f.write("hello world\nhello universe\n")
        
    result = text_editor_tool.invoke({
        "command": "str_replace",
        "path": str(file_path),
        "old_str": "hello",
        "new_str": "goodbye"
    })
    
    assert "Successfully replaced" in result
    
    with open(file_path, "r") as f:
        content = f.read()
        assert content == "goodbye world\ngoodbye universe\n"
        assert "hello" not in content

def test_text_editor_expanduser():
    import os
    home = os.path.expanduser("~")
    # Just testing if path expansion doesn't crash on view (it will return doesn't exist, but not crash)
    result = text_editor_tool.invoke({
        "command": "view",
        "path": "~/non_existent_file_12345.txt"
    })
    assert "does not exist" in result
