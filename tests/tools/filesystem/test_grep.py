import pytest
from unittest.mock import patch, MagicMock
from easy_code.tools.filesystem.grep import grep_tool

@patch('subprocess.run')
def test_grep_basic_files_with_matches(mock_run):
    mock_run.return_value = MagicMock(returncode=0, stdout="file1.txt\nfile2.py\n", stderr="")
    
    result = grep_tool.invoke({
        "pattern": "def",
        "path": "/test/path"
    })
    
    assert "file1.txt" in result
    assert "file2.py" in result
    
    mock_run.assert_called_once()
    cmd = mock_run.call_args[0][0]
    assert cmd[0] == "rg"
    assert "-l" in cmd  # files_with_matches default mode
    assert "def" in cmd
    assert "/test/path" in cmd

@patch('subprocess.run')
def test_grep_content_mode_with_context(mock_run):
    mock_run.return_value = MagicMock(returncode=0, stdout="1:def test():\n2:    pass\n", stderr="")
    
    result = grep_tool.invoke({
        "pattern": "def",
        "output_mode": "content",
        "A": 1,
        "B": 2,
        "C": 3,
        "n": True,
        "i": True
    })
    
    cmd = mock_run.call_args[0][0]
    assert "-l" not in cmd
    assert "-c" not in cmd
    assert "-A" in cmd and "1" in cmd
    assert "-B" in cmd and "2" in cmd
    assert "-C" in cmd and "3" in cmd
    assert "-n" in cmd
    assert "-i" in cmd
    assert "def test():" in result

@patch('subprocess.run')
def test_grep_count_mode(mock_run):
    mock_run.return_value = MagicMock(returncode=0, stdout="file.txt:5\n", stderr="")
    
    result = grep_tool.invoke({
        "pattern": "error",
        "output_mode": "count"
    })
    
    cmd = mock_run.call_args[0][0]
    assert "-c" in cmd
    assert "file.txt:5" in result

@patch('subprocess.run')
def test_grep_filtering(mock_run):
    mock_run.return_value = MagicMock(returncode=0, stdout="match\n", stderr="")
    
    grep_tool.invoke({
        "pattern": "test",
        "glob": "*.py",
        "type": "python",
        "multiline": True
    })
    
    cmd = mock_run.call_args[0][0]
    assert "-g" in cmd and "*.py" in cmd
    assert "-t" in cmd and "python" in cmd
    assert "-U" in cmd

@patch('subprocess.run')
def test_grep_no_matches(mock_run):
    # ripgrep returns 1 when no matches are found
    mock_run.return_value = MagicMock(returncode=1, stdout="", stderr="")
    
    result = grep_tool.invoke({"pattern": "notfound_pattern"})
    assert result == "No matches found."

@patch('subprocess.run')
def test_grep_command_error(mock_run):
    # ripgrep returns 2 for errors
    mock_run.return_value = MagicMock(returncode=2, stdout="", stderr="invalid regex pattern")
    
    result = grep_tool.invoke({"pattern": "["})
    assert "Error: invalid regex pattern" in result

@patch('subprocess.run')
def test_grep_exception(mock_run):
    # Test when subprocess.run throws an exception (e.g., rg not installed)
    mock_run.side_effect = Exception("No such file or directory: 'rg'")
    
    result = grep_tool.invoke({"pattern": "test"})
    assert "Error executing ripgrep:" in result
    assert "No such file or directory: 'rg'" in result

@patch('subprocess.run')
def test_grep_head_limit(mock_run):
    long_output = "\n".join([f"line {i}" for i in range(20)])
    mock_run.return_value = MagicMock(returncode=0, stdout=long_output, stderr="")
    
    result = grep_tool.invoke({
        "pattern": "line",
        "head_limit": 5
    })
    
    lines = result.split("\n")
    assert len(lines) == 5
    assert lines[0] == "line 0"
    assert lines[-1] == "line 4"

@patch('subprocess.run')
def test_grep_expanduser(mock_run):
    mock_run.return_value = MagicMock(returncode=0, stdout="match\n", stderr="")
    grep_tool.invoke({
        "pattern": "test",
        "path": "~/some/path"
    })
    cmd = mock_run.call_args[0][0]
    import os
    expected_path = os.path.expanduser("~/some/path")
    assert expected_path in cmd
