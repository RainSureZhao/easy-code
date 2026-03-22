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

# Standardized path to the configuration file
DEFAULT_CONFIG_PATH = ROOT_DIR / "config.yaml"

# Standardized path for logging output (if configured)
LOG_DIR = ROOT_DIR / "logs"

def get_project_root() -> Path:
    """Return the absolute path to the project root directory."""
    return ROOT_DIR

def get_config_path() -> Path:
    """Return the absolute path to the default config.yaml file."""
    return DEFAULT_CONFIG_PATH

def ensure_directories():
    """Ensure that necessary project directories exist."""
    LOG_DIR.mkdir(parents=True, exist_ok=True)
