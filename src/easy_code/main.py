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
from easy_code.project import __version__, __app_name__, ensure_directories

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
    return parser.parse_args()

def main():
    """Main entry point for the EasyCode Agent application."""
    args = parse_args()
    
    # Ensure necessary project directories exist (e.g., logs)
    ensure_directories()

    if args.debug:
        print(f"Starting {__app_name__} in debug mode...")
        # Future: configure debug logging here

    # Initialize and run the Textual UI
    app = EasyCodeApp()
    app.run()

if __name__ == "__main__":
    main()
