from textual.app import ComposeResult
from textual.containers import Container, Horizontal, VerticalScroll
from textual.widgets import Input, Button, Static, Checkbox, Select
from textual.message import Message
import uuid

class TodoItemWidget(Container):
    """A single Todo Item."""
    
    CSS = """
    TodoItemWidget {
        layout: horizontal;
        height: auto;
        padding: 1;
        margin-bottom: 1;
        background: $surface;
        border: solid $primary;
    }
    
    .completed {
        opacity: 0.5;
        text-style: strike;
    }
    
    .high-priority {
        border-left: thick $error;
    }
    
    .medium-priority {
        border-left: thick $warning;
    }
    
    .low-priority {
        border-left: thick $success;
    }
    
    #todo-checkbox {
        width: 10%;
    }
    
    #todo-content {
        width: 80%;
        content-align: left middle;
    }
    
    #todo-delete {
        width: 10%;
    }
    """
    
    class Delete(Message):
        """Message emitted when delete button is pressed."""
        def __init__(self, item_id: str) -> None:
            self.item_id = item_id
            super().__init__()

    def __init__(self, item_id: str, content: str, priority: str = "medium", is_completed: bool = False, **kwargs):
        super().__init__(id=f"todo-{item_id}", **kwargs)
        self.item_id = item_id
        self.content = content
        self.priority = priority
        self.is_completed = is_completed

    def compose(self) -> ComposeResult:
        self.add_class(f"{self.priority}-priority")
        if self.is_completed:
            self.add_class("completed")
            
        yield Checkbox(value=self.is_completed, id="todo-checkbox")
        yield Static(self.content, id="todo-content")
        yield Button("X", variant="error", id="todo-delete")

    def on_checkbox_changed(self, event: Checkbox.Changed) -> None:
        self.is_completed = event.value
        if self.is_completed:
            self.add_class("completed")
        else:
            self.remove_class("completed")

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "todo-delete":
            self.post_message(self.Delete(self.item_id))


class TodoScreen(Container):
    """Todo List Interface."""
    
    CSS = """
    TodoScreen {
        height: 100%;
        layout: vertical;
    }
    
    #todo-header {
        height: auto;
        dock: top;
        padding: 1;
        layout: horizontal;
        border-bottom: solid $accent;
    }
    
    #new-todo-input {
        width: 3fr;
    }
    
    #priority-select {
        width: 1fr;
        margin-left: 1;
    }
    
    #add-button {
        width: 1fr;
        margin-left: 1;
    }
    
    #todo-list {
        height: 1fr;
        padding: 1;
    }
    """

    def compose(self) -> ComposeResult:
        with Horizontal(id="todo-header"):
            yield Input(placeholder="Add a new task...", id="new-todo-input")
            yield Select(
                [("High Priority", "high"), ("Medium Priority", "medium"), ("Low Priority", "low")],
                prompt="Priority",
                value="medium",
                id="priority-select"
            )
            yield Button("Add Task", variant="success", id="add-button")
            
        yield VerticalScroll(id="todo-list")

    async def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "add-button":
            self.add_todo()
            
    async def on_input_submitted(self, event: Input.Submitted) -> None:
        if event.input.id == "new-todo-input":
            self.add_todo()

    def add_todo(self) -> None:
        input_widget = self.query_one("#new-todo-input", Input)
        select_widget = self.query_one("#priority-select", Select)
        
        content = input_widget.value.strip()
        if not content:
            self.notify("Task cannot be empty.", severity="warning")
            return
            
        priority = select_widget.value or "medium"
        item_id = str(uuid.uuid4())[:8]
        
        todo_list = self.query_one("#todo-list", VerticalScroll)
        todo_list.mount(TodoItemWidget(item_id=item_id, content=content, priority=priority))
        
        input_widget.value = ""
        todo_list.scroll_end(animate=True)

    def on_todo_item_widget_delete(self, message: TodoItemWidget.Delete) -> None:
        """Handle deletion of a todo item."""
        widget = self.query_one(f"#todo-{message.item_id}")
        if widget:
            widget.remove()
