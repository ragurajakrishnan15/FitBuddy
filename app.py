from flask import Flask, render_template, request, jsonify, session, redirect, url_for, flash
import mysql.connector
import atexit
import os
import logging
from werkzeug.security import generate_password_hash, check_password_hash
from dotenv import load_dotenv
from utils.streamlit_runner import streamlit_runner
from datetime import timedelta

# Load environment variables
load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv('SECRET_KEY', os.urandom(24).hex())
app.config['PERMANENT_SESSION_LIFETIME'] = timedelta(days=7)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('app.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Database connection with error handling
def get_db_connection():
    try:
        db = mysql.connector.connect(
            host=os.getenv('DB_HOST', 'localhost'),
            user=os.getenv('DB_USER', 'root'),
            password=os.getenv('DB_PASSWORD', '1234'),
            database=os.getenv('DB_NAME', 'fitness_app'),
            connection_timeout=10,
            autocommit=True
        )
        return db
    except mysql.connector.Error as err:
        logger.error(f"Database connection error: {err}")
        return None
    except Exception as e:
        logger.error(f"Unexpected database error: {e}")
        return None

# Secure password hashing using werkzeug
def hash_password(password):
    return generate_password_hash(password, method='pbkdf2:sha256')

def verify_password(stored_password, provided_password):
    return check_password_hash(stored_password, provided_password)

# Cleanup on exit
@atexit.register
def cleanup():
    streamlit_runner.stop_all()

@app.route('/')
def home():
    # Check if user is logged in and show appropriate content
    if 'user_id' in session:
        logger.info(f"User logged in: {session.get('username')} (ID: {session.get('user_id')})")
        response = app.make_response(render_template('index.html', logged_in=True, username=session['username']))
    else:
        logger.info("No user logged in, showing landing page")
        response = app.make_response(render_template('index.html', logged_in=False))
    
    # Disable caching
    response.headers['Cache-Control'] = 'no-cache, no-store, must-revalidate'
    response.headers['Pragma'] = 'no-cache'
    response.headers['Expires'] = '0'
    return response

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        fullname = request.form.get('fullname', '').strip()
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')
        
        # Input validation
        if not fullname or not username or not password or not confirm_password:
            flash('All fields are required', 'error')
            return render_template('register.html')
        
        if len(username) < 3 or len(username) > 50:
            flash('Username must be between 3 and 50 characters', 'error')
            return render_template('register.html')
        
        if len(password) < 6:
            flash('Password must be at least 6 characters long', 'error')
            return render_template('register.html')
        
        if password != confirm_password:
            flash('Passwords do not match', 'error')
            return render_template('register.html')
        
        hashed_password = hash_password(password)
        
        db = get_db_connection()
        if db:
            try:
                cursor = db.cursor(dictionary=True)
                # Check if username already exists
                cursor.execute("SELECT * FROM users WHERE username = %s", (username,))
                if cursor.fetchone():
                    cursor.close()
                    db.close()
                    flash('Username already exists', 'error')
                    return render_template('register.html')
                
                # Insert new user with fullname
                cursor.execute("INSERT INTO users (username, password, fullname) VALUES (%s, %s, %s)", (username, hashed_password, fullname))
                db.commit()
                cursor.close()
                db.close()
                flash('Registration successful! Please log in.', 'success')
                return redirect(url_for('login'))
            except mysql.connector.Error as err:
                logger.error(f"Registration error: {err}")
                flash('Registration failed. Please try again.', 'error')
                return render_template('register.html')
        else:
            flash('Database connection failed', 'error')
            return render_template('register.html')
    
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        
        # Input validation
        if not username or not password:
            flash('Username and password are required', 'error')
            return render_template('login.html')
        
        logger.info(f"Login attempt for user: {username}")
        
        db = get_db_connection()
        if db:
            try:
                cursor = db.cursor(dictionary=True)
                cursor.execute("SELECT * FROM users WHERE username = %s", (username,))
                user = cursor.fetchone()
                cursor.close()
                db.close()
                
                logger.info(f"User found in database: {user is not None}")
                
                if user and verify_password(user['password'], password):
                    # Clear any existing session data
                    session.clear()
                    # Set new session data
                    session['user_id'] = user['id']
                    session['username'] = user['username']
                    session.permanent = True  # Make session permanent
                    
                    logger.info(f"Login successful for user: {username}")
                    logger.info(f"Session data set: user_id={session.get('user_id')}, username={session.get('username')}")
                    
                    flash(f'Welcome back, {username}!', 'success')
                    return redirect(url_for('home'))
                else:
                    logger.warning(f"Invalid credentials for user: {username}")
                    flash('Invalid username or password', 'error')
                    return render_template('login.html')
            except mysql.connector.Error as err:
                logger.error(f"Login error: {err}")
                flash('Login failed. Please try again.', 'error')
                return render_template('login.html')
        else:
            flash('Database connection failed', 'error')
            return render_template('login.html')
    
    return render_template('login.html')

# Routes for Streamlit apps
@app.route('/launch/<app_name>')
def launch_streamlit_app(app_name):
    if 'user_id' not in session:
        flash('Please log in to access this feature')
        return redirect(url_for('login'))
    
    valid_apps = ['injury_risk', 'mind_muscle', 'recovery_score', 'emotional_eating', 'neuro_trainer']
    if app_name not in valid_apps:
        return "Invalid app", 404
    
    # Start the Streamlit app
    if streamlit_runner.start_app(app_name):
        app_url = streamlit_runner.get_app_url(app_name)
        return redirect(app_url)
    else:
        flash(f"Failed to start {app_name} app. Please make sure the app file exists.")
        return redirect(url_for('home'))

# Simple injury chat without transformers (using a basic response system)
@app.route('/injury')
def injury():
    if 'user_id' not in session:
        flash('Please log in to access this feature')
        return redirect(url_for('login'))
    return render_template('injury.html')

@app.route('/injury-chat', methods=['POST'])
def injury_chat():
    if 'user_id' not in session:
        return jsonify({'response': 'Please log in first.'}), 401
    
    try:
        user_message = request.json.get('message', '').lower()
        if not user_message:
            return jsonify({'response': "Please ask a question."})

        # Simple rule-based responses (replace with your ML model later)
        responses = {
            'knee': "For knee pain, try low-impact exercises like swimming or cycling. Consider rest and ice if there's swelling.",
            'back': "Back pain can be helped with gentle stretching, proper posture, and core strengthening exercises.",
            'shoulder': "Shoulder injuries often benefit from rest, gentle range-of-motion exercises, and avoiding overhead movements.",
            'ankle': "For ankle issues, try RICE (Rest, Ice, Compression, Elevation) and gentle mobility exercises.",
            'muscle': "Muscle soreness is normal after exercise. Stay hydrated, get adequate rest, and consider light stretching.",
            'stretch': "Regular stretching improves flexibility and can prevent injuries. Hold stretches for 15-30 seconds.",
            'warm': "Always warm up before exercise with 5-10 minutes of light cardio and dynamic stretches.",
            'cool': "Cool down after exercise with light walking and static stretches to prevent stiffness."
        }
        
        # Find relevant response
        bot_reply = "I'm here to help with general fitness and injury prevention advice. For specific medical concerns, please consult a healthcare professional."
        
        for keyword, response in responses.items():
            if keyword in user_message:
                bot_reply = response
                break
        
        logger.info(f"Injury chat - User: {session.get('username')}, Query: {user_message[:50]}")
        return jsonify({'response': bot_reply})
    
    except Exception as e:
        logger.error(f"Error in injury chat: {e}")
        return jsonify({'response': 'Sorry, an error occurred. Please try again.'}), 500

@app.route('/reset-chat', methods=['POST'])
def reset_chat():
    if 'user_id' not in session:
        return jsonify({'response': 'Please log in first.'}), 401
    try:
        session.pop('chat_history', None)
        logger.info(f"Chat reset for user: {session.get('username')}")
        return jsonify({'response': 'Chat history cleared.'})
    except Exception as e:
        logger.error(f"Error resetting chat: {e}")
        return jsonify({'response': 'Error clearing chat history.'}), 500

@app.route('/logout')
def logout():
    username = session.get('username', 'User')
    session.clear()
    flash(f'Goodbye, {username}!')
    return redirect(url_for('home'))

# Health check route
@app.route('/health')
def health_check():
    return jsonify({
        'status': 'healthy', 
        'streamlit_apps': list(streamlit_runner.processes.keys()),
        'session_active': 'user_id' in session
    })

# Favicon route
@app.route('/favicon.ico')
def favicon():
    return '', 204

# Debug route (remove in production)
@app.route('/debug')
def debug():
    if app.debug:
        return jsonify({
            'session_data': dict(session),
            'session_keys': list(session.keys()),
            'user_logged_in': 'user_id' in session
        })
    return "Debug mode is off", 404

if __name__ == '__main__':
    logger.info("Starting Fitness App...")
    logger.info("Make sure your database is running and the 'fitness_app' database exists.")
    debug_mode = os.getenv('FLASK_DEBUG', 'False').lower() == 'true'
    app.run(debug=debug_mode, host='0.0.0.0', port=5000)