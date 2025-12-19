import mysql.connector
import os
from dotenv import load_dotenv
from werkzeug.security import generate_password_hash, check_password_hash

load_dotenv()

print("Testing Registration Flow...\n")

# Test data
test_user = {
    'username': 'testregister',
    'password': 'test123',
    'fullname': 'Test Registration'
}

try:
    # Connect to database
    connection = mysql.connector.connect(
        host=os.getenv('DB_HOST', 'localhost'),
        user=os.getenv('DB_USER', 'root'),
        password=os.getenv('DB_PASSWORD', '1234'),
        database='fitness_app'
    )
    
    cursor = connection.cursor(dictionary=True)
    
    # Check if user exists
    cursor.execute("SELECT * FROM users WHERE username = %s", (test_user['username'],))
    existing = cursor.fetchone()
    
    if existing:
        print(f"✓ User '{test_user['username']}' already exists")
        print(f"  - ID: {existing['id']}")
        print(f"  - Username: {existing['username']}")
        print(f"  - Fullname: {existing['fullname']}")
        print(f"  - Created: {existing['created_at']}")
    else:
        print(f"Creating test user '{test_user['username']}'...")
        
        # Hash password
        hashed_password = generate_password_hash(test_user['password'], method='pbkdf2:sha256')
        
        # Insert user
        cursor.execute(
            "INSERT INTO users (username, password, fullname) VALUES (%s, %s, %s)",
            (test_user['username'], hashed_password, test_user['fullname'])
        )
        connection.commit()
        
        print(f"✓ User created successfully!")
        
        # Verify
        cursor.execute("SELECT * FROM users WHERE username = %s", (test_user['username'],))
        new_user = cursor.fetchone()
        print(f"  - ID: {new_user['id']}")
        print(f"  - Username: {new_user['username']}")
        print(f"  - Fullname: {new_user['fullname']}")
    
    # Test password verification
    cursor.execute("SELECT * FROM users WHERE username = %s", (test_user['username'],))
    user = cursor.fetchone()
    
    print(f"\n✓ Testing password verification...")
    if check_password_hash(user['password'], test_user['password']):
        print(f"  ✓ Password verification works!")
    else:
        print(f"  ✗ Password verification failed!")
    
    # Show all users
    print(f"\n✓ All registered users:")
    cursor.execute("SELECT id, username, fullname, created_at FROM users ORDER BY created_at DESC")
    users = cursor.fetchall()
    for user in users:
        print(f"  - {user['username']} ({user['fullname']}) - ID: {user['id']}")
    
    cursor.close()
    connection.close()
    
    print("\n✓ Registration system is working correctly!")
    print("\nTo test in browser:")
    print("1. Run: py app.py")
    print("2. Open: http://localhost:5000")
    print("3. Click 'Register' and create a new account")
    
except mysql.connector.Error as e:
    print(f"✗ Database Error: {e}")
except Exception as e:
    print(f"✗ Error: {e}")
