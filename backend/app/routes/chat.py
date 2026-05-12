from flask import Blueprint, request, jsonify
from config.database import db
from app.models import User, Chat, ChatParticipant, Message
from app.routes.auth import token_required
from datetime import datetime

chat_bp = Blueprint('chat', __name__, url_prefix='/api/chat')


@chat_bp.route('/chats', methods=['GET'])
@token_required
def get_chats(current_user):
    """Get all chats for the current user"""
    participants = ChatParticipant.query.filter_by(user_id=current_user.id).all()
    chat_ids = [p.chat_id for p in participants]
    
    chats = Chat.query.filter(Chat.id.in_(chat_ids)).order_by(Chat.updated_at.desc()).all()
    
    return jsonify({
        'chats': [{
            **chat.to_dict(),
            'last_message': chat.messages.order_by(Message.created_at.desc()).first().to_dict() if chat.messages.first() else None
        } for chat in chats]
    })


@chat_bp.route('/chats/<int:chat_id>', methods=['GET'])
@token_required
def get_chat(current_user, chat_id):
    """Get a specific chat with messages"""
    participant = ChatParticipant.query.filter_by(chat_id=chat_id, user_id=current_user.id).first()
    
    if not participant:
        return jsonify({'error': 'Chat not found or access denied'}), 404
    
    chat = Chat.query.get(chat_id)
    messages = Message.query.filter_by(chat_id=chat_id).order_by(Message.created_at.asc()).all()
    
    return jsonify({
        'chat': chat.to_dict(),
        'messages': [msg.to_dict() for msg in messages]
    })


@chat_bp.route('/chats', methods=['POST'])
@token_required
def create_chat(current_user):
    """Create a new chat (direct or group)"""
    data = request.get_json()
    
    if not data:
        return jsonify({'error': 'No data provided'}), 400
    
    is_group = data.get('is_group', False)
    participant_ids = data.get('participant_ids', [])
    
    if not is_group and len(participant_ids) != 1:
        return jsonify({'error': 'For direct chat, exactly one participant is required'}), 400
    
    # Check if direct chat already exists
    if not is_group and len(participant_ids) == 1:
        other_user_id = participant_ids[0]
        
        # Find existing chat with both users
        user1_participants = ChatParticipant.query.filter_by(user_id=current_user.id).all()
        user2_participants = ChatParticipant.query.filter_by(user_id=other_user_id).all()
        
        user1_chat_ids = set(p.chat_id for p in user1_participants)
        user2_chat_ids = set(p.chat_id for p in user2_participants)
        
        common_chat_ids = user1_chat_ids.intersection(user2_chat_ids)
        
        for chat_id in common_chat_ids:
            chat = Chat.query.get(chat_id)
            if chat and not chat.is_group:
                return jsonify({'chat': chat.to_dict(), 'message': 'Chat already exists'}), 200
    
    # Create new chat
    chat = Chat(is_group=is_group, name=data.get('name') if is_group else None)
    db.session.add(chat)
    db.session.flush()
    
    # Add current user as participant
    current_user_participant = ChatParticipant(chat_id=chat.id, user_id=current_user.id)
    db.session.add(current_user_participant)
    
    # Add other participants
    for participant_id in participant_ids:
        participant = ChatParticipant(chat_id=chat.id, user_id=participant_id)
        db.session.add(participant)
    
    db.session.commit()
    
    return jsonify({'chat': chat.to_dict(), 'message': 'Chat created successfully'}), 201


@chat_bp.route('/chats/<int:chat_id>/messages', methods=['GET'])
@token_required
def get_messages(current_user, chat_id):
    """Get messages for a specific chat with pagination"""
    participant = ChatParticipant.query.filter_by(chat_id=chat_id, user_id=current_user.id).first()
    
    if not participant:
        return jsonify({'error': 'Chat not found or access denied'}), 404
    
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 50, type=int)
    
    messages = Message.query.filter_by(chat_id=chat_id)\
        .order_by(Message.created_at.desc())\
        .paginate(page=page, per_page=per_page, error_out=False)
    
    return jsonify({
        'messages': [msg.to_dict() for msg in messages.items],
        'total': messages.total,
        'pages': messages.pages,
        'current_page': page
    })


@chat_bp.route('/chats/<int:chat_id>/messages', methods=['POST'])
@token_required
def send_message(current_user, chat_id):
    """Send a message to a chat"""
    participant = ChatParticipant.query.filter_by(chat_id=chat_id, user_id=current_user.id).first()
    
    if not participant:
        return jsonify({'error': 'Chat not found or access denied'}), 404
    
    data = request.get_json()
    
    if not data or not data.get('content'):
        return jsonify({'error': 'Message content is required'}), 400
    
    message = Message(
        chat_id=chat_id,
        sender_id=current_user.id,
        content=data['content'],
        message_type=data.get('message_type', 'text')
    )
    
    # Set receiver_id for direct chats
    chat = Chat.query.get(chat_id)
    if chat and not chat.is_group:
        other_participant = ChatParticipant.query.filter(
            ChatParticipant.chat_id == chat_id,
            ChatParticipant.user_id != current_user.id
        ).first()
        if other_participant:
            message.receiver_id = other_participant.user_id
    
    db.session.add(message)
    
    # Update chat updated_at
    chat.updated_at = datetime.utcnow()
    
    db.session.commit()
    
    return jsonify({
        'message': 'Message sent successfully',
        'message_data': message.to_dict()
    }), 201


@chat_bp.route('/messages/<int:message_id>/read', methods=['PUT'])
@token_required
def mark_message_as_read(current_user, message_id):
    """Mark a message as read"""
    message = Message.query.get(message_id)
    
    if not message:
        return jsonify({'error': 'Message not found'}), 404
    
    # Only the receiver can mark as read
    if message.receiver_id != current_user.id:
        return jsonify({'error': 'Unauthorized'}), 403
    
    message.is_read = True
    message.read_at = datetime.utcnow()
    db.session.commit()
    
    return jsonify({'message': 'Message marked as read'})


@chat_bp.route('/users/search', methods=['GET'])
@token_required
def search_users(current_user):
    """Search for users by username"""
    query = request.args.get('q', '')
    
    if not query:
        return jsonify({'users': []})
    
    users = User.query.filter(
        User.username.ilike(f'%{query}%'),
        User.id != current_user.id
    ).limit(20).all()
    
    return jsonify({'users': [user.to_dict() for user in users]})


@chat_bp.route('/users/<int:user_id>', methods=['GET'])
@token_required
def get_user(current_user, user_id):
    """Get user profile"""
    user = User.query.get(user_id)
    
    if not user:
        return jsonify({'error': 'User not found'}), 404
    
    return jsonify({'user': user.to_dict()})
