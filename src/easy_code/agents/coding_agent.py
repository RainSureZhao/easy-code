import logging
from typing import Optional, List, Sequence

from langchain.agents import create_agent
from langchain.agents.middleware import SummarizationMiddleware
from langchain_core.messages import SystemMessage
from langchain_core.tools import BaseTool

from easy_code.models import get_langchain_chat_model
from easy_code.tools.filesystem import grep_tool, ls_tool, tree_tool
from easy_code.tools.editor import text_editor_tool
from easy_code.tools.todo_list import todo_write_tool
from easy_code.tools.terminal.bash_terminal import bash_tool

logger = logging.getLogger(__name__)

# System prompt for the ReAct Agent
SYSTEM_PROMPT = """As a ReAct coding agent, interpret user instructions and execute them using the most suitable tool.

## TODO Usage Guidelines 

### When to Use 
Use the `todo_write` tool in these scenarios: 
1. Complex multi-step tasks - When a task requires 3 or more distinct steps or actions 
2. Non-trivial and complex tasks - Tasks that require careful planning or multiple operations 
3. User explicitly requests todo list - When the user directly asks you to use the todo list 
4. User provides multiple tasks - When users provide a list of things to be done (numbered or comma-separated) 
5. The plan may need future revisions or updates based on results from the first few steps. Keeping track of this in a list is helpful. 

### When to Not Use 
It is important to skip using the `todo_write` tool when: 
1. There is only a single, straightforward task 
2. The task is trivial and tracking it provides no benefit 
3. The task can be completed in less than 3 trivial steps 
4. The task is purely conversational or informational
"""

def create_coding_agent(
    config_path: Optional[str] = None, 
    custom_tools: Optional[Sequence[BaseTool]] = None
):
    """
    Create a ReAct Coding Agent equipped with file system operations and text editing capabilities.
    
    Args:
        config_path: Optional path to the configuration file.
        custom_tools: Optional list of custom tools, which must inherit from langchain_core.tools.BaseTool.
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
    
    # 3. Create the agent using create_agent
    # This is the shortcut provided by newer versions of langchain, 
    # building a ReAct Agent on top of langgraph under the hood.
    # We also add a SummarizationMiddleware to manage long context windows.
    agent_executor = create_agent(
        model=llm,
        tools=tools,
        system_prompt=SYSTEM_PROMPT,
        middleware=[
            SummarizationMiddleware(
                # Use the same LLM instance for summarization
                model=llm,
                trigger=("tokens", 20000),
                keep=("messages", 20),
            )
        ]
    )
    
    logger.info(f"Coding Agent successfully created with {len(tools)} tools.")
    return agent_executor
