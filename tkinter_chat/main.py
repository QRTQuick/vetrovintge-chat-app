"""
Main application entry point.
Converted from Dart main.dart to Python Tkinter.
"""
import tkinter as tk
from tkinter import messagebox

from .models import UserModel
from .services import StorageService, AuthService, ChatService, PresenceService
from .screens import AuthScreen, HomeScreen, ChatScreen


class ChatApp:
    """Main chat application class."""
    
    def __init__(self):
        # Setup main window
        self.root = tk.Tk()
        self.root.title("VetroVintge Chat")
        self.root.geometry("400x700")
        self.root.minsize(350, 600)
        
        # Configure style
        self._setup_styles()
        
        # Initialize services
        self.storage = StorageService()
        self.auth_service = AuthService(self.storage)
        self.chat_service = ChatService(self.storage)
        self.presence_service = PresenceService(self.storage)
        
        # Container for screens
        self.container = tk.Frame(self.root)
        self.container.pack(fill=tk.BOTH, expand=True)
        
        # Current screen
        self.current_screen = None
        
        # Check if user is logged in
        self._check_auth_state()
    
    def _setup_styles(self):
        """Setup application styles."""
        # Set background color
        self.root.configure(bg="#ffffff")
        
        # Try to set app icon (if available)
        try:
            # You can add an icon file here
            pass
        except Exception:
            pass
    
    def _check_auth_state(self):
        """Check authentication state and show appropriate screen."""
        user = self.auth_service.get_current_user()
        
        if user:
            self.show_home_screen()
        else:
            self.show_auth_screen()
    
    def show_auth_screen(self):
        """Show authentication screen."""
        # Clear current screen
        if self.current_screen:
            self.current_screen.destroy()
        
        # Create auth screen
        self.current_screen = AuthScreen(
            self.container,
            auth_service=self.auth_service,
            on_auth_complete=self._on_auth_complete,
            bg="#ffffff",
        )
        self.current_screen.pack(fill=tk.BOTH, expand=True)
    
    def show_home_screen(self):
        """Show home screen with chat list."""
        # Clear current screen
        if self.current_screen:
            self.current_screen.destroy()
        
        # Create home screen
        self.current_screen = HomeScreen(
            self.container,
            auth_service=self.auth_service,
            chat_service=self.chat_service,
            presence_service=self.presence_service,
            on_chat_click=self._on_chat_click,
            on_logout=self._on_logout,
            bg="#f5f5f5",
        )
        self.current_screen.pack(fill=tk.BOTH, expand=True)
        
        # Load data
        self.current_screen.load_data()
    
    def show_chat_screen(self, chat_id: str, receiver_id: str, receiver_name: str):
        """Show chat screen."""
        # Clear current screen
        if self.current_screen:
            self.current_screen.destroy()
        
        # Create chat screen
        self.current_screen = ChatScreen(
            self.container,
            chat_id=chat_id,
            receiver_id=receiver_id,
            receiver_name=receiver_name,
            auth_service=self.auth_service,
            chat_service=self.chat_service,
            presence_service=self.presence_service,
            on_back=self._on_chat_back,
            bg="#e5ddd5",
        )
        self.current_screen.pack(fill=tk.BOTH, expand=True)
        
        # Load data
        self.current_screen.load_data()
    
    def _on_auth_complete(self, user: UserModel):
        """Handle authentication completion."""
        print(f"User authenticated: {user.name}")
        self.show_home_screen()
    
    def _on_chat_click(self, chat_id: str, receiver_id: str, receiver_name: str):
        """Handle chat selection."""
        print(f"Opening chat: {receiver_name}")
        self.show_chat_screen(chat_id, receiver_id, receiver_name)
    
    def _on_chat_back(self):
        """Handle back from chat screen."""
        self.show_home_screen()
    
    def _on_logout(self):
        """Handle logout."""
        print("User logged out")
        self.show_auth_screen()
    
    def run(self):
        """Run the application."""
        # Handle window close
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)
        
        # Start main loop
        self.root.mainloop()
    
    def _on_close(self):
        """Handle application close."""
        # Update presence to offline
        user = self.auth_service.get_current_user()
        if user:
            self.presence_service.update_presence(user.uid, False)
        
        # Destroy window
        self.root.destroy()


def main():
    """Main entry point."""
    app = ChatApp()
    app.run()


if __name__ == "__main__":
    main()
