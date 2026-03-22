import os
import subprocess
import shlex
from textual.app import ComposeResult
from textual.containers import Container, VerticalScroll
from textual.widgets import Input, RichLog
from textual import events

class TerminalScreen(Container):
    """A simple Terminal Emulator interface."""
    
    CSS = """
    TerminalScreen {
        height: 100%;
        layout: vertical;
        background: $boost;
    }
    
    #terminal-output {
        height: 1fr;
        padding: 1;
        border: solid $accent;
        background: black;
        color: #00ff00;
    }
    
    #terminal-input {
        dock: bottom;
        border: tall $primary;
        background: black;
        color: white;
    }
    """
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.cwd = os.getcwd()
        self.history = []
        self.history_index = -1

    def compose(self) -> ComposeResult:
        # RichLog is great for appending terminal-like output
        yield RichLog(id="terminal-output", highlight=True, markup=True, wrap=True)
        yield Input(placeholder="Enter command...", id="terminal-input")

    def on_mount(self) -> None:
        self.query_one("#terminal-output", RichLog).write(f"[bold green]EasyCode Terminal Session Started[/bold green]\nWorking Directory: {self.cwd}\n")
        self.update_prompt()

    def update_prompt(self):
        input_widget = self.query_one("#terminal-input", Input)
        # We simulate a prompt by just showing it in the placeholder for this simple version
        # A more complex version would manage cursor position over a prompt string
        input_widget.placeholder = f"{self.cwd} $ "

    async def on_input_submitted(self, event: Input.Submitted) -> None:
        command = event.value.strip()
        input_widget = self.query_one("#terminal-input", Input)
        input_widget.value = ""
        
        if not command:
            return
            
        self.history.append(command)
        self.history_index = len(self.history)
            
        output_log = self.query_one("#terminal-output", RichLog)
        output_log.write(f"\n[bold blue]{self.cwd} $[/bold blue] {command}")
        
        # Handle internal commands like 'cd' and 'clear'
        if command == "clear":
            output_log.clear()
            return
            
        if command.startswith("cd "):
            target_dir = command[3:].strip()
            target_dir = os.path.expanduser(target_dir)
            if not os.path.isabs(target_dir):
                target_dir = os.path.join(self.cwd, target_dir)
                
            if os.path.isdir(target_dir):
                self.cwd = os.path.normpath(target_dir)
                self.update_prompt()
            else:
                output_log.write(f"[red]cd: no such file or directory: {target_dir}[/red]")
            return

        # Execute system command
        try:
            # We run this synchronously here for simplicity, but in a real robust terminal
            # this should be async using asyncio.create_subprocess_shell to not block the UI
            result = subprocess.run(
                command, 
                shell=True, 
                cwd=self.cwd, 
                capture_output=True, 
                text=True
            )
            
            if result.stdout:
                output_log.write(result.stdout)
            if result.stderr:
                output_log.write(f"[red]{result.stderr}[/red]")
                
        except Exception as e:
            output_log.write(f"[bold red]Error executing command: {e}[/bold red]")

    async def on_key(self, event: events.Key) -> None:
        """Handle up/down arrows for command history."""
        input_widget = self.query_one("#terminal-input", Input)
        if not input_widget.has_focus:
            return
            
        if event.key == "up":
            if self.history and self.history_index > 0:
                self.history_index -= 1
                input_widget.value = self.history[self.history_index]
                input_widget.cursor_position = len(input_widget.value)
        elif event.key == "down":
            if self.history and self.history_index < len(self.history) - 1:
                self.history_index += 1
                input_widget.value = self.history[self.history_index]
            else:
                self.history_index = len(self.history)
                input_widget.value = ""
            input_widget.cursor_position = len(input_widget.value)
