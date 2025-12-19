import mysql.connector
from mysql.connector import Error
import os
from dotenv import load_dotenv
from werkzeug.security import generate_password_hash

# Load environment variables
load_dotenv()

def create_database_and_tables():
    try:
        # Connect to MySQL server (without specifying database)
        connection = mysql.connector.connect(
            host=os.getenv('DB_HOST', 'localhost'),
            user=os.getenv('DB_USER', 'root'),
            password=os.getenv('DB_PASSWORD', '1234')
        )
        
        cursor = connection.cursor()
        
        # Create database if it doesn't exist
        cursor.execute("CREATE DATABASE IF NOT EXISTS fitness_app")
        print("Database 'fitness_app' created or already exists")
        
        # Use the database
        cursor.execute("USE fitness_app")
        
        # Create users table
        create_users_table = """
        CREATE TABLE IF NOT EXISTS users (
            id INT AUTO_INCREMENT PRIMARY KEY,
            username VARCHAR(50) UNIQUE NOT NULL,
            password VARCHAR(255) NOT NULL,
            fullname VARCHAR(100),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """
        cursor.execute(create_users_table)
        print("Users table created or already exists")
        
        # Create a sample user (optional)
        try:
            sample_password = generate_password_hash('password', method='pbkdf2:sha256')
            cursor.execute(
                "INSERT INTO users (username, password, fullname) VALUES (%s, %s, %s)",
                ('testuser', sample_password, 'Test User')
            )
            connection.commit()
            print("Sample user 'testuser' created with password 'password'")
        except mysql.connector.IntegrityError:
            print("Sample user already exists")
        
        cursor.close()
        connection.close()
        print("Database setup completed successfully!")
        
    except Error as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    create_database_and_tables()