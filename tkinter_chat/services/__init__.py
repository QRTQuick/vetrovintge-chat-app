"""
Services for the chat application.
Converted from Dart services (chat_service, user_service, auth_service, etc.)
"""
import json
import uuid
from datetime import datetime
from typing import Optional, Callable
from pathlib import Path

from ..models import UserModel, MessageModel, ChatModel, MessageType, MessageStatus


class StorageService:
    """Local storage service for persisting data."""
    
    def __init__(self, storage_path: str = "./chat_data"):
        self.storage_path = Path(storage_path)
        self.storage_path.mkdir(parents=True, exist_ok=True)
        
        self.users_file = self.storage_path / "users.json"
        self.chats_file = self.storage_path / "chats.json"
        self.messages_file = self.storage_path / "messages.json"
        self.current_user_file = self.storage_path / "current_user.json"
        
        # Initialize files if they don't exist
        self._init_storage()
    
    def _init_storage(self):
        """Initialize storage files."""
        if not self.users_file.exists():
            self.users_file.write_text("[]")
        if not self.chats_file.exists():
            self.chats_file.write_text("[]")
        if not self.messages_file.exists():
            self.messages_file.write_text("[]")
        if not self.current_user_file.exists():
            self.current_user_file.write_text("null")
    
    def _read_json(self, file_path: Path) -> list | dict | None:
        """Read JSON from file."""
        try:
            content = file_path.read_text()
            return json.loads(content)
        except (json.JSONDecodeError, FileNotFoundError):
            return None
    
    def _write_json(self, file_path: Path, data: list | dict):
        """Write JSON to file."""
        file_path.write_text(json.dumps(data, indent=2))
    
    # User operations
    def get_all_users(self) -> list[UserModel]:
        """Get all users."""
        data = self._read_json(self.users_file) or []
        return [UserModel.from_dict(u) for u in data]
    
    def get_user_by_id(self, uid: str) -> Optional[UserModel]:
        """Get user by ID."""
        users = self.get_all_users()
        for user in users:
            if user.uid == uid:
                return user
        return None
    
    def get_user_by_phone(self, phone: str) -> Optional[UserModel]:
        """Get user by phone number."""
        users = self.get_all_users()
        for user in users:
            if user.phone == phone:
                return user
        return None
    
    def save_user(self, user: UserModel):
        """Save or update a user."""
        users = self.get_all_users()
        # Remove existing user with same uid or phone
        users = [u for u in users if u.uid != user.uid and u.phone != user.phone]
        users.append(user)
        self._write_json(self.users_file, [u.to_dict() for u in users])
    
    def update_user_status(self, uid: str, is_online: bool):
        """Update user online status."""
        user = self.get_user_by_id(uid)
        if user:
            user.is_online = is_online
            self.save_user(user)
    
    # Current user operations
    def get_current_user(self) -> Optional[UserModel]:
        """Get current logged-in user."""
        data = self._read_json(self.current_user_file)
        if data:
            return UserModel.from_dict(data)
        return None
    
    def set_current_user(self, user: Optional[UserModel]):
        """Set current logged-in user."""
        if user:
            self._write_json(self.current_user_file, user.to_dict())
        else:
            self.current_user_file.write_text("null")
    
    # Chat operations
    def get_all_chats(self) -> list[ChatModel]:
        """Get all chats."""
        data = self._read_json(self.chats_file) or []
        return [ChatModel.from_dict(c) for c in data]
    
    def get_chat_by_id(self, chat_id: str) -> Optional[ChatModel]:
        """Get chat by ID."""
        chats = self.get_all_chats()
        for chat in chats:
            if chat.chat_id == chat_id:
                return chat
        return None
    
    def get_chat_between_users(self, user1_id: str, user2_id: str) -> Optional[ChatModel]:
        """Get or create chat between two users."""
        chats = self.get_all_chats()
        for chat in chats:
            if user1_id in chat.participants and user2_id in chat.participants:
                return chat
        
        # Create new chat
        chat_id = f"chat_{uuid.uuid4().hex[:8]}"
        chat = ChatModel(
            chat_id=chat_id,
            participants=[user1_id, user2_id],
            last_message_time=datetime.now(),
        )
        self.save_chat(chat)
        return chat
    
    def save_chat(self, chat: ChatModel):
        """Save or update a chat."""
        chats = self.get_all_chats()
        chats = [c for c in chats if c.chat_id != chat.chat_id]
        chats.append(chat)
        self._write_json(self.chats_file, [c.to_dict() for c in chats])
    
    # Message operations
    def get_messages_for_chat(self, chat_id: str) -> list[MessageModel]:
        """Get all messages for a chat."""
        data = self._read_json(self.messages_file) or []
        messages = [MessageModel.from_dict(m) for m in data if m.get('chatId') == chat_id]
        return sorted(messages, key=lambda m: m.timestamp)
    
    def save_message(self, message: MessageModel):
        """Save a message."""
        data = self._read_json(self.messages_file) or []
        data.append(message.to_dict())
        self._write_json(self.messages_file, data)
        
        # Update chat's last message
        chat = self.get_chat_by_id(message.chat_id)
        if chat:
            chat.last_message = message
            chat.last_message_time = message.timestamp
            self.save_chat(chat)
    
    def delete_message(self, message_id: str):
        """Mark a message as deleted."""
        data = self._read_json(self.messages_file) or []
        for msg_data in data:
            if msg_data.get('messageId') == message_id:
                msg_data['isDeleted'] = True
                break
        self._write_json(self.messages_file, data)


class AuthService:
    """Authentication service."""
    
    def __init__(self, storage: StorageService):
        self.storage = storage
        self._otp_cache: dict[str, str] = {}  # phone -> otp
    
    def send_otp(self, phone: str) -> bool:
        """Send OTP to phone number (simulated)."""
        # Generate random 6-digit OTP
        import random
        otp = str(random.randint(100000, 999999))
        self._otp_cache[phone] = otp
        print(f"[SIMULATED OTP] Phone: {phone}, OTP: {otp}")
        return True
    
    def verify_otp(self, phone: str, otp: str) -> bool:
        """Verify OTP."""
        stored_otp = self._otp_cache.get(phone)
        if stored_otp and stored_otp == otp:
            del self._otp_cache[phone]
            return True
        return False
    
    def register_user(self, phone: str, name: str, photo_url: str = "") -> Optional[UserModel]:
        """Register a new user."""
        # Check if user exists
        existing = self.storage.get_user_by_phone(phone)
        if existing:
            return existing
        
        # Create new user
        uid = f"user_{uuid.uuid4().hex[:8]}"
        user = UserModel(
            uid=uid,
            phone=phone,
            name=name,
            photo_url=photo_url,
        )
        self.storage.save_user(user)
        return user
    
    def login_user(self, phone: str) -> Optional[UserModel]:
        """Login user by phone."""
        return self.storage.get_user_by_phone(phone)
    
    def logout(self):
        """Logout current user."""
        self.storage.set_current_user(None)
    
    def get_current_user(self) -> Optional[UserModel]:
        """Get current logged-in user."""
        return self.storage.get_current_user()
    
    def set_current_user(self, user: UserModel):
        """Set current logged-in user."""
        self.storage.set_current_user(user)


class ChatService:
    """Chat service for managing conversations."""
    
    def __init__(self, storage: StorageService):
        self.storage = storage
    
    def get_chats_for_user(self, user_id: str) -> list[ChatModel]:
        """Get all chats for a user."""
        all_chats = self.storage.get_all_chats()
        return [c for c in all_chats if user_id in c.participants]
    
    def get_or_create_chat(self, user1_id: str, user2_id: str) -> ChatModel:
        """Get or create chat between two users."""
        return self.storage.get_chat_between_users(user1_id, user2_id)
    
    def send_message(
        self,
        chat_id: str,
        sender_id: str,
        receiver_id: str,
        content: str,
        message_type: MessageType = MessageType.TEXT,
    ) -> Optional[MessageModel]:
        """Send a message."""
        message_id = f"msg_{uuid.uuid4().hex[:8]}"
        message = MessageModel(
            message_id=message_id,
            chat_id=chat_id,
            sender_id=sender_id,
            receiver_id=receiver_id,
            timestamp=datetime.now(),
            type=message_type,
            content=content,
            status=MessageStatus.SENT,
        )
        self.storage.save_message(message)
        return message
    
    def get_messages(self, chat_id: str) -> list[MessageModel]:
        """Get all messages for a chat."""
        return self.storage.get_messages_for_chat(chat_id)
    
    def delete_message(self, chat_id: str, message_id: str):
        """Delete a message."""
        self.storage.delete_message(message_id)
    
    def search_users(self, query: str, current_user_id: str) -> list[UserModel]:
        """Search for users."""
        all_users = self.storage.get_all_users()
        results = []
        query_lower = query.lower()
        for user in all_users:
            if user.uid == current_user_id:
                continue
            if query_lower in user.name.lower() or query_lower in user.phone:
                results.append(user)
        return results


class PresenceService:
    """Presence service for tracking online status."""
    
    def __init__(self, storage: StorageService):
        self.storage = storage
        self._online_users: set[str] = set()
    
    def update_presence(self, user_id: str, is_online: bool):
        """Update user presence."""
        self.storage.update_user_status(user_id, is_online)
        if is_online:
            self._online_users.add(user_id)
        else:
            self._online_users.discard(user_id)
    
    def is_user_online(self, user_id: str) -> bool:
        """Check if user is online."""
        return user_id in self._online_users
    
    def get_online_users(self) -> set[str]:
        """Get all online users."""
        return self._online_users.copy()
