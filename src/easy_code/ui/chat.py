from textual.app import ComposeResult
from textual.containers import VerticalScroll, Horizontal, Container
from textual.widgets import Input, Static, Button, Markdown
from textual.widget import Widget
from textual.reactive import reactive
from textual import events, work

import asyncio
from easy_code.agents import create_coding_agent
from easy_code.tools.mcp import mcp_tools_context

class ChatMessage(Static):
    """A widget displaying a single chat message bubble."""
    
    def __init__(self, text: str, is_user: bool = True, **kwargs):
        super().__init__(**kwargs)
        self.text = text
        self.is_user = is_user
        if self.is_user:
            self.add_class("user-message")
        else:
            self.add_class("agent-message")

    def compose(self) -> ComposeResult:
        # Using Markdown to support rich text formatting like bold, italics, code blocks
        yield Markdown(self.text, id="msg-markdown")

    def append_text(self, new_text: str):
        """Append text to the message and update the markdown."""
        self.text += new_text
        # We need to query the markdown widget and update its document
        markdown_widget = self.query_one("#msg-markdown", Markdown)
        markdown_widget.update(self.text)

class ChatScreen(Container):
    """The Chat Interface."""
    
    CSS = """
    ChatScreen {
        height: 100%;
        layout: vertical;
    }
    
    #chat-history {
        height: 1fr;
        border: solid $accent;
        padding: 1;
        overflow-y: auto;
    }
    
    #input-container {
        height: auto;
        dock: bottom;
        margin-top: 1;
        layout: horizontal;
    }
    
    #message-input {
        width: 1fr;
    }
    
    #send-button {
        width: auto;
        margin-left: 1;
    }
    
    .user-message {
        background: $primary-darken-2;
        color: $text;
        padding: 1 2;
        margin: 1 1 1 20%;
        border-radius: 1;
        content-align: right middle;
    }
    
    .agent-message {
        background: $surface-lighten-1;
        color: $text;
        padding: 1 2;
        margin: 1 20% 1 1;
        border-radius: 1;
    }
    """

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.agent_executor = None

    def compose(self) -> ComposeResult:
        with VerticalScroll(id="chat-history"):
            yield ChatMessage("Hello! I am your EasyCode Agent. I'm loading my tools...", is_user=False)
            
        with Horizontal(id="input-container"):
            yield Input(placeholder="Type your message here... (Press Enter to send)", id="message-input", disabled=True)
            yield Button("Send", id="send-button", variant="primary", disabled=True)

    def on_mount(self) -> None:
        self.init_agent()

    @work(exclusive=True)
    async def init_agent(self) -> None:
        """Initialize the agent asynchronously in the background."""
        try:
            # We would normally keep the MCP context alive here, 
            # but since Textual uses an event loop, managing async context managers across the app lifecycle can be tricky.
            # For this UI, we will initialize the agent without MCP or manage it per request.
            # To keep it robust, we'll initialize a standard agent here.
            self.agent_executor = create_coding_agent()
            
            # Re-enable inputs
            self.enable_inputs()
        except Exception as e:
            self.show_error(f"Failed to initialize Agent: {e}")

    def enable_inputs(self):
        self.query_one("#message-input", Input).disabled = False
        self.query_one("#send-button", Button).disabled = False
        chat_history = self.query_one("#chat-history", VerticalScroll)
        chat_history.mount(ChatMessage("Agent is ready! How can I help you?", is_user=False))
        chat_history.scroll_end(animate=True)

    def show_error(self, error_msg: str):
        chat_history = self.query_one("#chat-history", VerticalScroll)
        chat_history.mount(ChatMessage(f"**Error:** {error_msg}", is_user=False))
        chat_history.scroll_end(animate=True)

    async def on_input_submitted(self, event: Input.Submitted) -> None:
        self.send_message()
        
    async def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "send-button":
            self.send_message()

    def send_message(self) -> None:
        input_widget = self.query_one("#message-input", Input)
        message_text = input_widget.value.strip()
        
        if not message_text:
            return
            
        # Disable inputs while processing
        input_widget.disabled = True
        self.query_one("#send-button", Button).disabled = True
        
        # Add user message to history
        chat_history = self.query_one("#chat-history", VerticalScroll)
        chat_history.mount(ChatMessage(message_text, is_user=True))
        
        # Clear input
        input_widget.value = ""
        chat_history.scroll_end(animate=True)
        
        # Process in background
        self.process_agent_response(message_text)
        
    @work(exclusive=True)
    async def process_agent_response(self, user_msg: str) -> None:
        """Process the message through the LangChain agent asynchronously with streaming."""
        if not self.agent_executor:
            self.show_error("Agent is not initialized.")
            self.re_enable_inputs()
            return
            
        import logging
        logger = logging.getLogger(__name__)
        logger.info(f"Starting async streaming agent processing for message: {user_msg}")
            
        try:
            # Create an empty message bubble for the agent first
            chat_history = self.query_one("#chat-history", VerticalScroll)
            agent_msg_widget = ChatMessage("", is_user=False)
            chat_history.mount(agent_msg_widget)
            chat_history.scroll_end(animate=True)

            logger.info("Calling agent_executor.astream_events()...")
            
            # Iterate through the LangGraph event stream
            async for event in self.agent_executor.astream_events({"input": user_msg}):
                kind = event["event"]
                
                # Check for token streaming events from the chat model
                if kind == "on_chat_model_stream":
                    content = event["data"]["chunk"].content
                    if content:
                        # Append the token to the widget
                        agent_msg_widget.append_text(content)
                        chat_history.scroll_end(animate=False)
                        
                # Optional: You can also intercept tool calls here and show a "using tool X..." indicator
                elif kind == "on_tool_start":
                    tool_name = event["name"]
                    agent_msg_widget.append_text(f"\n\n*🛠️ Running tool: `{tool_name}`...*\n\n")
                    chat_history.scroll_end(animate=False)
                    
            logger.info("Agent streaming finished.")
            
        except Exception as e:
            logger.error(f"Error during agent invocation: {e}", exc_info=True)
            self.show_error(f"Error generating response: {e}")
        finally:
            logger.info("Agent processing finished, re-enabling inputs.")
            self.re_enable_inputs()

    def add_agent_message(self, text: str):
        chat_history = self.query_one("#chat-history", VerticalScroll)
        chat_history.mount(ChatMessage(text, is_user=False))
        chat_history.scroll_end(animate=True)

    def re_enable_inputs(self):
        self.query_one("#message-input", Input).disabled = False
        self.query_one("#send-button", Button).disabled = False
        self.query_one("#message-input", Input).focus()
