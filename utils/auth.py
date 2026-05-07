"""
Authentication module for Chest X-ray Disease Detection
Simple implementation for basic user management
"""

import hashlib
import sqlite3
import os
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

class UserDatabase:
    """Simple user database using SQLite"""
    
    def __init__(self, db_path='users.db'):
        self.db_path = db_path
        self.init_db()
    
    def init_db(self):
        """Initialize user database"""
        try:
            conn = sqlite3.connect(self.db_path)
            c = conn.cursor()
            c.execute('''CREATE TABLE IF NOT EXISTS users
                         (id INTEGER PRIMARY KEY AUTOINCREMENT,
                          username TEXT UNIQUE NOT NULL,
                          email TEXT UNIQUE NOT NULL,
                          password_hash TEXT NOT NULL,
                          created_at TEXT,
                          last_login TEXT)''')
            conn.commit()
            conn.close()
            logger.info("User database initialized")
        except Exception as e:
            logger.error(f"Error initializing database: {e}")
    
    @staticmethod
    def hash_password(password):
        """Hash password using SHA256"""
        return hashlib.sha256(password.encode()).hexdigest()
    
    def register_user(self, username, email, password):
        """Register a new user"""
        try:
            password_hash = self.hash_password(password)
            conn = sqlite3.connect(self.db_path)
            c = conn.cursor()
            c.execute('''INSERT INTO users (username, email, password_hash, created_at)
                         VALUES (?, ?, ?, ?)''',
                      (username, email, password_hash, datetime.now().isoformat()))
            conn.commit()
            conn.close()
            logger.info(f"User registered: {username}")
            return True, "Registration successful"
        except sqlite3.IntegrityError:
            return False, "Username or email already exists"
        except Exception as e:
            logger.error(f"Registration error: {e}")
            return False, str(e)
    
    def authenticate_user(self, username, password):
        """Authenticate user with username and password"""
        try:
            password_hash = self.hash_password(password)
            conn = sqlite3.connect(self.db_path)
            c = conn.cursor()
            c.execute('SELECT id FROM users WHERE username=? AND password_hash=?',
                      (username, password_hash))
            user = c.fetchone()
            
            if user:
                # Update last login
                c.execute('UPDATE users SET last_login=? WHERE id=?',
                          (datetime.now().isoformat(), user[0]))
                conn.commit()
                conn.close()
                logger.info(f"User authenticated: {username}")
                return True, user[0]
            else:
                conn.close()
                return False, None
        except Exception as e:
            logger.error(f"Authentication error: {e}")
            return False, None
    
    def get_user(self, user_id):
        """Get user information"""
        try:
            conn = sqlite3.connect(self.db_path)
            c = conn.cursor()
            c.execute('SELECT username, email, created_at, last_login FROM users WHERE id=?',
                      (user_id,))
            user = c.fetchone()
            conn.close()
            return user
        except Exception as e:
            logger.error(f"Error getting user: {e}")
            return None
    
    def delete_user(self, user_id):
        """Delete a user"""
        try:
            conn = sqlite3.connect(self.db_path)
            c = conn.cursor()
            c.execute('DELETE FROM users WHERE id=?', (user_id,))
            conn.commit()
            conn.close()
            logger.info(f"User deleted: {user_id}")
            return True
        except Exception as e:
            logger.error(f"Error deleting user: {e}")
            return False

class SessionManager:
    """Manage user sessions"""
    
    def __init__(self):
        self.sessions = {}
    
    def create_session(self, user_id, session_id):
        """Create new session"""
        self.sessions[session_id] = {
            'user_id': user_id,
            'created_at': datetime.now(),
            'last_activity': datetime.now()
        }
    
    def validate_session(self, session_id):
        """Validate session"""
        if session_id in self.sessions:
            session = self.sessions[session_id]
            # Check if session is not expired (24 hours)
            age = (datetime.now() - session['created_at']).total_seconds()
            if age < 86400:  # 24 hours
                session['last_activity'] = datetime.now()
                return True, session['user_id']
        return False, None
    
    def destroy_session(self, session_id):
        """Destroy session"""
        if session_id in self.sessions:
            del self.sessions[session_id]
            return True
        return False
    
    def cleanup_sessions(self):
        """Remove expired sessions"""
        now = datetime.now()
        expired = []
        
        for session_id, session in self.sessions.items():
            age = (now - session['created_at']).total_seconds()
            if age > 86400:  # 24 hours
                expired.append(session_id)
        
        for session_id in expired:
            del self.sessions[session_id]

# Initialize global database and session manager
user_db = UserDatabase()
session_manager = SessionManager()
