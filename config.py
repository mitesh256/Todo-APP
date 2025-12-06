import os

# Database configuration
DB_CONFIG = {
    'host': os.getenv('DB_HOST', 'localhost'),
    'user': os.getenv('DB_USER', 'root'),
    'password': os.getenv('DB_PASSWORD', 'Mitesh@2004'),
    'database': os.getenv('DB_NAME', 'todo_app'),
    'port': int(os.getenv('DB_PORT', 3306))
}

# Session configuration
SESSION_SECRET = os.getenv('SESSION_SECRET', 'kJ8mN2pQ9rS4tU7vW1xY3zA6bC5dE8fG')
