import sys
import os
import logging
from easy_code.project import LOG_DIR

# Setup basic logging to a file for UI debugging
log_file = LOG_DIR / 'easy_code_ui.log'
logging.basicConfig(
    filename=str(log_file),
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

# Automatically add the 'src' directory to sys.path so we can run this file directly
current_dir = os.path.dirname(os.path.abspath(__file__))
# current_dir is src/easy_code/ui, so we go up 2 levels to reach src/
src_dir = os.path.abspath(os.path.join(current_dir, "..", ".."))
if src_dir not in sys.path:
    sys.path.insert(0, src_dir)

from textual.app import App, ComposeResult
from textual.widgets import Header, Footer, Static, TabbedContent, TabPane
from textual.containers import Container, Horizontal, Vertical
from textual.binding import Binding

# Importing the components that we will implement next
from easy_code.ui.chat import ChatScreen
from easy_code.ui.editor import CodeEditorScreen
from easy_code.ui.terminal import TerminalScreen
from easy_code.ui.todo import TodoScreen

class EasyCodeApp(App):
    """
    Main application class for the EasyCode Console UI.
    Provides a tabbed interface to switch between Chat, Editor, Terminal, and Todo lists.
    """
    
    CSS = """
    Screen {
        background: $surface;
    }
    
    #main-container {
        width: 100%;
        height: 100%;
    }
    
    TabbedContent {
        height: 1fr;
    }
    """
    
    BINDINGS = [
        Binding("ctrl+q", "quit", "Quit", show=True),
        Binding("ctrl+c", "switch_tab('chat')", "Chat", show=True),
        Binding("ctrl+e", "switch_tab('editor')", "Editor", show=True),
        Binding("ctrl+t", "switch_tab('terminal')", "Terminal", show=True),
        Binding("ctrl+l", "switch_tab('todo')", "Todo List", show=True),
    ]

    def compose(self) -> ComposeResult:
        """Create child widgets for the app."""
        yield Header(show_clock=True)
        
        with Container(id="main-container"):
            with TabbedContent(id="tabs"):
                with TabPane("Chat", id="chat"):
                    yield ChatScreen()
                with TabPane("Code Editor", id="editor"):
                    yield CodeEditorScreen()
                with TabPane("Terminal", id="terminal"):
                    yield TerminalScreen()
                with TabPane("Todo List", id="todo"):
                    yield TodoScreen()
                    
        yield Footer()

    def action_switch_tab(self, tab_id: str) -> None:
        """Action to switch tabs using shortcuts."""
        tabs = self.query_one(TabbedContent)
        tabs.active = tab_id

if __name__ == "__main__":
    app = EasyCodeApp()
    app.run()
