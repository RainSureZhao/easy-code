"""
EasyCode Agent
A ReAct-based coding agent with a modern Terminal UI and filesystem tools.
"""

from easy_code.project import (
    __version__,
    __author__,
    __app_name__,
    get_project_root,
    get_config_path
)

from easy_code.config import ConfigManager
from easy_code.agents.coding_agent import create_coding_agent

__all__ = [
    "__version__",
    "__author__",
    "__app_name__",
    "get_project_root",
    "get_config_path",
    "ConfigManager",
    "create_coding_agent"
]
