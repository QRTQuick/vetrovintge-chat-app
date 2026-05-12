"""
Widgets for the chat application.
Converted from Dart widgets (chat_bubble, message_input, chat_list_item).
"""
import tkinter as tk
from tkinter import ttk
from datetime import datetime
from typing import Callable, Optional

from ..models import MessageModel, UserModel, MessageType


class ChatBubble(tk.Frame):
    """Chat bubble widget for displaying a message."""
    
    def __init__(
        self,
        parent,
        message: MessageModel,
        is_current_user: bool,
        on_delete: Optional[Callable[[MessageModel], None]] = None,
        **kwargs
    ):
        super().__init__(parent, **kwargs)
        
        self.message = message
        self.is_current_user = is_current_user
        self.on_delete = on_delete
        
        # Configure colors based on sender
        if is_current_user:
            bg_color = "#dcf8c6"  # Light green for current user
            anchor = "e"
        else:
            bg_color = "#ffffff"  # White for other users
            anchor = "w"
        
        self.configure(bg=bg_color)
        
        # Create message frame
        message_frame = tk.Frame(self, bg=bg_color)
        message_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=3)
        
        # Message content
        if message.is_deleted:
            content_text = "🗑️ This message was deleted"
            content_label = tk.Label(
                message_frame,
                text=content_text,
                bg=bg_color,
                fg="#888888",
                wraplength=250,
                justify="left" if not is_current_user else "right",
            )
        else:
            content_label = tk.Label(
                message_frame,
                text=message.content,
                bg=bg_color,
                fg="#000000",
                wraplength=250,
                justify="left" if not is_current_user else "right",
            )
        content_label.pack(anchor=anchor)
        
        # Timestamp and status
        time_str = message.timestamp.strftime("%H:%M")
        status_icon = ""
        if is_current_user:
            if message.status.value == "read":
                status_icon = " ✓✓"
            elif message.status.value == "delivered":
                status_icon = " ✓✓"
            else:
                status_icon = " ✓"
        
        time_label = tk.Label(
            message_frame,
            text=f"{time_str}{status_icon}",
            bg=bg_color,
            fg="#888888",
            font=("Arial", 8),
        )
        time_label.pack(anchor=anchor)
        
        # Delete button for current user's messages
        if is_current_user and on_delete and not message.is_deleted:
            delete_btn = tk.Label(
                message_frame,
                text="🗑️",
                bg=bg_color,
                cursor="hand2",
                font=("Arial", 10),
            )
            delete_btn.pack(anchor=anchor)
            delete_btn.bind("<Button-1>", lambda e: on_delete(message))


class MessageInput(tk.Frame):
    """Message input widget."""
    
    def __init__(
        self,
        parent,
        on_send: Callable[[], None],
        isLoading: bool = False,
        **kwargs
    ):
        super().__init__(parent, **kwargs)
        self.configure(bg="#f0f0f0")
        
        self.on_send = on_send
        self.isLoading = isLoading
        
        # Input frame
        input_frame = tk.Frame(self, bg="#f0f0f0")
        input_frame.pack(fill=tk.X, padx=10, pady=10)
        
        # Text entry
        self.text_entry = tk.Text(
            input_frame,
            height=1,
            wrap=tk.WORD,
            font=("Arial", 12),
            padx=10,
            pady=8,
        )
        self.text_entry.pack(side=tk.LEFT, fill=tk.X, expand=True)
        self.text_entry.bind("<Return>", self._on_enter_key)
        
        # Send button
        self.send_button = tk.Button(
            input_frame,
            text="➤",
            font=("Arial", 14, "bold"),
            bg="#007bff",
            fg="white",
            activebackground="#0056b3",
            activeforeground="white",
            relief=tk.FLAT,
            padx=15,
            pady=5,
            command=self._send_message,
        )
        self.send_button.pack(side=tk.RIGHT, padx=(5, 0))
        
        if self.isLoading:
            self.send_button.config(state=tk.DISABLED, text="⏳")
    
    def _on_enter_key(self, event):
        """Handle Enter key press."""
        if not event.state & 0x1:  # Check if Shift is not pressed
            self._send_message()
            return "break"  # Prevent newline
        return None
    
    def _send_message(self):
        """Send message."""
        if self.isLoading:
            return
        
        message = self.text_entry.get("1.0", tk.END).strip()
        if message:
            self.text_entry.delete("1.0", tk.END)
            self.on_send()
    
    def get_message(self) -> str:
        """Get current message text."""
        return self.text_entry.get("1.0", tk.END).strip()
    
    def clear(self):
        """Clear the input field."""
        self.text_entry.delete("1.0", tk.END)
    
    def set_loading(self, loading: bool):
        """Set loading state."""
        self.isLoading = loading
        if loading:
            self.send_button.config(state=tk.DISABLED, text="⏳")
        else:
            self.send_button.config(state=tk.NORMAL, text="➤")


class ChatListItem(tk.Frame):
    """Chat list item widget for displaying a chat preview."""
    
    def __init__(
        self,
        parent,
        user: UserModel,
        last_message: Optional[str] = None,
        last_message_time: Optional[datetime] = None,
        unread_count: int = 0,
        on_click: Optional[Callable[[], None]] = None,
        **kwargs
    ):
        super().__init__(parent, **kwargs)
        self.configure(bg="#ffffff")
        
        self.user = user
        self.on_click = on_click
        
        # Main frame with border
        main_frame = tk.Frame(self, bg="#ffffff")
        main_frame.pack(fill=tk.X, padx=10, pady=5)
        
        # Avatar
        avatar_frame = tk.Frame(main_frame, bg="#e0e0e0", width=50, height=50)
        avatar_frame.pack(side=tk.LEFT, padx=(0, 10))
        avatar_frame.pack_propagate(False)
        
        initial = user.name[0].upper() if user.name else "?"
        avatar_label = tk.Label(
            avatar_frame,
            text=initial,
            bg="#007bff",
            fg="white",
            font=("Arial", 18, "bold"),
            width=3,
            height=2,
        )
        avatar_label.place(relx=0.5, rely=0.5, anchor=tk.CENTER)
        
        # Info frame
        info_frame = tk.Frame(main_frame, bg="#ffffff")
        info_frame.pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        # Name and time row
        name_time_frame = tk.Frame(info_frame, bg="#ffffff")
        name_time_frame.pack(fill=tk.X)
        
        name_label = tk.Label(
            name_time_frame,
            text=user.name,
            bg="#ffffff",
            fg="#000000",
            font=("Arial", 14, "bold"),
            anchor="w",
        )
        name_label.pack(side=tk.LEFT)
        
        if last_message_time:
            time_str = last_message_time.strftime("%H:%M")
            time_label = tk.Label(
                name_time_frame,
                text=time_str,
                bg="#ffffff",
                fg="#888888",
                font=("Arial", 10),
            )
            time_label.pack(side=tk.RIGHT)
        
        # Last message
        if last_message:
            msg_label = tk.Label(
                info_frame,
                text=last_message[:50] + ("..." if len(last_message) > 50 else ""),
                bg="#ffffff",
                fg="#888888",
                font=("Arial", 11),
                anchor="w",
            )
            msg_label.pack(anchor="w")
        
        # Unread badge
        if unread_count > 0:
            badge = tk.Label(
                info_frame,
                text=str(unread_count),
                bg="#ff4444",
                fg="white",
                font=("Arial", 10, "bold"),
                padx=8,
                pady=2,
            )
            badge.pack(anchor="e")
        
        # Separator
        separator = ttk.Separator(self, orient=tk.HORIZONTAL)
        separator.pack(fill=tk.X, side=tk.BOTTOM)
        
        # Click handler
        if on_click:
            for widget in [main_frame, avatar_frame, info_frame, name_label]:
                widget.bind("<Button-1>", lambda e: on_click())
                widget.config(cursor="hand2")


class TypingIndicator(tk.Label):
    """Typing indicator widget."""
    
    def __init__(self, parent, typing_users: list[str], **kwargs):
        default_kwargs = {
            "text": f"{', '.join(typing_users)} is typing...",
            "bg": "#f0f0f0",
            "fg": "#888888",
            "font": ("Arial", 10, "italic"),
            "pady": 5,
        }
        default_kwargs.update(kwargs)
        super().__init__(parent, **default_kwargs)
        
        if not typing_users:
            self.configure(text="")
