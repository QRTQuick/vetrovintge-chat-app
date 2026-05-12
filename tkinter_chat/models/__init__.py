"""
Data models for the chat application.
Converted from Dart UserModel and MessageModel.
"""
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Optional


class MessageType(Enum):
    TEXT = "text"
    IMAGE = "image"
    FILE = "file"


class MessageStatus(Enum):
    SENT = "sent"
    DELIVERED = "delivered"
    READ = "read"


@dataclass
class UserModel:
    """User model representing a chat user."""
    uid: str
    phone: str
    name: str
    photo_url: str = ""
    status: str = ""
    is_online: bool = False

    def to_dict(self) -> dict:
        """Convert user to dictionary."""
        return {
            'uid': self.uid,
            'phone': self.phone,
            'name': self.name,
            'photoUrl': self.photo_url,
            'status': self.status,
            'isOnline': self.is_online,
        }

    @classmethod
    def from_dict(cls, data: dict) -> 'UserModel':
        """Create user from dictionary."""
        return cls(
            uid=data.get('uid', ''),
            phone=data.get('phone', ''),
            name=data.get('name', ''),
            photo_url=data.get('photoUrl', ''),
            status=data.get('status', ''),
            is_online=data.get('isOnline', False),
        )


@dataclass
class MessageModel:
    """Message model representing a chat message."""
    message_id: str
    chat_id: str
    sender_id: str
    receiver_id: str
    timestamp: datetime
    type: MessageType = MessageType.TEXT
    content: str = ""
    status: MessageStatus = MessageStatus.SENT
    is_deleted: bool = False

    def to_dict(self) -> dict:
        """Convert message to dictionary."""
        return {
            'messageId': self.message_id,
            'chatId': self.chat_id,
            'senderId': self.sender_id,
            'receiverId': self.receiver_id,
            'timestamp': self.timestamp.isoformat(),
            'type': self.type.value,
            'content': self.content,
            'status': self.status.value,
            'isDeleted': self.is_deleted,
        }

    @classmethod
    def from_dict(cls, data: dict) -> 'MessageModel':
        """Create message from dictionary."""
        timestamp = data.get('timestamp')
        if isinstance(timestamp, str):
            timestamp = datetime.fromisoformat(timestamp)
        elif isinstance(timestamp, datetime):
            pass
        else:
            timestamp = datetime.now()

        type_str = data.get('type', 'text')
        try:
            msg_type = MessageType(type_str)
        except ValueError:
            msg_type = MessageType.TEXT

        status_str = data.get('status', 'sent')
        try:
            status = MessageStatus(status_str)
        except ValueError:
            status = MessageStatus.SENT

        return cls(
            message_id=data.get('messageId', ''),
            chat_id=data.get('chatId', ''),
            sender_id=data.get('senderId', ''),
            receiver_id=data.get('receiverId', ''),
            timestamp=timestamp,
            type=msg_type,
            content=data.get('content', ''),
            status=status,
            is_deleted=data.get('isDeleted', False),
        )


@dataclass
class ChatModel:
    """Chat model representing a conversation."""
    chat_id: str
    participants: list[str] = field(default_factory=list)
    last_message: Optional[MessageModel] = None
    last_message_time: Optional[datetime] = None
    unread_count: int = 0

    def to_dict(self) -> dict:
        """Convert chat to dictionary."""
        return {
            'chatId': self.chat_id,
            'participants': self.participants,
            'lastMessage': self.last_message.to_dict() if self.last_message else None,
            'lastMessageTime': self.last_message_time.isoformat() if self.last_message_time else None,
            'unreadCount': self.unread_count,
        }

    @classmethod
    def from_dict(cls, data: dict) -> 'ChatModel':
        """Create chat from dictionary."""
        last_message = None
        if data.get('lastMessage'):
            last_message = MessageModel.from_dict(data['lastMessage'])

        last_message_time = None
        if data.get('lastMessageTime'):
            last_message_time = datetime.fromisoformat(data['lastMessageTime'])

        return cls(
            chat_id=data.get('chatId', ''),
            participants=data.get('participants', []),
            last_message=last_message,
            last_message_time=last_message_time,
            unread_count=data.get('unreadCount', 0),
        )
