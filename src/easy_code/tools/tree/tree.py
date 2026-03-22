import os
from pathlib import Path
from typing import Optional
from langchain.tools import tool

@tool("tree", parse_docstring=True)
def tree_tool(
    path: Optional[str] = None,
    max_depth: Optional[int] = 3,
) -> str:
    """Display directory structure in a tree format, similar to the 'tree' command.

    Shows files and directories in a hierarchical tree structure.
    Automatically excludes common ignore patterns (version control, dependencies, build artifacts, etc.).

    Args:
        path: Directory path to display. Defaults to current working directory if not specified.
        max_depth: Maximum depth to traverse. The max_depth should be less than or equal to 3. Defaults to 3.

    Returns:
        A tree-structured view of the directory as a string.
    """
    if path is None:
        path = os.getcwd()
        
    if max_depth is None:
        max_depth = 3
    elif max_depth > 3:
        max_depth = 3

    ignore_dirs = {'.git', '__pycache__', 'node_modules', 'venv', '.venv', 'build', 'dist', '.idea', '.vscode'}

    def generate_tree(dir_path: Path, prefix: str = "", current_depth: int = 1) -> list:
        if current_depth > max_depth:
            return []

        try:
            entries = list(dir_path.iterdir())
        except PermissionError:
            return [prefix + "└── [Permission Denied]"]
        except Exception as e:
            return [prefix + f"└── [Error: {str(e)}]"]

        # Filter out ignored directories and sort (directories first, then alphabetically)
        entries = [e for e in entries if e.name not in ignore_dirs]
        entries.sort(key=lambda x: (not x.is_dir(), x.name.lower()))

        tree_lines = []
        for i, entry in enumerate(entries):
            is_last = (i == len(entries) - 1)
            connector = "└── " if is_last else "├── "
            tree_lines.append(prefix + connector + entry.name)

            if entry.is_dir():
                extension = "    " if is_last else "│   "
                tree_lines.extend(generate_tree(entry, prefix + extension, current_depth + 1))

        return tree_lines

    p = Path(path).expanduser()
    if not p.exists() or not p.is_dir():
        return f"Error: '{path}' is not a valid directory."

    lines = [p.name or str(p)] + generate_tree(p, "", 1)
    return "\n".join(lines)

if __name__ == "__main__":
    print(tree_tool.invoke({"path": "~/go/src/"}))
