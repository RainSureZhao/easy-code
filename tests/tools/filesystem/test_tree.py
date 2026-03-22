import pytest
from pathlib import Path
from easy_code.tools.filesystem.tree import tree_tool

def test_tree_basic(tmp_path):
    (tmp_path / "file1.txt").touch()
    dir1 = tmp_path / "dir1"
    dir1.mkdir()
    (dir1 / "file2.py").touch()
    
    result = tree_tool.invoke({"path": str(tmp_path)})
    
    # Check if the root and all elements are represented
    assert tmp_path.name in result
    assert "file1.txt" in result
    assert "dir1" in result
    assert "file2.py" in result
    assert "├──" in result or "└──" in result

def test_tree_max_depth(tmp_path):
    # Setup: root/d1/d2/file.txt
    d1 = tmp_path / "d1"
    d1.mkdir()
    d2 = d1 / "d2"
    d2.mkdir()
    (d2 / "file.txt").touch()
    
    # Limit depth to 1 (should only show d1, not d2 or file.txt)
    result = tree_tool.invoke({"path": str(tmp_path), "max_depth": 1})
    
    assert "d1" in result
    assert "d2" not in result
    assert "file.txt" not in result

def test_tree_ignore_dirs(tmp_path):
    git_dir = tmp_path / ".git"
    git_dir.mkdir()
    (git_dir / "config").touch()
    
    pycache_dir = tmp_path / "__pycache__"
    pycache_dir.mkdir()
    (pycache_dir / "test.pyc").touch()
    
    (tmp_path / "valid_file.txt").touch()
    
    result = tree_tool.invoke({"path": str(tmp_path)})
    
    assert "valid_file.txt" in result
    assert ".git" not in result
    assert "config" not in result
    assert "__pycache__" not in result

def test_tree_invalid_path(tmp_path):
    fake_path = tmp_path / "non_existent_dir"
    result = tree_tool.invoke({"path": str(fake_path)})
    assert "is not a valid directory" in result

def test_tree_empty_directory(tmp_path):
    result = tree_tool.invoke({"path": str(tmp_path)})
    # Result should basically just be the root name
    lines = result.strip().split("\n")
    assert len(lines) == 1
    assert lines[0] == tmp_path.name

def test_tree_expanduser():
    import os
    home = os.path.expanduser("~")
    result = tree_tool.invoke({"path": "~", "max_depth": 1})
    assert "is not a valid directory" not in result
