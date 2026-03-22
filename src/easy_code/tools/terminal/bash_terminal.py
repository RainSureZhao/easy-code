import os
import subprocess
from typing import Optional
from langchain.tools import tool

# Global state to maintain the current working directory across tool calls
_TERMINAL_CWD = os.getcwd()
_PROJECT_ROOT = os.getcwd()

@tool("bash", parse_docstring=True)
def bash_tool(command: str, reset_cwd: Optional[bool] = False) -> str:
    """Execute a standard bash command in a keep-alive shell, and return the output if successful or error message if failed.

    Use this tool to perform:
    - Create directories
    - Install dependencies
    - Start development server
    - Run tests and linting
    - Git operations

    Never use this tool to perform any harmful or dangerous operations.

    Use `ls`, `grep` and `tree` tools for file system operations instead of this tool.

    Args:
        command: The command to execute.
        reset_cwd: Whether to reset the current working directory to the project root directory.
    """
    global _TERMINAL_CWD

    if reset_cwd:
        _TERMINAL_CWD = _PROJECT_ROOT

    # Simple validation against extremely dangerous commands
    dangerous_keywords = ["rm -rf /", "mkfs", "dd if="]
    for keyword in dangerous_keywords:
        if keyword in command:
            return f"Error: Command rejected due to security policy (contains '{keyword}')."

    # Handle 'cd' commands natively to update the state
    if command.startswith("cd "):
        target_dir = command[3:].strip()
        
        # Expand ~ to home directory
        target_dir = os.path.expanduser(target_dir)
        
        # Resolve absolute path
        if not os.path.isabs(target_dir):
            target_dir = os.path.join(_TERMINAL_CWD, target_dir)
        target_dir = os.path.normpath(target_dir)

        if os.path.isdir(target_dir):
            _TERMINAL_CWD = target_dir
            return f"Changed directory to {_TERMINAL_CWD}"
        else:
            return f"Error: cd: {target_dir}: No such file or directory"

    try:
        # Execute the command with a timeout to prevent hanging
        result = subprocess.run(
            command,
            shell=True,
            cwd=_TERMINAL_CWD,
            capture_output=True,
            text=True,
            timeout=30  # 30 seconds timeout
        )

        output = []
        if result.stdout:
            output.append(result.stdout.strip())
        if result.stderr:
            output.append(f"Error output:\n{result.stderr.strip()}")

        if result.returncode != 0:
            output.insert(0, f"Command failed with return code {result.returncode}")
        
        final_output = "\n".join(output)
        return final_output if final_output else "Command executed successfully with no output."

    except subprocess.TimeoutExpired:
        return "Error: Command execution timed out after 30 seconds."
    except Exception as e:
        return f"Error executing command: {str(e)}"
    

if __name__ == "__main__":
    print(bash_tool.invoke({"command": "ls"}))
