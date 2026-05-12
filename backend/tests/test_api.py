import unittest
from app import create_app
from config.database import db
import json
import jwt
from datetime import datetime, timedelta


class BaseTestCase(unittest.TestCase):
    def setUp(self):
        self.app_obj, self.socketio = create_app()
        self.app_obj.config['TESTING'] = True
        self.app_obj.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
        self.app_obj.config['SECRET_KEY'] = 'test-secret-key'
        self.client = self.app_obj.test_client()
        
        with self.app_obj.app_context():
            db.create_all()
    
    def tearDown(self):
        with self.app_obj.app_context():
            db.session.remove()
            db.drop_all()


class AuthTestCase(BaseTestCase):
    def test_register_user(self):
        response = self.client.post('/api/auth/register',
            data=json.dumps({
                'username': 'testuser',
                'email': 'test@example.com',
                'password': 'password123'
            }),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 201)
        data = json.loads(response.data)
        self.assertIn('token', data)
        self.assertEqual(data['user']['username'], 'testuser')
    
    def test_login_user(self):
        # First register
        self.client.post('/api/auth/register',
            data=json.dumps({
                'username': 'testuser',
                'email': 'test@example.com',
                'password': 'password123'
            }),
            content_type='application/json'
        )
        
        # Then login
        response = self.client.post('/api/auth/login',
            data=json.dumps({
                'email': 'test@example.com',
                'password': 'password123'
            }),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertIn('token', data)
    
    def test_login_invalid_credentials(self):
        response = self.client.post('/api/auth/login',
            data=json.dumps({
                'email': 'nonexistent@example.com',
                'password': 'wrongpassword'
            }),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 401)


class ChatTestCase(BaseTestCase):
    def get_auth_token(self):
        # Register and login to get token
        self.client.post('/api/auth/register',
            data=json.dumps({
                'username': 'testuser',
                'email': 'test@example.com',
                'password': 'password123'
            }),
            content_type='application/json'
        )
        response = self.client.post('/api/auth/login',
            data=json.dumps({
                'email': 'test@example.com',
                'password': 'password123'
            }),
            content_type='application/json'
        )
        return json.loads(response.data)['token']
    
    def test_get_chats_unauthorized(self):
        response = self.client.get('/api/chat/chats')
        self.assertEqual(response.status_code, 401)
    
    def test_get_chats_authorized(self):
        token = self.get_auth_token()
        response = self.client.get('/api/chat/chats',
            headers={'Authorization': f'Bearer {token}'}
        )
        self.assertEqual(response.status_code, 200)
    
    def test_search_users(self):
        token = self.get_auth_token()
        response = self.client.get('/api/chat/users/search?q=test',
            headers={'Authorization': f'Bearer {token}'}
        )
        self.assertEqual(response.status_code, 200)


if __name__ == '__main__':
    unittest.main()
