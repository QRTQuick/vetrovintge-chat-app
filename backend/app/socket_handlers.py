from flask_socketio import emit, join_room, leave_room
from flask import request
from config.database import db
from app.models import User, Chat, ChatParticipant, Message
from datetime import datetime
import jwt
import os

# Store online users: {user_id: sid}
online_users = {}


def init_socketio_events(socketio):
    @socketio.on('connect')
    def handle_connect():
        print(f'Client connected: {request.sid}')
    
    @socketio.on('disconnect')
    def handle_disconnect():
        print(f'Client disconnected: {request.sid}')
        # Find user by sid and mark as offline
        for user_id, sid in list(online_users.items()):
            if sid == request.sid:
                user = User.query.get(user_id)
                if user:
                    user.is_online = False
                    user.last_seen = datetime.utcnow()
                    db.session.commit()
                del online_users[user_id]
                break
    
    @socketio.on('authenticate')
    def handle_authentication(data):
        token = data.get('token')
        if not token:
            emit('auth_error', {'message': 'No token provided'})
            return
        
        try:
            payload = jwt.decode(token, os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production'), algorithms=['HS256'])
            user_id = payload['user_id']
            
            # Store user connection
            online_users[user_id] = request.sid
            
            # Update user status
            user = User.query.get(user_id)
            if user:
                user.is_online = True
                db.session.commit()
            
            # Join user's personal room
            join_room(f'user_{user_id}')
            
            emit('authenticated', {'user_id': user_id, 'message': 'Successfully authenticated'})
            
            # Get user's chats and join chat rooms
            participants = ChatParticipant.query.filter_by(user_id=user_id).all()
            for participant in participants:
                join_room(f'chat_{participant.chat_id}')
            
        except jwt.ExpiredSignatureError:
            emit('auth_error', {'message': 'Token expired'})
        except jwt.InvalidTokenError:
            emit('auth_error', {'message': 'Invalid token'})
    
    @socketio.on('join_chat')
    def handle_join_chat(data):
        chat_id = data.get('chat_id')
        if chat_id:
            join_room(f'chat_{chat_id}')
            emit('joined_chat', {'chat_id': chat_id})
    
    @socketio.on('leave_chat')
    def handle_leave_chat(data):
        chat_id = data.get('chat_id')
        if chat_id:
            leave_room(f'chat_{chat_id}')
            emit('left_chat', {'chat_id': chat_id})
    
    @socketio.on('typing')
    def handle_typing(data):
        chat_id = data.get('chat_id')
        is_typing = data.get('is_typing', False)
        
        if chat_id:
            emit('user_typing', {
                'chat_id': chat_id,
                'user_id': data.get('user_id'),
                'is_typing': is_typing
            }, room=f'chat_{chat_id}')
    
    @socketio.on('send_message')
    def handle_send_message(data):
        chat_id = data.get('chat_id')
        content = data.get('content')
        message_type = data.get('message_type', 'text')
        
        if not chat_id or not content:
            emit('error', {'message': 'Chat ID and content are required'})
            return
        
        # Get sender from token
        token = data.get('token')
        if not token:
            emit('error', {'message': 'Authentication required'})
            return
        
        try:
            payload = jwt.decode(token, os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production'), algorithms=['HS256'])
            sender_id = payload['user_id']
            
            # Verify user is participant of the chat
            participant = ChatParticipant.query.filter_by(chat_id=chat_id, user_id=sender_id).first()
            if not participant:
                emit('error', {'message': 'Not authorized for this chat'})
                return
            
            # Create message
            message = Message(
                chat_id=chat_id,
                sender_id=sender_id,
                content=content,
                message_type=message_type
            )
            
            # Set receiver_id for direct chats
            chat = Chat.query.get(chat_id)
            if chat and not chat.is_group:
                other_participant = ChatParticipant.query.filter(
                    ChatParticipant.chat_id == chat_id,
                    ChatParticipant.user_id != sender_id
                ).first()
                if other_participant:
                    message.receiver_id = other_participant.user_id
            
            db.session.add(message)
            
            # Update chat updated_at
            chat.updated_at = datetime.utcnow()
            db.session.commit()
            
            # Emit message to all participants
            message_data = message.to_dict()
            emit('new_message', message_data, room=f'chat_{chat_id}')
            
            # Send notification to receiver if offline
            if message.receiver_id and message.receiver_id not in online_users:
                # Could integrate with push notification service here
                pass
                
        except jwt.ExpiredSignatureError:
            emit('error', {'message': 'Token expired'})
        except jwt.InvalidTokenError:
            emit('error', {'message': 'Invalid token'})
        except Exception as e:
            emit('error', {'message': str(e)})
    
    @socketio.on('mark_read')
    def handle_mark_read(data):
        message_id = data.get('message_id')
        
        if not message_id:
            emit('error', {'message': 'Message ID required'})
            return
        
        token = data.get('token')
        if not token:
            emit('error', {'message': 'Authentication required'})
            return
        
        try:
            payload = jwt.decode(token, os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production'), algorithms=['HS256'])
            user_id = payload['user_id']
            
            message = Message.query.get(message_id)
            if not message:
                emit('error', {'message': 'Message not found'})
                return
            
            if message.receiver_id != user_id:
                emit('error', {'message': 'Unauthorized'})
                return
            
            message.is_read = True
            message.read_at = datetime.utcnow()
            db.session.commit()
            
            # Emit read receipt
            emit('message_read', {
                'message_id': message_id,
                'read_at': message.read_at.isoformat()
            }, room=f'chat_{message.chat_id}')
            
        except jwt.ExpiredSignatureError:
            emit('error', {'message': 'Token expired'})
        except jwt.InvalidTokenError:
            emit('error', {'message': 'Invalid token'})
    
    @socketio.on('user_status')
    def handle_user_status(data):
        """Broadcast user online/offline status"""
        user_id = data.get('user_id')
        status = data.get('status')  # 'online' or 'offline'
        
        if user_id and status:
            emit('user_status_changed', {
                'user_id': user_id,
                'is_online': status == 'online'
            }, broadcast=True)
