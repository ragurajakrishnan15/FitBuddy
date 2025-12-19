import mysql.connector
import os
from dotenv import load_dotenv

load_dotenv()

try:
    connection = mysql.connector.connect(
        host=os.getenv('DB_HOST', 'localhost'),
        user=os.getenv('DB_USER', 'root'),
        password=os.getenv('DB_PASSWORD', '1234'),
        database='fitness_app'
    )
    
    cursor = connection.cursor()
    
    # Check if fullname column exists
    cursor.execute("SHOW COLUMNS FROM users LIKE 'fullname'")
    result = cursor.fetchone()
    
    if result:
        print("✓ fullname column exists in users table")
    else:
        print("✗ fullname column is MISSING - adding it now...")
        cursor.execute("ALTER TABLE users ADD COLUMN fullname VARCHAR(100) AFTER password")
        connection.commit()
        print("✓ fullname column added successfully!")
    
    # Show table structure
    cursor.execute("DESCRIBE users")
    print("\nCurrent table structure:")
    for row in cursor.fetchall():
        print(f"  {row[0]}: {row[1]}")
    
    cursor.close()
    connection.close()
    
except mysql.connector.Error as e:
    print(f"Error: {e}")
except Exception as e:
    print(f"Error: {e}")
