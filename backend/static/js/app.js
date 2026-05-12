// Chat Application Frontend JavaScript

let socket = null;
let token = localStorage.getItem('token');
let currentUser = null;
let currentChatId = null;
let typingTimeout = null;

// API Base URL (adjust for production)
const API_BASE = window.location.origin;

// Initialize app
document.addEventListener('DOMContentLoaded', () => {
    initializeEventListeners();
    if (token) {
        validateTokenAndConnect();
    }
});

// Initialize event listeners
function initializeEventListeners() {
    // Auth form switching
    document.getElementById('show-register').addEventListener('click', (e) => {
        e.preventDefault();
        document.getElementById('login-form').style.display = 'none';
        document.getElementById('register-form').style.display = 'block';
    });

    document.getElementById('show-login').addEventListener('click', (e) => {
        e.preventDefault();
        document.getElementById('register-form').style.display = 'none';
        document.getElementById('login-form').style.display = 'block';
    });

    // Login form
    document.getElementById('login-form-element').addEventListener('submit', handleLogin);

    // Register form
    document.getElementById('register-form-element').addEventListener('submit', handleRegister);

    // Logout
    document.getElementById('logout-btn').addEventListener('click', handleLogout);

    // User search
    document.getElementById('user-search').addEventListener('input', handleUserSearch);

    // Message input
    document.getElementById('message-input').addEventListener('keypress', (e) => {
        if (e.key === 'Enter') {
            sendMessage();
        } else {
            handleTyping();
        }
    });

    // Send message button
    document.getElementById('send-message-btn').addEventListener('click', sendMessage);
}

// Handle login
async function handleLogin(e) {
    e.preventDefault();
    
    const email = document.getElementById('login-email').value;
    const password = document.getElementById('login-password').value;

    try {
        const response = await fetch(`${API_BASE}/api/auth/login`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ email, password })
        });

        const data = await response.json();

        if (response.ok) {
            token = data.token;
            currentUser = data.user;
            localStorage.setItem('token', token);
            showChatScreen();
            connectSocket();
        } else {
            alert(data.error || 'Login failed');
        }
    } catch (error) {
        console.error('Login error:', error);
        alert('An error occurred during login');
    }
}

// Handle register
async function handleRegister(e) {
    e.preventDefault();
    
    const username = document.getElementById('register-username').value;
    const email = document.getElementById('register-email').value;
    const password = document.getElementById('register-password').value;

    try {
        const response = await fetch(`${API_BASE}/api/auth/register`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ username, email, password })
        });

        const data = await response.json();

        if (response.ok) {
            token = data.token;
            currentUser = data.user;
            localStorage.setItem('token', token);
            showChatScreen();
            connectSocket();
        } else {
            alert(data.error || 'Registration failed');
        }
    } catch (error) {
        console.error('Registration error:', error);
        alert('An error occurred during registration');
    }
}

// Handle logout
function handleLogout() {
    localStorage.removeItem('token');
    token = null;
    currentUser = null;
    
    if (socket) {
        socket.disconnect();
        socket = null;
    }
    
    showAuthScreen();
}

// Validate token and connect
async function validateTokenAndConnect() {
    try {
        const response = await fetch(`${API_BASE}/api/auth/me`, {
            headers: {
                'Authorization': `Bearer ${token}`
            }
        });

        if (response.ok) {
            const data = await response.json();
            currentUser = data.user;
            showChatScreen();
            connectSocket();
        } else {
            localStorage.removeItem('token');
            token = null;
        }
    } catch (error) {
        console.error('Token validation error:', error);
        localStorage.removeItem('token');
        token = null;
    }
}

// Show chat screen
function showChatScreen() {
    document.getElementById('auth-screen').style.display = 'none';
    document.getElementById('chat-screen').style.display = 'flex';
    document.getElementById('current-user-name').textContent = currentUser.username;
    loadChats();
}

// Show auth screen
function showAuthScreen() {
    document.getElementById('chat-screen').style.display = 'none';
    document.getElementById('auth-screen').style.display = 'flex';
    document.getElementById('login-form').style.display = 'block';
    document.getElementById('register-form').style.display = 'none';
}

// Connect to Socket.IO
function connectSocket() {
    socket = io(API_BASE, {
        auth: {
            token: token
        }
    });

    socket.on('connect', () => {
        console.log('Connected to socket');
        // Authenticate with socket
        socket.emit('authenticate', { token });
    });

    socket.on('authenticated', (data) => {
        console.log('Authenticated with socket:', data);
    });

    socket.on('auth_error', (data) => {
        console.error('Socket auth error:', data);
    });

    socket.on('new_message', (message) => {
        handleNewMessage(message);
    });

    socket.on('user_typing', (data) => {
        handleUserTyping(data);
    });

    socket.on('message_read', (data) => {
        handleMessageRead(data);
    });

    socket.on('user_status_changed', (data) => {
        handleUserStatusChanged(data);
    });

    socket.on('disconnect', () => {
        console.log('Disconnected from socket');
    });
}

// Load chats
async function loadChats() {
    try {
        const response = await fetch(`${API_BASE}/api/chat/chats`, {
            headers: {
                'Authorization': `Bearer ${token}`
            }
        });

        if (response.ok) {
            const data = await response.json();
            renderChatList(data.chats);
        }
    } catch (error) {
        console.error('Error loading chats:', error);
    }
}

// Render chat list
function renderChatList(chats) {
    const chatList = document.getElementById('chat-list');
    chatList.innerHTML = '';

    if (chats.length === 0) {
        chatList.innerHTML = '<p style="padding: 20px; text-align: center; color: #999;">No chats yet. Search for users to start chatting!</p>';
        return;
    }

    chats.forEach(chat => {
        const chatItem = document.createElement('div');
        chatItem.className = 'chat-item';
        chatItem.dataset.chatId = chat.id;
        
        const lastMessage = chat.last_message ? chat.last_message.content : 'No messages yet';
        const chatName = chat.name || getChatName(chat);
        
        chatItem.innerHTML = `
            <div class="chat-item-name">${escapeHtml(chatName)}</div>
            <div class="chat-item-last-message">${escapeHtml(lastMessage)}</div>
        `;
        
        chatItem.addEventListener('click', () => selectChat(chat));
        chatList.appendChild(chatItem);
    });
}

// Get chat name from participants
function getChatName(chat) {
    // For direct chats, show the other participant's name
    if (!chat.is_group && chat.participants) {
        const otherParticipant = chat.participants.find(p => p.user_id !== currentUser.id);
        if (otherParticipant && otherParticipant.user) {
            return otherParticipant.user.username;
        }
    }
    return 'Chat';
}

// Select chat
async function selectChat(chat) {
    currentChatId = chat.id;
    
    // Update UI
    document.querySelectorAll('.chat-item').forEach(item => {
        item.classList.remove('active');
    });
    document.querySelector(`[data-chat-id="${chat.id}"]`)?.classList.add('active');
    
    document.getElementById('no-chat-selected').style.display = 'none';
    document.getElementById('chat-active').style.display = 'flex';
    
    const chatName = chat.name || getChatName(chat);
    document.getElementById('chat-title').textContent = chatName;
    document.getElementById('chat-status').textContent = 'Online';
    
    // Join chat room
    if (socket) {
        socket.emit('join_chat', { chat_id: chat.id });
    }
    
    // Load messages
    await loadMessages(chat.id);
}

// Load messages
async function loadMessages(chatId) {
    try {
        const response = await fetch(`${API_BASE}/api/chat/chats/${chatId}/messages`, {
            headers: {
                'Authorization': `Bearer ${token}`
            }
        });

        if (response.ok) {
            const data = await response.json();
            renderMessages(data.messages);
        }
    } catch (error) {
        console.error('Error loading messages:', error);
    }
}

// Render messages
function renderMessages(messages) {
    const container = document.getElementById('messages-container');
    container.innerHTML = '';

    messages.forEach(message => {
        const messageDiv = document.createElement('div');
        messageDiv.className = `message ${message.sender_id === currentUser.id ? 'sent' : 'received'}`;
        
        const time = new Date(message.created_at).toLocaleTimeString([], { 
            hour: '2-digit', 
            minute: '2-digit' 
        });
        
        messageDiv.innerHTML = `
            <div class="message-bubble">${escapeHtml(message.content)}</div>
            <div class="message-meta">${time}</div>
        `;
        
        container.appendChild(messageDiv);
    });
    
    // Scroll to bottom
    container.scrollTop = container.scrollHeight;
}

// Send message
function sendMessage() {
    const input = document.getElementById('message-input');
    const content = input.value.trim();
    
    if (!content || !currentChatId) return;
    
    if (socket) {
        socket.emit('send_message', {
            chat_id: currentChatId,
            content: content,
            message_type: 'text',
            token: token
        });
    }
    
    input.value = '';
}

// Handle new message
function handleNewMessage(message) {
    if (message.chat_id !== currentChatId) return;
    
    const container = document.getElementById('messages-container');
    
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${message.sender_id === currentUser.id ? 'sent' : 'received'}`;
    
    const time = new Date(message.created_at).toLocaleTimeString([], { 
        hour: '2-digit', 
        minute: '2-digit' 
    });
    
    messageDiv.innerHTML = `
        <div class="message-bubble">${escapeHtml(message.content)}</div>
        <div class="message-meta">${time}</div>
    `;
    
    container.appendChild(messageDiv);
    container.scrollTop = container.scrollHeight;
    
    // Hide typing indicator
    document.getElementById('typing-indicator').style.display = 'none';
}

// Handle typing
function handleTyping() {
    if (!currentChatId || !socket) return;
    
    socket.emit('typing', {
        chat_id: currentChatId,
        is_typing: true,
        user_id: currentUser.id
    });
    
    clearTimeout(typingTimeout);
    typingTimeout = setTimeout(() => {
        socket.emit('typing', {
            chat_id: currentChatId,
            is_typing: false,
            user_id: currentUser.id
        });
    }, 2000);
}

// Handle user typing
function handleUserTyping(data) {
    if (data.chat_id !== currentChatId) return;
    if (data.user_id === currentUser.id) return;
    
    const indicator = document.getElementById('typing-indicator');
    const span = indicator.querySelector('span');
    
    if (data.is_typing) {
        // Get username from somewhere (could be cached)
        span.textContent = 'Someone';
        indicator.style.display = 'block';
    } else {
        indicator.style.display = 'none';
    }
}

// Handle message read
function handleMessageRead(data) {
    // Update message status in UI
    console.log('Message read:', data);
}

// Handle user status changed
function handleUserStatusChanged(data) {
    // Update online/offline status
    console.log('User status changed:', data);
}

// Handle user search
async function handleUserSearch(e) {
    const query = e.target.value.trim();
    const resultsContainer = document.getElementById('search-results');
    
    if (query.length < 2) {
        resultsContainer.classList.remove('active');
        resultsContainer.innerHTML = '';
        return;
    }
    
    try {
        const response = await fetch(`${API_BASE}/api/chat/users/search?q=${encodeURIComponent(query)}`, {
            headers: {
                'Authorization': `Bearer ${token}`
            }
        });

        if (response.ok) {
            const data = await response.json();
            renderSearchResults(data.users);
        }
    } catch (error) {
        console.error('Search error:', error);
    }
}

// Render search results
function renderSearchResults(users) {
    const resultsContainer = document.getElementById('search-results');
    resultsContainer.innerHTML = '';
    
    if (users.length === 0) {
        resultsContainer.classList.remove('active');
        return;
    }
    
    users.forEach(user => {
        const resultItem = document.createElement('div');
        resultItem.className = 'search-result-item';
        resultItem.innerHTML = `
            <div style="font-weight: 600;">${escapeHtml(user.username)}</div>
            <div style="font-size: 12px; color: #666;">${escapeHtml(user.email)}</div>
        `;
        
        resultItem.addEventListener('click', () => createOrGetChat(user));
        resultsContainer.appendChild(resultItem);
    });
    
    resultsContainer.classList.add('active');
}

// Create or get chat
async function createOrGetChat(user) {
    try {
        const response = await fetch(`${API_BASE}/api/chat/chats`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${token}`
            },
            body: JSON.stringify({
                participant_ids: [user.id],
                is_group: false
            })
        });

        if (response.ok) {
            const data = await response.json();
            document.getElementById('user-search').value = '';
            document.getElementById('search-results').classList.remove('active');
            
            // Reload chats and select the new one
            await loadChats();
            await selectChat(data.chat);
        }
    } catch (error) {
        console.error('Error creating chat:', error);
    }
}

// Utility: Escape HTML
function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

// Close search results when clicking outside
document.addEventListener('click', (e) => {
    if (!e.target.closest('.search-container')) {
        document.getElementById('search-results').classList.remove('active');
    }
});
