from typing import Optional, Literal
from pathlib import Path
from langchain.tools import tool

@tool("text_editor", parse_docstring=True)
def text_editor_tool(
    command: Literal["view", "create", "insert", "str_replace"],
    path: str,
    file_text: Optional[str] = None,
    insert_line: Optional[int] = None,
    new_str: Optional[str] = None,
    old_str: Optional[str] = None,
    view_range: Optional[list[int]] = None,
) -> str:
    """A standard text editor tool following Claude's text editor specifications.
    
    Provides four core commands: view, create, insert, and str_replace.
    
    Args:
        command: The command to execute ("view", "create", "insert", "str_replace").
        path: The absolute path to the file to edit or view. Supports '~' for home directory.
        file_text: The content to write when using 'create' or 'insert' commands.
        insert_line: The 0-based line number where text should be inserted (used only with 'insert').
        new_str: The new string to replace the old string with (used only with 'str_replace').
        old_str: The exact string to be replaced (used only with 'str_replace').
        view_range: A list of two integers [start_line, end_line] specifying the 1-based line range to view (used only with 'view').
    
    Returns:
        A string indicating the success of the operation, or the viewed text, or an error message.
    """
    try:
        p = Path(path).expanduser()
        
        if command == "view":
            if not p.exists() or not p.is_file():
                return f"Error: File '{p}' does not exist or is not a file."
            
            with open(p, "r", encoding="utf-8") as f:
                lines = f.readlines()
                
            start_idx = 0
            end_idx = len(lines)
            
            if view_range and len(view_range) == 2:
                # view_range is 1-based, converting to 0-based for slicing
                start_idx = max(0, view_range[0] - 1)
                end_idx = min(len(lines), view_range[1])
                
            viewed_lines = lines[start_idx:end_idx]
            
            # Format output with 1-based line numbers
            output = []
            for i, line in enumerate(viewed_lines):
                line_num = start_idx + i + 1
                stripped_line = line.rstrip('\n')
                output.append(f"{line_num:6}\t{stripped_line}")
                
            return "\n".join(output) if output else "File is empty."

        elif command == "create":
            if p.exists():
                return f"Error: File '{p}' already exists. Use 'str_replace' or 'insert' to modify it."
            
            # Ensure parent directories exist
            p.parent.mkdir(parents=True, exist_ok=True)
            
            content = file_text if file_text is not None else ""
            with open(p, "w", encoding="utf-8") as f:
                f.write(content)
            return f"Successfully created file '{p}'."

        elif command == "insert":
            if not p.exists() or not p.is_file():
                return f"Error: File '{p}' does not exist or is not a file."
            
            if insert_line is None or insert_line < 0:
                return "Error: 'insert_line' must be provided as a non-negative integer (0-based)."
            
            if file_text is None:
                return "Error: 'file_text' must be provided for the 'insert' command."
                
            with open(p, "r", encoding="utf-8") as f:
                lines = f.readlines()
                
            if insert_line > len(lines):
                return f"Error: 'insert_line' ({insert_line}) is greater than the number of lines in the file ({len(lines)})."
                
            # Add newline to file_text if it doesn't end with one, unless we're inserting at the end of a file that doesn't end with a newline
            insert_content = file_text
            if not insert_content.endswith("\n"):
                insert_content += "\n"
                
            lines.insert(insert_line, insert_content)
            
            with open(p, "w", encoding="utf-8") as f:
                f.writelines(lines)
                
            return f"Successfully inserted text at line {insert_line} (0-based) in '{p}'."

        elif command == "str_replace":
            if not p.exists() or not p.is_file():
                return f"Error: File '{p}' does not exist or is not a file."
                
            if old_str is None or new_str is None:
                return "Error: Both 'old_str' and 'new_str' must be provided for the 'str_replace' command."
                
            with open(p, "r", encoding="utf-8") as f:
                content = f.read()
                
            if old_str not in content:
                return "Error: 'old_str' not found in the file."
                
            # Count occurrences to inform the user
            occurrences = content.count(old_str)
            new_content = content.replace(old_str, new_str)
            
            with open(p, "w", encoding="utf-8") as f:
                f.write(new_content)
                
            return f"Successfully replaced {occurrences} occurrence(s) of the string in '{p}'."
            
        else:
            return f"Error: Unknown command '{command}'."
            
    except Exception as e:
        return f"Error executing text_editor tool: {str(e)}"


if __name__ == "__main__":
    print(text_editor_tool.invoke({"command": "view", "path": "~/python/easy-code/src/easy_code/tools/filesystem/grep.py"}))