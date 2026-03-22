#!/usr/bin/env python3
import sys
import asyncio
from pathlib import Path

# Add src directory to path
src_path = Path(__file__).parent / "src"
sys.path.insert(0, str(src_path))

from easy_code.tools.mcp.mcp_loader import mcp_tools_context

async def test_mcp_load():
    async with mcp_tools_context() as mcp_tools:
        print(f"Loaded {len(mcp_tools)} MCP tools:")
        for tool in mcp_tools:
            print(f"  - {tool.name}: {tool.description}")

if __name__ == "__main__":
    asyncio.run(test_mcp_load())
