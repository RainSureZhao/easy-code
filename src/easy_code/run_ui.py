#!/usr/bin/env python3
"""
Entry point to run the EasyCode Terminal UI.
"""
from easy_code.ui.app import EasyCodeApp

def main():
    app = EasyCodeApp()
    app.run()

if __name__ == "__main__":
    main()
