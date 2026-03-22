import subprocess
from typing import Optional, Literal
from langchain.tools import tool

@tool("grep", parse_docstring=True)
def grep_tool(
    pattern: str,
    path: Optional[str] = None,
    glob: Optional[str] = None,
    output_mode: Literal[
        "content", "files_with_matches", "count"
    ] = "files_with_matches",
    B: Optional[int] = None,
    A: Optional[int] = None,
    C: Optional[int] = None,
    n: Optional[bool] = None,
    i: Optional[bool] = None,
    type: Optional[str] = None,
    head_limit: Optional[int] = None,
    multiline: Optional[bool] = False,
) -> str:
    """A powerful search tool built on ripgrep for searching file contents with regex patterns.

    ALWAYS use this tool for search tasks. NEVER invoke `grep` or `rg` as a Bash command.
    Supports full regex syntax, file filtering, and various output modes.

    Args:
        pattern: The regular expression pattern to search for in file contents.
                Uses ripgrep syntax - literal braces need escaping (e.g., `interface\\{\\}` for `interface{}`).
        path: File or directory to search in. Defaults to current working directory if not specified.
        glob: Glob pattern to filter files (e.g., "*.js", "*.{ts,tsx}").
        output_mode: Output mode - "content" shows matching lines with optional context,
                    "files_with_matches" shows only file paths (default),
                    "count" shows match counts per file.
        B: Number of lines to show before each match. Only works with output_mode="content".
        A: Number of lines to show after each match. Only works with output_mode="content".
        C: Number of lines to show before and after each match. Only works with output_mode="content".
        n: Show line numbers in output. Only works with output_mode="content".
        i: Enable case insensitive search.
        type: File type to search (e.g., "js", "py", "rust", "go", "java").
             More efficient than glob for standard file types.
        head_limit: Limit output to first N lines/entries. Works across all output modes.
        multiline: Enable multiline mode where patterns can span lines and . matches newlines.
                  Default is False (single-line matching only).

    Returns:
        Search results as a string, formatted according to the output_mode.
    """
    cmd = ["rg"]

    if output_mode == "files_with_matches":
        cmd.append("-l")
    elif output_mode == "count":
        cmd.append("-c")

    if output_mode == "content":
        if B is not None:
            cmd.extend(["-B", str(B)])
        if A is not None:
            cmd.extend(["-A", str(A)])
        if C is not None:
            cmd.extend(["-C", str(C)])
        if n:
            cmd.append("-n")

    if i:
        cmd.append("-i")
    if glob:
        cmd.extend(["-g", glob])
    if type:
        cmd.extend(["-t", type])
    if multiline:
        cmd.append("-U")

    cmd.append(pattern)
    if path:
        from pathlib import Path
        cmd.append(str(Path(path).expanduser()))

    try:
        result = subprocess.run(cmd, capture_output=True, text=True, check=False)
        output = result.stdout
        
        if result.returncode != 0 and not output:
            if result.stderr:
                return f"Error: {result.stderr}"
            return "No matches found."

        if head_limit is not None:
            lines = output.splitlines()
            output = "\n".join(lines[:head_limit])

        return output if output.strip() else "No matches found."
    except Exception as e:
        return f"Error executing ripgrep: {str(e)}"
        
if __name__ == "__main__":
    print(grep_tool.invoke({"pattern": "error"}))
   