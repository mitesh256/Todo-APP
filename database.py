import mysql.connector
from mysql.connector import Error
import hashlib
from config import DB_CONFIG

class DatabaseManager:
    def __init__(self):
        self.connection = None
    
    def connect(self):
        """Establish connection to MySQL database"""
        try:
            self.connection = mysql.connector.connect(**DB_CONFIG)
            return True
        except Error as e:
            print(f"Error connecting to MySQL: {e}")
            return False
    
    def disconnect(self):
        """Close database connection"""
        if self.connection and self.connection.is_connected():
            self.connection.close()
    
    def hash_password(self, password):
        """Hash password using SHA-256"""
        return hashlib.sha256(password.encode()).hexdigest()
    
    def register_user(self, username, email, password):
        """Register a new user"""
        if not self.connect():
            return False, "Database connection failed"
        
        try:
            cursor = self.connection.cursor()
            hashed_password = self.hash_password(password)
            
            query = "INSERT INTO users (username, email, password_hash) VALUES (%s, %s, %s)"
            cursor.execute(query, (username, email, hashed_password))
            self.connection.commit()
            
            cursor.close()
            return True, "User registered successfully"
            
        except Error as e:
            if e.errno == 1062:  # Duplicate entry error
                return False, "Username or email already exists"
            return False, f"Registration failed: {str(e)}"
        finally:
            self.disconnect()
    
    def authenticate_user(self, username, password):
        """Authenticate user login"""
        if not self.connect():
            return False, None, "Database connection failed"
        
        try:
            cursor = self.connection.cursor()
            hashed_password = self.hash_password(password)
            
            query = "SELECT id, username, email FROM users WHERE username = %s AND password_hash = %s"
            cursor.execute(query, (username, hashed_password))
            result = cursor.fetchone()
            
            cursor.close()
            
            if result:
                return True, {
                    'id': result[0],
                    'username': result[1],
                    'email': result[2]
                }, "Login successful"
            else:
                return False, None, "Invalid username or password"
                
        except Error as e:
            return False, None, f"Authentication failed: {str(e)}"
        finally:
            self.disconnect()
    
    def add_todo(self, user_id, title, description=""):
        """Add a new todo item"""
        if not self.connect():
            return False, "Database connection failed"
        
        try:
            cursor = self.connection.cursor()
            query = "INSERT INTO todos (user_id, title, description) VALUES (%s, %s, %s)"
            cursor.execute(query, (user_id, title, description))
            self.connection.commit()
            
            cursor.close()
            return True, "Todo added successfully"
            
        except Error as e:
            return False, f"Failed to add todo: {str(e)}"
        finally:
            self.disconnect()
    
    def get_todos(self, user_id):
        """Get all todos for a user"""
        if not self.connect():
            return []
        
        try:
            cursor = self.connection.cursor()
            query = """
                SELECT id, title, description, completed, created_at, updated_at 
                FROM todos WHERE user_id = %s ORDER BY created_at DESC
            """
            cursor.execute(query, (user_id,))
            todos = cursor.fetchall()
            
            cursor.close()
            
            return [{
                'id': todo[0],
                'title': todo[1],
                'description': todo[2],
                'completed': todo[3],
                'created_at': todo[4],
                'updated_at': todo[5]
            } for todo in todos]
            
        except Error as e:
            print(f"Failed to fetch todos: {str(e)}")
            return []
        finally:
            self.disconnect()
    
    def update_todo_status(self, todo_id, completed):
        """Update todo completion status"""
        if not self.connect():
            return False, "Database connection failed"
        
        try:
            cursor = self.connection.cursor()
            query = "UPDATE todos SET completed = %s WHERE id = %s"
            cursor.execute(query, (completed, todo_id))
            self.connection.commit()
            
            cursor.close()
            return True, "Todo updated successfully"
            
        except Error as e:
            return False, f"Failed to update todo: {str(e)}"
        finally:
            self.disconnect()
    
    def delete_todo(self, todo_id):
        """Delete a todo item"""
        if not self.connect():
            return False, "Database connection failed"
        
        try:
            cursor = self.connection.cursor()
            query = "DELETE FROM todos WHERE id = %s"
            cursor.execute(query, (todo_id,))
            self.connection.commit()
            
            cursor.close()
            return True, "Todo deleted successfully"
            
        except Error as e:
            return False, f"Failed to delete todo: {str(e)}"
        finally:
            self.disconnect()
