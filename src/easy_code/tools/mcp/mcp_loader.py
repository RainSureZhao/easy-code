import logging
from contextlib import asynccontextmanager
from typing import List, Optional, AsyncGenerator

from langchain_core.tools import BaseTool
from easy_code.config import get_config

logger = logging.getLogger(__name__)

@asynccontextmanager
async def mcp_tools_context(config_path: Optional[str] = None) -> AsyncGenerator[List[BaseTool], None]:
    """
    An asynchronous context manager used to load all MCP tools configured in config.yaml,
    and automatically clean up connections when leaving the context.
    
    Usage example:
        async with mcp_tools_context() as mcp_tools:
            agent = create_coding_agent(custom_tools=mcp_tools)
            await agent.ainvoke({"input": "..."})
    """
    try:
        from mcp import StdioServerParameters
        from langchain_mcp_adapters.client import MultiServerMCPClient
        from langchain_mcp_adapters.tools import load_mcp_tools
    except ImportError:
        logger.warning("langchain-mcp-adapters is not installed. Returning empty tools.")
        yield []
        return

    config = get_config("mcp.servers", config_path=config_path)
    # get_config returns a dict like {'mcp.servers': {...}}
    servers_config = config.get("mcp.servers")
    if not servers_config or not isinstance(servers_config, dict):
        logger.info("No MCP servers configured in config.yaml.")
        yield []
        return

    # Pass the servers_config directly to MultiServerMCPClient
    # The client internally handles the 'transport' (stdio, sse, streamable_http, etc.) and instantiates appropriately.
    client = MultiServerMCPClient(servers_config)
    try:
        # Get tools converted to LangChain BaseTool format from all connected servers
        mcp_tools = await client.get_tools()
        logger.info(f"Successfully loaded {len(mcp_tools)} MCP tools.")
        
        # Yield the tools for use within the context
        yield mcp_tools
        
    except Exception as e:
        logger.error(f"Error managing MCP context: {e}")
        yield []
    finally:
        # Clean up all connections
        # For each connected server, close the session
        for server_name, connection in client.connections.items():
            if hasattr(connection, 'close'):
                try:
                    await connection.close()
                except Exception:
                    pass
            elif hasattr(connection, 'aclose'):
                try:
                    await connection.aclose()
                except Exception:
                    pass

