#!/usr/bin/env python3
import os
import sys

# Add the src directory to the Python path
current_dir = os.path.dirname(os.path.abspath(__file__))
src_dir = os.path.join(current_dir, "src")
if src_dir not in sys.path:
    sys.path.insert(0, src_dir)

from easy_code.ui.app import EasyCodeApp

if __name__ == "__main__":
    app = EasyCodeApp()
    app.run()
