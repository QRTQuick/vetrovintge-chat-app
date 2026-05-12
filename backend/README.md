# Chat API Backend

A production-ready Flask backend for a real-time chat application with WebSocket support.

## Features

- **User Authentication**: Register, login, JWT-based authentication
- **Real-time Messaging**: WebSocket support using Socket.IO
- **Direct & Group Chats**: Support for both one-on-one and group conversations
- **Message Status**: Read receipts, typing indicators
- **Online Presence**: Real-time user online/offline status
- **RESTful API**: Complete REST API for all operations
- **Database**: SQLAlchemy ORM with SQLite (easily switchable to PostgreSQL)

## Project Structure

```
backend/
├── app/
│   ├── __init__.py          # Application factory
│   ├── models.py            # Database models
│   ├── routes/
│   │   ├── auth.py          # Authentication endpoints
│   │   └── chat.py          # Chat endpoints
│   └── socket_handlers.py   # WebSocket event handlers
├── config/
│   ├── __init__.py
│   ├── settings.py          # Configuration
│   └── database.py          # Database setup
├── migrations/              # Database migrations
├── tests/                   # Test files
├── requirements.txt         # Python dependencies
├── main.py                  # Entry point for Vercel
└── vercel.json              # Vercel configuration
```

## API Endpoints

### Authentication

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/auth/register` | Register new user |
| POST | `/api/auth/login` | Login user |
| GET | `/api/auth/me` | Get current user |
| PUT | `/api/auth/update-profile` | Update profile |

### Chat

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/chat/chats` | Get all chats |
| GET | `/api/chat/chats/<id>` | Get specific chat |
| POST | `/api/chat/chats` | Create new chat |
| GET | `/api/chat/chats/<id>/messages` | Get messages |
| POST | `/api/chat/chats/<id>/messages` | Send message |
| PUT | `/api/chat/messages/<id>/read` | Mark as read |
| GET | `/api/chat/users/search` | Search users |
| GET | `/api/chat/users/<id>` | Get user profile |

### WebSocket Events

#### Client → Server
- `authenticate` - Authenticate connection with JWT token
- `join_chat` - Join a chat room
- `leave_chat` - Leave a chat room
- `typing` - Send typing indicator
- `send_message` - Send a message
- `mark_read` - Mark message as read
- `user_status` - Update user status

#### Server → Client
- `authenticated` - Authentication successful
- `auth_error` - Authentication failed
- `new_message` - New message received
- `message_read` - Message read receipt
- `user_typing` - User typing indicator
- `user_status_changed` - User status update
- `joined_chat` - Joined chat room
- `left_chat` - Left chat room

## Setup & Installation

### Local Development

1. **Install dependencies**:
```bash
cd backend
pip install -r requirements.txt
```

2. **Set environment variables**:
```bash
export SECRET_KEY=your-secret-key
export DATABASE_URL=sqlite:///chat.db
export CORS_ORIGINS=http://localhost:3000,http://localhost:5173
```

3. **Run the application**:
```bash
python app/__init__.py
```

The server will start on `http://localhost:5000`

### Deploy to Vercel

1. **Link with Insforge** (for local development):
```bash
npx @insforge/cli link --project-id 3b4bec2b-c107-4241-a90e-aa4e98065648
```

2. **Deploy to Vercel**:
```bash
vercel deploy --prod
```

## Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `SECRET_KEY` | Secret key for JWT | `dev-secret-key-change-in-production` |
| `DATABASE_URL` | Database connection URL | `sqlite:///chat.db` |
| `CORS_ORIGINS` | Allowed CORS origins (comma-separated) | `*` |
| `PORT` | Server port | `5000` |
| `INSFORGE_PROJECT_ID` | Insforge project ID | - |
| `INSFORGE_API_KEY` | Insforge API key | - |

## Example Usage

### Register a User
```bash
curl -X POST http://localhost:5000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{"username": "john", "email": "john@example.com", "password": "password123"}'
```

### Login
```bash
curl -X POST http://localhost:5000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email": "john@example.com", "password": "password123"}'
```

### Send a Message (WebSocket)
```javascript
const socket = io('http://localhost:5000');

socket.on('connect', () => {
  socket.emit('authenticate', { token: 'your-jwt-token' });
});

socket.on('authenticated', () => {
  socket.emit('send_message', {
    chat_id: 1,
    content: 'Hello, World!',
    token: 'your-jwt-token'
  });
});
```

## Testing

Run tests with pytest:
```bash
pytest tests/
```

## License

MIT
