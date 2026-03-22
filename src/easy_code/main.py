import sys
import os
import argparse
from pathlib import Path

# Add src to sys.path if running directly
current_dir = os.path.dirname(os.path.abspath(__file__))
src_dir = os.path.abspath(os.path.join(current_dir, ".."))
if src_dir not in sys.path:
    sys.path.insert(0, src_dir)

from easy_code.ui.app import EasyCodeApp
from easy_code.project import __version__, __app_name__, ensure_directories, generate_default_config, GLOBAL_CONFIG_PATH

def parse_args():
    parser = argparse.ArgumentParser(description=f"{__app_name__} CLI")
    parser.add_argument(
        "--version", 
        action="version", 
        version=f"{__app_name__} v{__version__}"
    )
    parser.add_argument(
        "--debug", 
        action="store_true", 
        help="Enable debug logging"
    )
    parser.add_argument(
        "command",
        nargs="?",
        choices=["init"],
        help="Run a specific command (e.g., 'init' to initialize configuration)"
    )
    return parser.parse_args()

def main():
    """Main entry point for the EasyCode Agent application."""
    args = parse_args()
    
    # Ensure necessary project directories exist (e.g., logs)
    ensure_directories()
    
    # Handle specific commands
    if args.command == "init":
        if generate_default_config():
            print(f"✅ Successfully created default configuration at: {GLOBAL_CONFIG_PATH}")
            print("Please edit this file to add your API key before running 'easycode'.")
        else:
            print(f"ℹ️ Configuration file already exists at: {GLOBAL_CONFIG_PATH}")
        sys.exit(0)

    # Check if config exists, if not, generate and warn user
    if not GLOBAL_CONFIG_PATH.exists() and not Path("config.yaml").exists():
        generate_default_config()
        print(f"⚠️  No configuration found. A default one has been created at: {GLOBAL_CONFIG_PATH}")
        print("Please edit this file to add your API key (llm.api_key), then run 'easycode' again.")
        sys.exit(1)

    if args.debug:
        print(f"Starting {__app_name__} in debug mode...")

    # Initialize and run the Textual UI
    app = EasyCodeApp()
    app.run()

if __name__ == "__main__":
    main()
