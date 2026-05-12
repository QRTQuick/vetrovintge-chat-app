"""
Screens for the chat application.
Converted from Dart screens (auth_screen, home_screen, chat_screen, splash_screen).
"""
import tkinter as tk
from tkinter import ttk, messagebox
from typing import Optional, Callable

from ..models import UserModel
from ..services import AuthService, ChatService, StorageService, PresenceService


class AuthScreen(tk.Frame):
    """Authentication screen with phone, OTP, and profile steps."""
    
    def __init__(
        self,
        parent,
        auth_service: AuthService,
        on_auth_complete: Callable[[UserModel], None],
        **kwargs
    ):
        super().__init__(parent, **kwargs)
        
        self.auth_service = auth_service
        self.on_auth_complete = on_auth_complete
        
        self.phone = ""
        self.current_page = 0
        
        # Controllers
        self.phone_var = tk.StringVar()
        self.otp_var = tk.StringVar()
        self.name_var = tk.StringVar()
        
        # Setup UI
        self._setup_ui()
    
    def _setup_ui(self):
        """Setup the authentication UI."""
        # Header
        header_frame = tk.Frame(self, bg="#ffffff")
        header_frame.pack(fill=tk.X, padx=20, pady=20)
        
        title_label = tk.Label(
            header_frame,
            text="VetroVintge Chat",
            font=("Arial", 20, "bold"),
            bg="#ffffff",
            fg="#007bff",
        )
        title_label.pack()
        
        # Pages container
        self.pages_frame = tk.Frame(self, bg="#ffffff")
        self.pages_frame.pack(fill=tk.BOTH, expand=True)
        
        # Create pages
        self._create_phone_page()
        self._create_otp_page()
        self._create_profile_page()
        
        # Show first page
        self.show_page(0)
    
    def _create_phone_page(self):
        """Create phone input page."""
        page = tk.Frame(self.pages_frame, bg="#ffffff")
        
        # Icon
        icon_label = tk.Label(
            page,
            text="📱",
            font=("Arial", 60),
            bg="#ffffff",
        )
        icon_label.pack(pady=20)
        
        # Title
        title_label = tk.Label(
            page,
            text="Enter Phone Number",
            font=("Arial", 18, "bold"),
            bg="#ffffff",
        )
        title_label.pack()
        
        # Phone entry
        phone_frame = tk.Frame(page, bg="#ffffff")
        phone_frame.pack(pady=30)
        
        prefix_label = tk.Label(
            phone_frame,
            text="+1 ",
            font=("Arial", 14),
            bg="#ffffff",
        )
        prefix_label.pack(side=tk.LEFT)
        
        phone_entry = tk.Entry(
            phone_frame,
            textvariable=self.phone_var,
            font=("Arial", 14),
            width=20,
        )
        phone_entry.pack(side=tk.LEFT)
        
        # Send button
        send_btn = tk.Button(
            page,
            text="Send OTP",
            font=("Arial", 14),
            bg="#007bff",
            fg="white",
            activebackground="#0056b3",
            command=self._send_otp,
        )
        send_btn.pack(pady=20, fill=tk.X, padx=50)
        
        self.phone_page = page
    
    def _create_otp_page(self):
        """Create OTP verification page."""
        page = tk.Frame(self.pages_frame, bg="#ffffff")
        
        # Icon
        icon_label = tk.Label(
            page,
            text="🔒",
            font=("Arial", 60),
            bg="#ffffff",
        )
        icon_label.pack(pady=20)
        
        # Title
        title_label = tk.Label(
            page,
            text="Verify OTP",
            font=("Arial", 18, "bold"),
            bg="#ffffff",
        )
        title_label.pack()
        
        # Subtitle
        subtitle_label = tk.Label(
            page,
            text="Enter the 6-digit code sent to your phone",
            font=("Arial", 11),
            bg="#ffffff",
            fg="#888888",
        )
        subtitle_label.pack()
        
        # OTP entry
        otp_entry = tk.Entry(
            page,
            textvariable=self.otp_var,
            font=("Arial", 14),
            width=15,
            justify=tk.CENTER,
        )
        otp_entry.pack(pady=30)
        
        # Error label
        self.otp_error_label = tk.Label(
            page,
            text="",
            font=("Arial", 11),
            bg="#ffffff",
            fg="#ff4444",
        )
        self.otp_error_label.pack()
        
        # Verify button
        verify_btn = tk.Button(
            page,
            text="Verify OTP",
            font=("Arial", 14),
            bg="#007bff",
            fg="white",
            activebackground="#0056b3",
            command=self._verify_otp,
        )
        verify_btn.pack(pady=20, fill=tk.X, padx=50)
        
        self.otp_page = page
    
    def _create_profile_page(self):
        """Create profile completion page."""
        page = tk.Frame(self.pages_frame, bg="#ffffff")
        
        # Icon
        icon_label = tk.Label(
            page,
            text="👤",
            font=("Arial", 60),
            bg="#ffffff",
        )
        icon_label.pack(pady=20)
        
        # Title
        title_label = tk.Label(
            page,
            text="Complete Your Profile",
            font=("Arial", 18, "bold"),
            bg="#ffffff",
        )
        title_label.pack()
        
        # Name entry
        name_entry = tk.Entry(
            page,
            textvariable=self.name_var,
            font=("Arial", 14),
            width=30,
        )
        name_entry.pack(pady=30)
        
        # Complete button
        complete_btn = tk.Button(
            page,
            text="Complete Profile",
            font=("Arial", 14),
            bg="#007bff",
            fg="white",
            activebackground="#0056b3",
            command=self._complete_profile,
        )
        complete_btn.pack(pady=20, fill=tk.X, padx=50)
        
        self.profile_page = page
    
    def show_page(self, page_index: int):
        """Show a specific page."""
        self.current_page = page_index
        
        # Hide all pages
        for page in [self.phone_page, self.otp_page, self.profile_page]:
            page.pack_forget()
        
        # Show current page
        if page_index == 0:
            self.phone_page.pack(fill=tk.BOTH, expand=True)
        elif page_index == 1:
            self.otp_page.pack(fill=tk.BOTH, expand=True)
        elif page_index == 2:
            self.profile_page.pack(fill=tk.BOTH, expand=True)
    
    def _send_otp(self):
        """Send OTP to phone number."""
        phone_raw = self.phone_var.get().strip()
        # Clean phone number
        phone = "+1" + "".join(c for c in phone_raw if c.isdigit())
        
        if len(phone) < 10:
            messagebox.showerror("Error", "Please enter a valid phone number")
            return
        
        self.phone = phone
        success = self.auth_service.send_otp(phone)
        
        if success:
            messagebox.showinfo(
                "OTP Sent",
                f"OTP sent to {phone}\n\n(Check console for simulated OTP)"
            )
            self.show_page(1)
        else:
            messagebox.showerror("Error", "Failed to send OTP")
    
    def _verify_otp(self):
        """Verify OTP."""
        otp = self.otp_var.get().strip()
        
        if len(otp) != 6:
            self.otp_error_label.config(text="OTP must be 6 digits")
            return
        
        success = self.auth_service.verify_otp(self.phone, otp)
        
        if success:
            self.otp_error_label.config(text="")
            self.show_page(2)
        else:
            self.otp_error_label.config(text="Invalid OTP. Please try again.")
    
    def _complete_profile(self):
        """Complete profile and login."""
        name = self.name_var.get().strip()
        
        if not name:
            messagebox.showerror("Error", "Please enter your name")
            return
        
        # Register or get existing user
        user = self.auth_service.register_user(self.phone, name)
        
        if user:
            self.auth_service.set_current_user(user)
            self.on_auth_complete(user)
        else:
            messagebox.showerror("Error", "Failed to create user")


class HomeScreen(tk.Frame):
    """Home screen showing chat list."""
    
    def __init__(
        self,
        parent,
        auth_service: AuthService,
        chat_service: ChatService,
        presence_service: PresenceService,
        on_chat_click: Callable[[str, str, str], None],
        on_logout: Callable[[], None],
        **kwargs
    ):
        super().__init__(parent, **kwargs)
        
        self.auth_service = auth_service
        self.chat_service = chat_service
        self.presence_service = presence_service
        self.on_chat_click = on_chat_click
        self.on_logout = on_logout
        
        self.current_user: Optional[UserModel] = None
        
        self._setup_ui()
    
    def _setup_ui(self):
        """Setup the home screen UI."""
        # Header
        header_frame = tk.Frame(self, bg="#ffffff")
        header_frame.pack(fill=tk.X, padx=15, pady=10)
        
        # User info
        user_frame = tk.Frame(header_frame, bg="#ffffff")
        user_frame.pack(side=tk.LEFT)
        
        self.user_label = tk.Label(
            user_frame,
            text="",
            font=("Arial", 16, "bold"),
            bg="#ffffff",
        )
        self.user_label.pack(anchor="w")
        
        self.status_label = tk.Label(
            user_frame,
            text="",
            font=("Arial", 10),
            bg="#ffffff",
            fg="#888888",
        )
        self.status_label.pack(anchor="w")
        
        # Actions
        actions_frame = tk.Frame(header_frame, bg="#ffffff")
        actions_frame.pack(side=tk.RIGHT)
        
        # Search button
        search_btn = tk.Button(
            actions_frame,
            text="🔍",
            font=("Arial", 14),
            bg="#ffffff",
            relief=tk.FLAT,
            command=self._search_users,
        )
        search_btn.pack(side=tk.RIGHT, padx=5)
        
        # Menu button
        menu_btn = tk.Button(
            actions_frame,
            text="⋮",
            font=("Arial", 16),
            bg="#ffffff",
            relief=tk.FLAT,
        )
        menu_btn.pack(side=tk.RIGHT)
        
        # Create menu
        self.menu = tk.Menu(self, tearoff=0)
        self.menu.add_command(label="Settings", command=lambda: None)
        self.menu.add_command(label="Logout", command=self._logout)
        menu_btn.config(command=lambda: self.menu.post(menu_btn.winfo_rootx(), menu_btn.winfo_rooty() + menu_btn.winfo_height()))
        
        # Separator
        separator = ttk.Separator(self, orient=tk.HORIZONTAL)
        separator.pack(fill=tk.X)
        
        # Chat list
        self.chat_list_frame = tk.Frame(self, bg="#f5f5f5")
        self.chat_list_frame.pack(fill=tk.BOTH, expand=True)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(self.chat_list_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Canvas for scrolling
        self.canvas = tk.Canvas(self.chat_list_frame, bg="#f5f5f5", highlightthickness=0)
        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        self.canvas.configure(yscrollcommand=scrollbar.set)
        scrollbar.config(command=self.canvas.yview)
        
        # Frame inside canvas
        self.scrollable_frame = tk.Frame(self.canvas, bg="#f5f5f5")
        self.canvas_window = self.canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        
        self.scrollable_frame.bind("<Configure>", self._on_frame_configure)
        self.canvas.bind("<Configure>", self._on_canvas_configure)
        
        # No chats label
        self.no_chats_label = tk.Label(
            self.scrollable_frame,
            text="No chats yet",
            font=("Arial", 14),
            bg="#f5f5f5",
            fg="#888888",
        )
        self.no_chats_label.pack(pady=50)
        
        # FAB
        self.fab = tk.Button(
            self,
            text="💬",
            font=("Arial", 16),
            bg="#007bff",
            fg="white",
            activebackground="#0056b3",
            relief=tk.FLAT,
            width=3,
            height=2,
            command=self._new_chat,
        )
        self.fab.place(relx=0.9, rely=0.9, anchor=tk.CENTER)
    
    def _on_frame_configure(self, event):
        """Update scroll region when frame changes."""
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))
    
    def _on_canvas_configure(self, event):
        """Adjust window width when canvas changes."""
        self.canvas.itemconfig(self.canvas_window, width=event.width)
    
    def load_data(self):
        """Load user data and chats."""
        self.current_user = self.auth_service.get_current_user()
        
        if self.current_user:
            self.user_label.config(text=self.current_user.name)
            self.status_label.config(text=self.current_user.phone)
            
            # Update presence
            self.presence_service.update_presence(self.current_user.uid, True)
        
        self._load_chats()
    
    def _load_chats(self):
        """Load chat list."""
        if not self.current_user:
            return
        
        # Clear existing items
        for widget in self.scrollable_frame.winfo_children():
            widget.destroy()
        
        # Get chats
        chats = self.chat_service.get_chats_for_user(self.current_user.uid)
        
        if not chats:
            self.no_chats_label = tk.Label(
                self.scrollable_frame,
                text="No chats yet",
                font=("Arial", 14),
                bg="#f5f5f5",
                fg="#888888",
            )
            self.no_chats_label.pack(pady=50)
            return
        
        # Import here to avoid circular imports
        from ..widgets import ChatListItem
        
        for chat in chats:
            # Get other participant
            other_id = next((p for p in chat.participants if p != self.current_user.uid), None)
            if not other_id:
                continue
            
            other_user = self.auth_service.storage.get_user_by_id(other_id)
            if not other_user:
                continue
            
            last_msg = chat.last_message.content if chat.last_message else ""
            
            item = ChatListItem(
                self.scrollable_frame,
                user=other_user,
                last_message=last_msg,
                last_message_time=chat.last_message_time,
                unread_count=chat.unread_count,
                on_click=lambda c=chat, o=other_user: self._on_chat_click(c, o),
            )
            item.pack(fill=tk.X)
    
    def _on_chat_click(self, chat, other_user):
        """Handle chat click."""
        self.on_chat_click(chat.chat_id, other_user.uid, other_user.name)
    
    def _search_users(self):
        """Search for users."""
        # Simple search dialog
        search_win = tk.Toplevel(self)
        search_win.title("Search Users")
        search_win.geometry("400x300")
        
        search_frame = tk.Frame(search_win, bg="#ffffff")
        search_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        search_entry = tk.Entry(search_frame, font=("Arial", 14))
        search_entry.pack(fill=tk.X)
        
        results_frame = tk.Frame(search_frame, bg="#f5f5f5")
        results_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        def search():
            query = search_entry.get().strip()
            if not query or not self.current_user:
                return
            
            results = self.chat_service.search_users(query, self.current_user.uid)
            
            for widget in results_frame.winfo_children():
                widget.destroy()
            
            for user in results:
                btn = tk.Button(
                    results_frame,
                    text=f"{user.name} ({user.phone})",
                    font=("Arial", 12),
                    bg="#ffffff",
                    command=lambda u=user: self._start_chat_with_user(u, search_win),
                )
                btn.pack(fill=tk.X, pady=2)
        
        search_btn = tk.Button(
            search_frame,
            text="Search",
            font=("Arial", 12),
            bg="#007bff",
            fg="white",
            command=search,
        )
        search_btn.pack(fill=tk.X)
    
    def _start_chat_with_user(self, user: UserModel, search_win: tk.Toplevel):
        """Start chat with selected user."""
        search_win.destroy()
        chat = self.chat_service.get_or_create_chat(self.current_user.uid, user.uid)
        self.on_chat_click(chat.chat_id, user.uid, user.name)
    
    def _new_chat(self):
        """Start new chat."""
        self._search_users()
    
    def _logout(self):
        """Logout."""
        if self.current_user:
            self.presence_service.update_presence(self.current_user.uid, False)
        self.auth_service.logout()
        self.on_logout()


class ChatScreen(tk.Frame):
    """Chat screen for messaging."""
    
    def __init__(
        self,
        parent,
        chat_id: str,
        receiver_id: str,
        receiver_name: str,
        auth_service: AuthService,
        chat_service: ChatService,
        presence_service: PresenceService,
        on_back: Callable[[], None],
        **kwargs
    ):
        super().__init__(parent, **kwargs)
        
        self.chat_id = chat_id
        self.receiver_id = receiver_id
        self.receiver_name = receiver_name
        self.auth_service = auth_service
        self.chat_service = chat_service
        self.presence_service = presence_service
        self.on_back = on_back
        
        self.current_user: Optional[UserModel] = None
        self.is_loading = False
        
        self._setup_ui()
    
    def _setup_ui(self):
        """Setup the chat screen UI."""
        # Header
        header_frame = tk.Frame(self, bg="#007bff")
        header_frame.pack(fill=tk.X)
        
        # Back button
        back_btn = tk.Button(
            header_frame,
            text="←",
            font=("Arial", 18, "bold"),
            bg="#007bff",
            fg="white",
            relief=tk.FLAT,
            padx=10,
            command=self.on_back,
        )
        back_btn.pack(side=tk.LEFT)
        
        # Receiver info
        info_frame = tk.Frame(header_frame, bg="#007bff")
        info_frame.pack(side=tk.LEFT, expand=True)
        
        self.receiver_label = tk.Label(
            info_frame,
            text=self.receiver_name,
            font=("Arial", 14, "bold"),
            bg="#007bff",
            fg="white",
            anchor="w",
        )
        self.receiver_label.pack(anchor="w")
        
        self.status_label = tk.Label(
            info_frame,
            text="",
            font=("Arial", 10),
            bg="#007bff",
            fg="#e0e0e0",
            anchor="w",
        )
        self.status_label.pack(anchor="w")
        
        # Messages area
        messages_frame = tk.Frame(self, bg="#e5ddd5")
        messages_frame.pack(fill=tk.BOTH, expand=True)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(messages_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Canvas for scrolling
        self.canvas = tk.Canvas(messages_frame, bg="#e5ddd5", highlightthickness=0)
        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        self.canvas.configure(yscrollcommand=scrollbar.set)
        scrollbar.config(command=self.canvas.yview)
        
        # Frame inside canvas
        self.messages_container = tk.Frame(self.canvas, bg="#e5ddd5")
        self.canvas_window = self.canvas.create_window((0, 0), window=self.messages_container, anchor="nw")
        
        self.messages_container.bind("<Configure>", self._on_frame_configure)
        self.canvas.bind("<Configure>", self._on_canvas_configure)
        
        # Typing indicator
        self.typing_label = tk.Label(
            self,
            text="",
            font=("Arial", 10, "italic"),
            bg="#f0f0f0",
            fg="#888888",
        )
        
        # Message input
        from ..widgets import MessageInput
        self.message_input = MessageInput(
            self,
            on_send=self._send_message,
            isLoading=False,
        )
        self.message_input.pack(fill=tk.X)
    
    def _on_frame_configure(self, event):
        """Update scroll region when frame changes."""
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))
    
    def _on_canvas_configure(self, event):
        """Adjust window width when canvas changes."""
        self.canvas.itemconfig(self.canvas_window, width=event.width)
    
    def load_data(self):
        """Load chat data."""
        self.current_user = self.auth_service.get_current_user()
        
        if self.current_user:
            # Check receiver status
            is_online = self.presence_service.is_user_online(self.receiver_id)
            self.status_label.config(text="Online" if is_online else "Offline")
        
        self._load_messages()
    
    def _load_messages(self):
        """Load messages."""
        # Clear existing messages
        for widget in self.messages_container.winfo_children():
            widget.destroy()
        
        if not self.current_user:
            return
        
        # Get messages
        messages = self.chat_service.get_messages(self.chat_id)
        
        if not messages:
            no_msgs_label = tk.Label(
                self.messages_container,
                text="No messages yet. Start a conversation!",
                font=("Arial", 12),
                bg="#e5ddd5",
                fg="#888888",
            )
            no_msgs_label.pack(pady=50)
            return
        
        # Import here to avoid circular imports
        from ..widgets import ChatBubble
        
        for message in messages:
            is_current = message.sender_id == self.current_user.uid
            
            bubble = ChatBubble(
                self.messages_container,
                message=message,
                is_current_user=is_current,
                on_delete=self._delete_message,
            )
            bubble.pack(fill=tk.X, padx=10, pady=2)
        
        # Scroll to bottom
        self.canvas.after(100, self._scroll_to_bottom)
    
    def _scroll_to_bottom(self):
        """Scroll to bottom of messages."""
        self.canvas.yview_moveto(1.0)
    
    def _send_message(self):
        """Send message."""
        if not self.current_user:
            return
        
        content = self.message_input.get_message()
        if not content.strip():
            return
        
        self.message_input.set_loading(True)
        
        # Send message
        message = self.chat_service.send_message(
            chat_id=self.chat_id,
            sender_id=self.current_user.uid,
            receiver_id=self.receiver_id,
            content=content,
        )
        
        self.message_input.clear()
        self.message_input.set_loading(False)
        
        if message:
            self._load_messages()
    
    def _delete_message(self, message):
        """Delete a message."""
        if messagebox.askyesno("Delete", "Delete this message?"):
            self.chat_service.delete_message(self.chat_id, message.message_id)
            self._load_messages()
