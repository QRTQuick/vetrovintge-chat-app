# VetroVintge Chat - Quick Start Guide

## Overview

This is a complete real-world chat application built with **Python and Flask** for the backend, featuring:

- ✅ User authentication (register/login)
- ✅ Real-time messaging with WebSocket (Socket.IO)
- ✅ Direct and group chats
- ✅ Typing indicators
- ✅ Online/offline presence
- ✅ Message history
- ✅ User search
- ✅ Beautiful web interface
- ✅ Ready for Vercel deployment

## Project Structure

```
/workspace/
├── backend/                    # Python Flask Backend
│   ├── app/
│   │   ├── __init__.py        # App factory with web routes
│   │   ├── models.py          # Database models (User, Chat, Message)
│   │   ├── routes/
│   │   │   ├── auth.py        # Authentication API
│   │   │   └── chat.py        # Chat API
│   │   └── socket_handlers.py # WebSocket event handlers
│   ├── config/
│   │   ├── database.py        # SQLAlchemy setup
│   │   └── settings.py        # Configuration
│   ├── static/
│   │   ├── css/style.css      # Frontend styles
│   │   └── js/app.js          # Frontend JavaScript
│   ├── templates/
│   │   └── index.html         # Main web interface
│   ├── tests/
│   │   └── test_api.py        # API tests
│   ├── main.py                # Entry point
│   ├── requirements.txt       # Dependencies
│   └── vercel.json           # Vercel config
└── lib/                       # Legacy Flutter/Dart code (can be removed)
```

## Quick Start

### Option 1: Local Development with Insforge (Recommended for PC)

1. **Link your project to Insforge:**
   ```bash
   npx @insforge/cli link --project-id 3b4bec2b-c107-4241-a90e-aa4e98065648
   ```

2. **Start the development server:**
   ```bash
   cd /workspace/backend
   npx @insforge/cli dev
   ```

3. **Open your browser:**
   Navigate to http://localhost:5000

### Option 2: Traditional Python Setup

1. **Navigate to backend:**
   ```bash
   cd /workspace/backend
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set environment variables:**
   ```bash
   export SECRET_KEY=your-secret-key-here
   export DATABASE_URL=sqlite:///chat.db
   ```

4. **Run the server:**
   ```bash
   python main.py
   ```

5. **Open your browser:**
   Navigate to http://localhost:5000

### Option 3: Deploy to Vercel

1. **Install Vercel CLI:**
   ```bash
   npm install -g vercel
   ```

2. **Deploy:**
   ```bash
   cd /workspace/backend
   vercel --prod
   ```

3. **Set environment variables in Vercel dashboard:**
   - `SECRET_KEY`: A strong random secret
   - `DATABASE_URL`: PostgreSQL connection string

## Testing the Application

### Test Registration & Login

```bash
# Register first user
curl -X POST http://localhost:5000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{"username":"alice","email":"alice@example.com","password":"password123"}'

# Register second user
curl -X POST http://localhost:5000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{"username":"bob","email":"bob@example.com","password":"password123"}'

# Login as alice
TOKEN=$(curl -s -X POST http://localhost:5000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"alice@example.com","password":"password123"}' | \
  python -c "import sys,json; print(json.load(sys.stdin)['token'])")

echo "Alice's token: $TOKEN"
```

### Test Chat Creation

```bash
# Create a chat between alice and bob
curl -X POST http://localhost:5000/api/chat/chats \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TOKEN" \
  -d '{"participant_ids":[2],"is_group":false}'

# Send a message
curl -X POST http://localhost:5000/api/chat/chats/1/messages \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TOKEN" \
  -d '{"content":"Hello Bob!","message_type":"text"}'

# Get messages
curl http://localhost:5000/api/chat/chats/1/messages \
  -H "Authorization: Bearer $TOKEN"
```

## API Endpoints

### Authentication
- `POST /api/auth/register` - Register new user
- `POST /api/auth/login` - Login
- `GET /api/auth/me` - Get current user
- `PUT /api/auth/update-profile` - Update profile

### Chat
- `GET /api/chat/chats` - List all chats
- `POST /api/chat/chats` - Create new chat
- `GET /api/chat/chats/<id>` - Get specific chat
- `GET /api/chat/chats/<id>/messages` - Get messages (paginated)
- `POST /api/chat/chats/<id>/messages` - Send message
- `PUT /api/messages/<id>/read` - Mark as read
- `GET /api/chat/users/search?q=<query>` - Search users

### WebSocket Events

**Client → Server:**
- `authenticate` - Authenticate with JWT
- `join_chat` - Join chat room
- `send_message` - Send message
- `typing` - Typing indicator
- `mark_read` - Mark message as read

**Server → Client:**
- `authenticated` - Auth success
- `new_message` - New message received
- `user_typing` - User typing status
- `message_read` - Read receipt
- `user_status_changed` - Online/offline

## Features Demonstrated

✅ **Full Authentication System**
- User registration with validation
- Secure password hashing (bcrypt)
- JWT token-based authentication
- Protected routes

✅ **Real-time Communication**
- WebSocket integration with Socket.IO
- Instant message delivery
- Typing indicators
- Presence tracking (online/offline)

✅ **Chat Functionality**
- Direct messages (1-on-1)
- Group chats support
- Message history with pagination
- Read receipts
- Message timestamps

✅ **Modern Web Interface**
- Responsive design
- Clean, modern UI
- Real-time updates
- User search
- Chat list management

✅ **Production Ready**
- Error handling
- CORS configuration
- Vercel deployment ready
- Environment variable support
- Database migrations support

## Next Steps

1. **Customize the UI**: Edit `/workspace/backend/static/css/style.css` and `/workspace/backend/templates/index.html`

2. **Add more features**:
   - File/image uploads
   - Voice/video calls
   - Message reactions
   - End-to-end encryption

3. **Deploy to production**:
   - Set up PostgreSQL database
   - Configure environment variables
   - Deploy to Vercel

4. **Scale**:
   - Add Redis for WebSocket scaling
   - Implement message queue
   - Add CDN for static assets

## Support

For issues or questions:
- Check the README.md in `/workspace/backend/README.md`
- Review the API documentation above
- Test endpoints using the curl examples provided

---

**Note**: The `/workspace/lib/` directory contains legacy Flutter/Dart code that was converted to this Python/Flask implementation. You can safely remove it if you don't need it.
