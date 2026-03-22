import os
import fnmatch
from typing import Optional, List
from pathlib import Path
from langchain.tools import tool

@tool("ls", parse_docstring=True)
def ls_tool(
    path: str, match: Optional[List[str]] = None, ignore: Optional[List[str]] = None
) -> str:
    """Lists files and directories in a given path. Optionally provide an array of glob patterns to match and ignore.

    Args:
        path: The absolute path to list files and directories from. Relative paths are **not** allowed.
        match: An optional array of glob patterns to match.
        ignore: An optional array of glob patterns to ignore.
    """
    try:
        p = Path(path).expanduser()
        if not p.is_absolute():
            return "Error: path must be absolute."
        if not p.exists() or not p.is_dir():
            return f"Error: path '{path}' does not exist or is not a directory."
        
        entries = os.listdir(p)
        
        if match:
            matched_entries = set()
            for m in match:
                matched_entries.update(fnmatch.filter(entries, m))
            entries = list(matched_entries)
            
        if ignore:
            for ign in ignore:
                entries = [e for e in entries if not fnmatch.fnmatch(e, ign)]
                
        entries.sort()
        return "\n".join(entries) if entries else "Empty directory."
    except Exception as e:
        return f"Error: {str(e)}"

if __name__ == "__main__":
    print(ls_tool.invoke({"path": "~/go/src/"}))
