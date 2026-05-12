# Tkinter Chat Application

A real-world chat application converted from Dart/Flutter to Python/Tkinter.

## Features

- ✅ User authentication with phone number and OTP (simulated)
- ✅ User profile management
- ✅ One-on-one chat conversations
- ✅ Message history with timestamps
- ✅ Online/offline presence tracking
- ✅ Search users functionality
- ✅ Delete messages
- ✅ Local storage persistence using JSON files

## Project Structure

```
tkinter_chat/
├── main.py           # Application entry point and main app class
├── models/           # Data models
│   └── __init__.py   # UserModel, MessageModel, ChatModel, enums
├── services/         # Business logic services
│   └── __init__.py   # StorageService, AuthService, ChatService, PresenceService
├── screens/          # UI screens
│   └── __init__.py   # AuthScreen, HomeScreen, ChatScreen
└── widgets/          # Reusable UI components
    └── __init__.py   # ChatBubble, MessageInput, ChatListItem
```

## Requirements

- Python 3.9+
- tkinter (usually included with Python)

## Installation

### Install tkinter if not available:

**Ubuntu/Debian:**
```bash
sudo apt-get install python3-tk
```

**Fedora/RHEL:**
```bash
sudo dnf install python3-tkinter
```

**macOS (with Homebrew):**
```bash
brew install python-tk
```

**Windows:**
Tkinter should be included with Python installation. If not, reinstall Python and ensure 'tcl/tk' is selected.

## Usage

Run the application:

```bash
python run_chat.py
```

Or:

```bash
python -m tkinter_chat.main
```

## How It Works

### Authentication Flow
1. Enter phone number
2. Receive simulated OTP (printed to console)
3. Enter OTP to verify
4. Complete profile with name
5. Logged in and taken to home screen

### Chat Features
- Click the 💬 button to search for users
- Select a user to start a chat
- Type messages and press Enter or click ➤ to send
- Messages are stored locally in JSON files
- Delete messages by clicking 🗑️ icon

### Data Storage
All data is stored locally in the `chat_data/` directory:
- `users.json` - User profiles
- `chats.json` - Chat conversations
- `messages.json` - Message history
- `current_user.json` - Currently logged-in user

## Testing Multiple Users

To test chatting between multiple users:

1. Run the app and create User A (e.g., phone: +15551234567)
2. Logout from the menu
3. Run the app again and create User B (e.g., phone: +15559876543)
4. Search for User A and start a chat
5. Send messages
6. Logout and login as User A to see the messages

## Limitations

- **Local Only**: This is a standalone desktop application with local file storage
- **Simulated OTP**: OTP codes are printed to console, not sent via SMS
- **No Real-time Sync**: Changes don't sync across multiple running instances
- **Single Device**: Data is stored locally on one machine

## Migration from Dart/Flutter

This application was converted from a Dart/Flutter mobile app to Python/Tkinter desktop app. The conversion includes:

| Dart/Flutter | Python/Tkinter |
|-------------|----------------|
| `StatefulWidget` | `tk.Frame` classes |
| `Provider/Riverpod` | Service classes with direct injection |
| `Firebase Auth` | Local AuthService with OTP simulation |
| `Firestore` | JSON file storage |
| `Material Design` | Custom Tkinter styling |

## Future Enhancements

- [ ] Add database support (SQLite, PostgreSQL)
- [ ] Implement real WebSocket communication
- [ ] Add group chat support
- [ ] File/image sharing
- [ ] End-to-end encryption
- [ ] Push notifications
- [ ] Better theming and customization

## License

Converted from original Dart/Flutter implementation.
