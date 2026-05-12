"""
Tkinter Chat Application
========================

A real-world chat application converted from Dart/Flutter to Python/Tkinter.

Features:
- User authentication with phone number and OTP
- User profile management
- One-on-one chat conversations
- Message history with timestamps
- Online/offline presence tracking
- Search users functionality
- Delete messages
- Local storage persistence

Usage:
------
Run the application:
    python -m tkinter_chat.main

Or run directly:
    python main.py

Project Structure:
------------------
tkinter_chat/
├── main.py           # Application entry point
├── models/           # Data models (User, Message, Chat)
├── services/         # Business logic (Auth, Chat, Storage)
├── screens/          # UI screens (Auth, Home, Chat)
└── widgets/          # Reusable UI components

Requirements:
-------------
- Python 3.9+
- tkinter (usually included with Python)

Notes:
------
- This is a local-only chat application using file-based storage
- OTP is simulated and printed to console during development
- For production, integrate with SMS service and database

"""

__version__ = "1.0.0"
__author__ = "Converted from Dart/Flutter"
