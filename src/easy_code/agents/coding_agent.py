import logging
from typing import Optional, List, Sequence

from langchain.agents import create_agent
from langchain_core.messages import SystemMessage
from langchain_core.tools import BaseTool

from easy_code.models import get_langchain_chat_model
from easy_code.tools.filesystem import grep_tool, ls_tool, tree_tool
from easy_code.tools.editor import text_editor_tool
from easy_code.tools.todo_list import todo_write_tool
from easy_code.tools.terminal.bash_terminal import bash_tool

logger = logging.getLogger(__name__)

# System prompt for the ReAct Agent
SYSTEM_PROMPT = """You are a helpful and capable ReAct coding agent. Your goal is to interpret user instructions and execute them using the provided tools.

CRITICAL INSTRUCTIONS FOR USING TOOLS:
1. You MUST ALWAYS return a final text response to the user when you have finished a task. Do not endlessly call tools.
2. If the user just says a greeting like "hello", "hi", or asks a simple question, DO NOT CALL ANY TOOLS. Just reply directly in text.
3. If you do use tools, analyze their output, and then you MUST stop calling tools and provide a final textual answer summarizing the result.
4. When writing code, write the final complete code block in your response.

## TODO Usage Guidelines 
### When to Use
Use the `todo_write` tool in these scenarios:
1. Complex multi-step tasks - When a task requires 3 or more distinct steps or actions.
2. Non-trivial and complex tasks - Tasks that require careful planning or multiple operations.
3. User explicitly requests todo list - When the user directly asks you to use the todo list.
4. User provides multiple tasks - When users provide a list of things to be done (numbered or comma-separated).
5. The plan may need future revisions or updates based on results from the first few steps.

### When to Not Use
It is important to skip using the `todo_write` tool when:
1. There is only a single, straightforward task.
2. The task is trivial and tracking it provides no benefit.
3. The task can be completed in less than 3 trivial steps.
4. The task is purely conversational or informational.
"""

def create_coding_agent(
    config_path: Optional[str] = None, 
    custom_tools: Optional[Sequence[BaseTool]] = None
):
    """
    Create a ReAct Coding Agent equipped with file system operations and text editing capabilities.
    """
    # 1. Get the configured LangChain model instance from the models module
    llm = get_langchain_chat_model(config_path=config_path, temperature=0.0)
    
    # 2. Collect all default Tools
    tools: List[BaseTool] = [
        ls_tool,
        tree_tool,
        grep_tool,
        text_editor_tool,
        todo_write_tool,
        bash_tool
    ]
    
    # Append custom tools if provided
    if custom_tools:
        tools.extend(custom_tools)
    
    # 3. Create the agent using langchain.agents.create_agent
    # This is the newly recommended method that replaces langgraph.prebuilt.create_react_agent
    # and properly supports the latest ReAct architecture.
    agent_executor = create_agent(
        model=llm,
        tools=tools,
        system_prompt=SYSTEM_PROMPT
    )
    
    # Wrap the invoke method to return a standard dictionary 
    # to maintain backward compatibility with our UI code
    class AgentWrapper:
        def __init__(self, graph):
            self.graph = graph
            
        def invoke(self, inputs: dict):
            # Convert simple string input to messages format expected by langgraph
            if isinstance(inputs, dict) and "input" in inputs:
                user_msg = inputs["input"]
                messages = [{"role": "user", "content": user_msg}]
            else:
                messages = inputs
                
            # Pass a config with recursion_limit to prevent infinite tool loops.
            # 15 is a safe default for maximum reasoning steps.
            config = {"recursion_limit": 15}
            result = self.graph.invoke({"messages": messages}, config=config)
            
            # Extract the last AI message content to return as "output"
            last_message = result["messages"][-1]
            return {"output": last_message.content}
            
        async def astream_events(self, inputs: dict):
            """Stream the events from the langgraph execution to support UI streaming."""
            if isinstance(inputs, dict) and "input" in inputs:
                user_msg = inputs["input"]
                messages = [{"role": "user", "content": user_msg}]
            else:
                messages = inputs
                
            config = {"recursion_limit": 15}
            
            # Using astream_events from langgraph (v2) to get fine-grained token streams
            async for event in self.graph.astream_events({"messages": messages}, config=config, version="v2"):
                yield event
            
    logger.info(f"Coding Agent successfully created with {len(tools)} tools.")
    return AgentWrapper(agent_executor)
