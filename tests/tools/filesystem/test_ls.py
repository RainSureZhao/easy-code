import pytest
from pathlib import Path
from easy_code.tools.filesystem.ls import ls_tool

def test_ls_valid_directory(tmp_path):
    # 创建一些文件和目录
    (tmp_path / "file_a.txt").touch()
    (tmp_path / "file_b.py").touch()
    (tmp_path / "dir1").mkdir()
    
    result = ls_tool.invoke({"path": str(tmp_path)})
    
    assert "file_a.txt" in result
    assert "file_b.py" in result
    assert "dir1" in result

def test_ls_relative_path():
    result = ls_tool.invoke({"path": "relative/path/to/dir"})
    assert "Error: path must be absolute." in result

def test_ls_non_existent_path(tmp_path):
    fake_path = tmp_path / "fake_directory"
    result = ls_tool.invoke({"path": str(fake_path)})
    assert "does not exist or is not a directory" in result

def test_ls_file_instead_of_directory(tmp_path):
    file_path = tmp_path / "file.txt"
    file_path.touch()
    result = ls_tool.invoke({"path": str(file_path)})
    assert "does not exist or is not a directory" in result

def test_ls_match_pattern(tmp_path):
    (tmp_path / "script1.py").touch()
    (tmp_path / "script2.py").touch()
    (tmp_path / "data.txt").touch()
    
    result = ls_tool.invoke({
        "path": str(tmp_path), 
        "match": ["*.py"]
    })
    
    assert "script1.py" in result
    assert "script2.py" in result
    assert "data.txt" not in result

def test_ls_ignore_pattern(tmp_path):
    (tmp_path / "main.py").touch()
    (tmp_path / "__pycache__").mkdir()
    (tmp_path / ".git").mkdir()
    
    result = ls_tool.invoke({
        "path": str(tmp_path), 
        "ignore": [".git", "__pycache__"]
    })
    
    assert "main.py" in result
    assert ".git" not in result
    assert "__pycache__" not in result

def test_ls_empty_directory(tmp_path):
    result = ls_tool.invoke({"path": str(tmp_path)})
    assert result == "Empty directory."

def test_ls_expanduser():
    import os
    home = os.path.expanduser("~")
    # 只测试 ~ 会不会被判定为相对路径报错即可
    result = ls_tool.invoke({"path": "~"})
    assert "Error: path must be absolute." not in result
