import os
import sys
import asyncio

current_dir = os.path.dirname(os.path.abspath(__file__))
# Navigate up from src/easy_code/tools/mcp to src
src_dir = os.path.abspath(os.path.join(current_dir, "..", "..", ".."))
if src_dir not in sys.path:
    sys.path.append(src_dir)

from easy_code.tools.mcp import mcp_tools_context
from easy_code.agents import create_coding_agent

async def main():
    print("Initializing MCP context...")
    try:
        async with mcp_tools_context() as mcp_tools:
            print(f"Loaded {len(mcp_tools)} MCP tools.")
            for t in mcp_tools:
                print(f" - {t.name}: {t.description}")
            
            # Create agent with MCP tools
            print("\nInitializing Coding Agent with MCP tools...")
            agent_executor = create_coding_agent(custom_tools=mcp_tools)
            
            # Simple prompt to test if the agent can see/use the tools
            # Let's just ask what tools are available, or trigger a specific one if we knew what it was.
            # We'll just ask it what custom tools it has access to.
            user_input = "Please list the names of the custom tools you have access to, especially those from context7 if any."
            print(f"\nUser input: {user_input}")
            print("\n--- Agent Execution ---")
            
            inputs = {"messages": [("user", user_input)]}
            async for chunk in agent_executor.astream(inputs, stream_mode="values"):
                message = chunk["messages"][-1]
                message.pretty_print()
                
    except Exception as e:
        print(f"Error during execution: {e}")

if __name__ == "__main__":
    asyncio.run(main())
