"""
Project configuration and metadata for EasyCode Agent.
This module defines standardized paths, versioning, and environment variables.
"""

import os
from pathlib import Path

# --- Project Metadata ---
__version__ = "0.1.0"
__author__ = "EasyCode Team"
__app_name__ = "EasyCode Agent"

# --- Directory Paths ---
# Resolve the base directory of the easy_code package (src/easy_code)
PACKAGE_DIR = Path(__file__).resolve().parent

# Resolve the src directory (src)
SRC_DIR = PACKAGE_DIR.parent

# Resolve the root directory of the project (easy-code)
ROOT_DIR = SRC_DIR.parent

# --- Global User Paths (like Claude Code) ---
USER_HOME = Path.home()
GLOBAL_CONFIG_DIR = USER_HOME / ".easycode"
GLOBAL_CONFIG_PATH = GLOBAL_CONFIG_DIR / "config.yaml"
LOG_DIR = GLOBAL_CONFIG_DIR / "logs"

def get_project_root() -> Path:
    """Return the absolute path to the project root directory."""
    return ROOT_DIR

def get_config_path() -> Path:
    """
    Return the path to the configuration file.
    It checks the local directory first (./config.yaml),
    and falls back to the global config (~/.easycode/config.yaml).
    """
    local_config = Path.cwd() / "config.yaml"
    if local_config.exists():
        return local_config
    return GLOBAL_CONFIG_PATH

def generate_default_config():
    """Generate a default config.yaml in the global directory if it doesn't exist."""
    if not GLOBAL_CONFIG_PATH.exists():
        default_config = """llm:
  api_key: "YOUR_API_KEY_HERE"
  api_base_url: "https://api.openai.com/v1"
  model_name: "gpt-4o"
  timeout: 60.0
  max_retries: 3

logging:
  level: "INFO"
  file: "easy_code.log"

mcp:
  servers: {}
"""
        GLOBAL_CONFIG_PATH.write_text(default_config, encoding="utf-8")
        return True
    return False

def ensure_directories():
    """Ensure that necessary global project directories exist."""
    GLOBAL_CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    LOG_DIR.mkdir(parents=True, exist_ok=True)
