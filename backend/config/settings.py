import os

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')
    DATABASE_URL = os.environ.get('DATABASE_URL', 'sqlite:///chat.db')
    INSFORGE_PROJECT_ID = os.environ.get('INSFORGE_PROJECT_ID', '')
    INSFORGE_API_KEY = os.environ.get('INSFORGE_API_KEY', '')
    
    # Socket.IO settings
    CORS_ORIGINS = os.environ.get('CORS_ORIGINS', '*').split(',')
    ASYNC_MODE = 'eventlet'
