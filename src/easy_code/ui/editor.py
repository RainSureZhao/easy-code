import os
from textual.app import ComposeResult
from textual.containers import Container, Horizontal, Vertical
from textual.widgets import TextArea, Button, Input, Static
from textual.widgets.text_area import Selection

class CodeEditorScreen(Container):
    """The Code Editor Interface."""
    
    CSS = """
    CodeEditorScreen {
        height: 100%;
        layout: vertical;
    }
    
    #editor-toolbar {
        height: auto;
        dock: top;
        layout: horizontal;
        padding: 1;
        background: $panel;
        border-bottom: solid $accent;
    }
    
    #filepath-input {
        width: 1fr;
        margin-right: 1;
    }
    
    .toolbar-btn {
        margin-right: 1;
    }
    
    #editor-area {
        height: 1fr;
    }
    """

    def compose(self) -> ComposeResult:
        with Horizontal(id="editor-toolbar"):
            yield Input(placeholder="Enter file path to open/save...", id="filepath-input")
            yield Button("Open", id="btn-open", classes="toolbar-btn", variant="primary")
            yield Button("Save", id="btn-save", classes="toolbar-btn", variant="success")
            yield Button("Clear", id="btn-clear", classes="toolbar-btn", variant="error")
            
        # Using Textual's built-in TextArea which supports syntax highlighting, line numbers, and basic editing
        yield TextArea(
            "def hello_world():\n    print('Welcome to EasyCode Editor!')\n\nhello_world()",
            language="python",
            id="editor-area",
            show_line_numbers=True
        )

    async def on_button_pressed(self, event: Button.Pressed) -> None:
        button_id = event.button.id
        filepath_input = self.query_one("#filepath-input", Input)
        editor = self.query_one("#editor-area", TextArea)
        
        path = filepath_input.value.strip()
        
        if button_id == "btn-clear":
            editor.text = ""
            filepath_input.value = ""
            
        elif button_id == "btn-open":
            if not path:
                self.notify("Please enter a file path.", severity="warning")
                return
            try:
                expanded_path = os.path.expanduser(path)
                if os.path.exists(expanded_path) and os.path.isfile(expanded_path):
                    with open(expanded_path, "r", encoding="utf-8") as f:
                        content = f.read()
                    editor.text = content
                    # Try to guess language from extension
                    ext = os.path.splitext(expanded_path)[1].lower()
                    lang_map = {".py": "python", ".js": "javascript", ".html": "html", ".css": "css", ".json": "json", ".md": "markdown"}
                    editor.language = lang_map.get(ext, None)
                    self.notify(f"Opened {path}")
                else:
                    self.notify("File does not exist.", severity="error")
            except Exception as e:
                self.notify(f"Error opening file: {e}", severity="error")
                
        elif button_id == "btn-save":
            if not path:
                self.notify("Please enter a file path to save.", severity="warning")
                return
            try:
                expanded_path = os.path.expanduser(path)
                os.makedirs(os.path.dirname(os.path.abspath(expanded_path)), exist_ok=True)
                with open(expanded_path, "w", encoding="utf-8") as f:
                    f.write(editor.text)
                self.notify(f"Successfully saved to {path}", severity="information")
            except Exception as e:
                self.notify(f"Error saving file: {e}", severity="error")
