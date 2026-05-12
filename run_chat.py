#!/usr/bin/env python3
"""
Standalone launcher for the Tkinter Chat Application.
Run this file directly to start the chat application.

Usage:
    python run_chat.py
"""

import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    import tkinter as tk
    from tkinter import messagebox
    
    # Test if tkinter is available
    root = tk.Tk()
    root.withdraw()
    root.destroy()
    
    # Import and run the app
    from tkinter_chat.main import main
    main()
    
except ImportError as e:
    print("=" * 60)
    print("ERROR: Tkinter is not available on this system")
    print("=" * 60)
    print()
    print(f"Error details: {e}")
    print()
    print("To install tkinter, try one of these commands:")
    print()
    print("  Ubuntu/Debian:")
    print("    sudo apt-get install python3-tk")
    print()
    print("  Fedora/RHEL:")
    print("    sudo dnf install python3-tkinter")
    print()
    print("  macOS (with Homebrew):")
    print("    brew install python-tk")
    print()
    print("  Windows:")
    print("    Tkinter should be included with Python installation")
    print("    If not, reinstall Python and ensure 'tcl/tk' is selected")
    print()
    print("=" * 60)
    sys.exit(1)
