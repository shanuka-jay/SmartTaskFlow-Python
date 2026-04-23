"""
main.py - Smart TaskFlow Entry Point
Run this file to start the application.

Smart TaskFlow - Modern Python To-Do List Management System
Author: Shanuka | Python Individual Project
"""

import sys
import os

# Ensure project directory is in path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from database import initialize_database
from ui import AuthWindow, MainApp


def main():
    """Main entry point for Smart TaskFlow."""
    print("=" * 50)
    print("   Smart TaskFlow - Task Management System")
    print("=" * 50)

    # Step 1: Initialize database (create tables if not exist)
    initialize_database()
    print("[APP] Starting GUI...")

    # Step 2: Show Login/Register window
    # On successful login, open the MainApp window
    AuthWindow(on_login_success=lambda user: MainApp(user))

    print("[APP] Application closed.")


if __name__ == "__main__":
    main()
