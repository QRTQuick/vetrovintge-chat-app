# VetroVintge Chat - Python Flask Backend

A production-ready real-time chat application backend built with Python and Flask.

## Features

- **User Authentication**: Register, login with JWT tokens
- **Real-time Messaging**: WebSocket support with Socket.IO
- **Direct & Group Chats**: Support for both chat types
- **Message Status**: Read receipts and delivery tracking
- **Typing Indicators**: Real-time typing status
- **User Presence**: Online/offline status
- **User Search**: Find users by username
- **Web Interface**: Complete frontend included

## Tech Stack

- **Backend**: Python 3.x, Flask, Flask-SocketIO
- **Database**: SQLite (development), PostgreSQL (production)
- **Authentication**: JWT (JSON Web Tokens)
- **Real-time**: Socket.IO
- **Frontend**: HTML5, CSS3, Vanilla JavaScript

## Project Structure

```
backend/
├── app/
│   ├── __init__.py          # App factory
│   ├── models.py            # Database models
│   ├── routes/
│   │   ├── auth.py          # Authentication endpoints
│   │   └── chat.py          # Chat endpoints
│   └── socket_handlers.py   # WebSocket event handlers
├── config/
│   ├── __init__.py
│   ├── database.py          # Database configuration
│   └── settings.py          # App settings
├── static/
│   ├── css/
│   │   └── style.css        # Frontend styles
│   └── js/
│       └── app.js           # Frontend JavaScript
├── templates/
│   └── index.html           # Main HTML template
├── tests/
│   └── test_api.py          # API tests
├── main.py                  # Application entry point
├── requirements.txt         # Python dependencies
└── vercel.json             # Vercel deployment config
```

## Installation

### Local Development

1. **Clone the repository**
   ```bash
   cd backend
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set environment variables**
   ```bash
   export SECRET_KEY=your-secret-key-here
   export DATABASE_URL=sqlite:///chat.db
   ```

5. **Run the application**
   ```bash
   python main.py
   ```

6. **Access the app**
   Open http://localhost:5000 in your browser

### Using Insforge (Recommended for PC)

1. **Link your project**
   ```bash
   npx @insforge/cli link --project-id 3b4bec2b-c107-4241-a90e-aa4e98065648
   ```

2. **Start development server**
   ```bash
   npx @insforge/cli dev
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
| PUT | `/api/messages/<id>/read` | Mark as read |
| GET | `/api/chat/users/search` | Search users |
| GET | `/api/chat/users/<id>` | Get user profile |

### WebSocket Events

#### Client → Server
- `authenticate` - Authenticate with JWT token
- `join_chat` - Join a chat room
- `leave_chat` - Leave a chat room
- `typing` - Send typing indicator
- `send_message` - Send a message
- `mark_read` - Mark message as read

#### Server → Client
- `authenticated` - Authentication successful
- `auth_error` - Authentication failed
- `new_message` - New message received
- `user_typing` - User is typing
- `message_read` - Message marked as read
- `user_status_changed` - User online/offline

## Deployment

### Vercel

1. **Install Vercel CLI**
   ```bash
   npm install -g vercel
   ```

2. **Deploy**
   ```bash
   cd backend
   vercel --prod
   ```

3. **Set environment variables**
   - `SECRET_KEY`: Your secret key for JWT
   - `DATABASE_URL`: PostgreSQL connection string

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `SECRET_KEY` | JWT secret key | `dev-secret-key` |
| `DATABASE_URL` | Database connection string | `sqlite:///chat.db` |
| `CORS_ORIGINS` | Allowed CORS origins | `['*']` |
| `PORT` | Server port | `5000` |

## Testing

Run the test suite:

```bash
python -m pytest tests/
```

Or run individual test file:

```bash
python tests/test_api.py
```

## Usage Example

### Register a User

```bash
curl -X POST http://localhost:5000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{"username":"john","email":"john@example.com","password":"password123"}'
```

### Login

```bash
curl -X POST http://localhost:5000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"john@example.com","password":"password123"}'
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
    content: 'Hello!',
    message_type: 'text',
    token: 'your-jwt-token'
  });
});
```

## Security Considerations

- Always use HTTPS in production
- Change the default `SECRET_KEY` to a strong random value
- Implement rate limiting for authentication endpoints
- Validate and sanitize all user inputs
- Use prepared statements to prevent SQL injection
- Enable CORS only for trusted origins in production

## License

MIT License

## Support

For issues and questions, please open an issue on the repository.
