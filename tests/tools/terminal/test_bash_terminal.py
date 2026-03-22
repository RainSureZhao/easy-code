import os
import pytest
from easy_code.tools.terminal.bash_terminal import bash_tool, _TERMINAL_CWD, _PROJECT_ROOT

@pytest.fixture(autouse=True)
def setup_and_teardown():
    """Reset the terminal state before and after each test."""
    import easy_code.tools.terminal.bash_terminal as terminal_module
    original_cwd = terminal_module._TERMINAL_CWD
    terminal_module._TERMINAL_CWD = terminal_module._PROJECT_ROOT
    yield
    terminal_module._TERMINAL_CWD = original_cwd

def test_basic_command_execution():
    """Test executing a simple command."""
    result = bash_tool.invoke({"command": "echo 'hello world'"})
    assert "hello world" in result

def test_cd_command_state_persistence():
    """Test that cd commands maintain state across calls."""
    import easy_code.tools.terminal.bash_terminal as terminal_module
    
    # Execute cd
    result = bash_tool.invoke({"command": "cd src"})
    assert "Changed directory to" in result
    assert terminal_module._TERMINAL_CWD.endswith("src")
    
    # Verify the state persisted by running pwd
    pwd_result = bash_tool.invoke({"command": "pwd"})
    assert pwd_result.strip().endswith("src")
    
    # Reset state
    bash_tool.invoke({"command": "cd ..", "reset_cwd": True})

def test_error_command_handling():
    """Test handling of invalid commands."""
    result = bash_tool.invoke({"command": "nonexistentcommand123"})
    assert "Command failed with return code" in result
    assert "not found" in result.lower() or "not recognized" in result.lower()

def test_dangerous_command_rejection():
    """Test that dangerous commands are rejected."""
    result = bash_tool.invoke({"command": "rm -rf /"})
    assert "Error: Command rejected due to security policy" in result

def test_reset_cwd_flag():
    """Test the reset_cwd flag."""
    import easy_code.tools.terminal.bash_terminal as terminal_module
    
    bash_tool.invoke({"command": "cd src"})
    assert terminal_module._TERMINAL_CWD != terminal_module._PROJECT_ROOT
    
    bash_tool.invoke({"command": "pwd", "reset_cwd": True})
    assert terminal_module._TERMINAL_CWD == terminal_module._PROJECT_ROOT

def test_cd_nonexistent_directory():
    """Test cd to a directory that does not exist."""
    result = bash_tool.invoke({"command": "cd nonexistent_dir_12345"})
    assert "Error: cd:" in result
    assert "No such file or directory" in result

def test_multiple_commands_chaining():
    """Test chaining commands with &&."""
    result = bash_tool.invoke({"command": "mkdir -p test_dir && cd test_dir && pwd"})
    # Since we intercept 'cd', it won't actually update our _TERMINAL_CWD state when chained in bash
    # But bash will execute it in that subshell. Let's just verify it ran without error
    assert "Command failed" not in result
    
    # Cleanup
    bash_tool.invoke({"command": "rm -rf test_dir"})
