import streamlit as st
import mysql.connector
from mysql.connector import Error
import os
from dotenv import load_dotenv
from werkzeug.security import generate_password_hash, check_password_hash
import subprocess
import time

# Load environment variables
load_dotenv()

# Page configuration
st.set_page_config(
    page_title="Fitness App",
    page_icon="💪",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Database connection
@st.cache_resource
def get_db_connection():
    try:
        db = mysql.connector.connect(
            host=os.getenv('DB_HOST', 'localhost'),
            user=os.getenv('DB_USER', 'root'),
            password=os.getenv('DB_PASSWORD', '1234'),
            database=os.getenv('DB_NAME', 'fitness_app')
        )
        return db
    except mysql.connector.Error as err:
        st.error(f"Database connection error: {err}")
        return None

# Initialize session state
if 'logged_in' not in st.session_state:
    st.session_state.logged_in = False
if 'username' not in st.session_state:
    st.session_state.username = None
if 'user_id' not in st.session_state:
    st.session_state.user_id = None
if 'current_page' not in st.session_state:
    st.session_state.current_page = 'home'

# Custom CSS
st.markdown("""
<style>
    .main-header {
        text-align: center;
        color: #667eea;
        padding: 2rem 0;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border-radius: 10px;
        margin-bottom: 2rem;
    }
    .app-card {
        background: white;
        padding: 2rem;
        border-radius: 10px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        margin: 1rem 0;
        border-left: 4px solid #667eea;
    }
    .app-card:hover {
        box-shadow: 0 8px 15px rgba(0,0,0,0.2);
        transform: translateY(-2px);
        transition: all 0.3s ease;
    }
    .stButton>button {
        width: 100%;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        padding: 0.75rem;
        border-radius: 5px;
        font-weight: 600;
    }
    .success-message {
        padding: 1rem;
        background: #d4edda;
        border: 1px solid #c3e6cb;
        border-radius: 5px;
        color: #155724;
        margin: 1rem 0;
    }
    .error-message {
        padding: 1rem;
        background: #f8d7da;
        border: 1px solid #f5c6cb;
        border-radius: 5px;
        color: #721c24;
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)

def register_user(fullname, username, password):
    """Register a new user"""
    db = get_db_connection()
    if db:
        try:
            cursor = db.cursor(dictionary=True)
            # Check if username exists
            cursor.execute("SELECT * FROM users WHERE username = %s", (username,))
            if cursor.fetchone():
                return False, "Username already exists"
            
            # Insert new user
            hashed_password = generate_password_hash(password, method='pbkdf2:sha256')
            cursor.execute(
                "INSERT INTO users (username, password, fullname) VALUES (%s, %s, %s)",
                (username, hashed_password, fullname)
            )
            db.commit()
            cursor.close()
            db.close()
            return True, "Registration successful!"
        except mysql.connector.Error as err:
            return False, f"Registration failed: {err}"
    return False, "Database connection failed"

def login_user(username, password):
    """Login user"""
    db = get_db_connection()
    if db:
        try:
            cursor = db.cursor(dictionary=True)
            cursor.execute("SELECT * FROM users WHERE username = %s", (username,))
            user = cursor.fetchone()
            cursor.close()
            db.close()
            
            if user and check_password_hash(user['password'], password):
                st.session_state.logged_in = True
                st.session_state.username = user['username']
                st.session_state.user_id = user['id']
                st.session_state.fullname = user.get('fullname', username)
                return True, "Login successful!"
            else:
                return False, "Invalid username or password"
        except mysql.connector.Error as err:
            return False, f"Login failed: {err}"
    return False, "Database connection failed"

def logout():
    """Logout user"""
    st.session_state.logged_in = False
    st.session_state.username = None
    st.session_state.user_id = None
    st.session_state.current_page = 'home'
    st.rerun()

def show_home():
    """Show home/landing page"""
    st.markdown("""
    <div class="main-header">
        <h1>💪 Fitness App</h1>
        <p>Your AI-Powered Personal Fitness Companion</p>
    </div>
    """, unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### Welcome!")
        st.write("""
        Transform your fitness journey with AI-powered insights and personalized guidance.
        
        **Features:**
        - 🏥 Injury Risk Prediction
        - 🧠 Mind-Muscle Connection Analysis
        - 💪 Recovery Readiness Score
        - 🍎 Emotional Eating Support
        - 🎯 NeuroResponse Training
        """)
    
    with col2:
        st.markdown("### Get Started")
        if st.button("🚀 Login", key="home_login"):
            st.session_state.current_page = 'login'
            st.rerun()
        
        if st.button("📝 Register", key="home_register"):
            st.session_state.current_page = 'register'
            st.rerun()

def show_login():
    """Show login page"""
    st.markdown("""
    <div class="main-header">
        <h1>🔐 Login</h1>
    </div>
    """, unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        with st.form("login_form"):
            username = st.text_input("Username", placeholder="Enter your username")
            password = st.text_input("Password", type="password", placeholder="Enter your password")
            
            col_a, col_b = st.columns(2)
            with col_a:
                submit = st.form_submit_button("Sign In")
            with col_b:
                if st.form_submit_button("Back to Home"):
                    st.session_state.current_page = 'home'
                    st.rerun()
            
            if submit:
                if not username or not password:
                    st.error("Username and password are required")
                else:
                    success, message = login_user(username, password)
                    if success:
                        st.success(message)
                        time.sleep(1)
                        st.session_state.current_page = 'dashboard'
                        st.rerun()
                    else:
                        st.error(message)
        
        st.info("**Test Account:** Username: `testuser` | Password: `password`")
        
        if st.button("Don't have an account? Register here"):
            st.session_state.current_page = 'register'
            st.rerun()

def show_register():
    """Show registration page"""
    st.markdown("""
    <div class="main-header">
        <h1>📝 Create Account</h1>
    </div>
    """, unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        with st.form("register_form"):
            fullname = st.text_input("Full Name", placeholder="Enter your full name")
            username = st.text_input("Username", placeholder="Choose a username (3-50 characters)")
            password = st.text_input("Password", type="password", placeholder="Create a password (6+ characters)")
            confirm_password = st.text_input("Confirm Password", type="password", placeholder="Confirm your password")
            
            col_a, col_b = st.columns(2)
            with col_a:
                submit = st.form_submit_button("Create Account")
            with col_b:
                if st.form_submit_button("Back to Home"):
                    st.session_state.current_page = 'home'
                    st.rerun()
            
            if submit:
                # Validation
                if not fullname or not username or not password or not confirm_password:
                    st.error("All fields are required")
                elif len(username) < 3 or len(username) > 50:
                    st.error("Username must be between 3 and 50 characters")
                elif len(password) < 6:
                    st.error("Password must be at least 6 characters long")
                elif password != confirm_password:
                    st.error("Passwords do not match")
                else:
                    success, message = register_user(fullname, username, password)
                    if success:
                        st.success(message)
                        st.info("Please login with your new account")
                        time.sleep(2)
                        st.session_state.current_page = 'login'
                        st.rerun()
                    else:
                        st.error(message)
        
        if st.button("Already have an account? Login here"):
            st.session_state.current_page = 'login'
            st.rerun()

def show_dashboard():
    """Show main dashboard with AI features"""
    st.markdown(f"""
    <div class="main-header">
        <h1>Welcome, {st.session_state.get('fullname', st.session_state.username)}! 💪</h1>
        <p>Choose your AI-powered fitness companion</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Sidebar
    with st.sidebar:
        st.markdown(f"### 👤 {st.session_state.username}")
        st.markdown("---")
        
        if st.button("🏠 Dashboard", use_container_width=True):
            st.session_state.current_page = 'dashboard'
            st.rerun()
        
        if st.button("🏥 Injury Risk", use_container_width=True):
            st.session_state.current_page = 'injury_risk'
            st.rerun()
        
        if st.button("🧠 Mind-Muscle", use_container_width=True):
            st.session_state.current_page = 'mind_muscle'
            st.rerun()
        
        if st.button("💪 Recovery Score", use_container_width=True):
            st.session_state.current_page = 'recovery_score'
            st.rerun()
        
        if st.button("🍎 Emotional Eating", use_container_width=True):
            st.session_state.current_page = 'emotional_eating'
            st.rerun()
        
        if st.button("🎯 NeuroResponse", use_container_width=True):
            st.session_state.current_page = 'neuro_trainer'
            st.rerun()
        
        st.markdown("---")
        if st.button("🚪 Logout", use_container_width=True):
            logout()
    
    # Main content - App cards
    st.markdown("### 🎯 AI-Powered Features")
    
    col1, col2 = st.columns(2)
    
    with col1:
        with st.container():
            st.markdown("""
            <div class="app-card">
                <h3>🏥 Injury Risk Prediction</h3>
                <p>Analyze your workout patterns and predict potential injury risks with AI-powered insights.</p>
            </div>
            """, unsafe_allow_html=True)
            if st.button("Launch Injury Risk Predictor", key="launch_injury"):
                st.session_state.current_page = 'injury_risk'
                st.rerun()
        
        with st.container():
            st.markdown("""
            <div class="app-card">
                <h3>💪 Recovery Readiness Score</h3>
                <p>Track your recovery and optimize your training schedule with personalized scores.</p>
            </div>
            """, unsafe_allow_html=True)
            if st.button("Launch Recovery Score", key="launch_recovery"):
                st.session_state.current_page = 'recovery_score'
                st.rerun()
        
        with st.container():
            st.markdown("""
            <div class="app-card">
                <h3>🎯 NeuroResponse Trainer</h3>
                <p>Train your neural responses for better fitness outcomes and mental conditioning.</p>
            </div>
            """, unsafe_allow_html=True)
            if st.button("Launch NeuroResponse Trainer", key="launch_neuro"):
                st.session_state.current_page = 'neuro_trainer'
                st.rerun()
    
    with col2:
        with st.container():
            st.markdown("""
            <div class="app-card">
                <h3>🧠 Mind-Muscle Connection</h3>
                <p>Enhance your workout effectiveness through better mind-muscle connection analysis.</p>
            </div>
            """, unsafe_allow_html=True)
            if st.button("Launch Mind-Muscle Analyzer", key="launch_mind"):
                st.session_state.current_page = 'mind_muscle'
                st.rerun()
        
        with st.container():
            st.markdown("""
            <div class="app-card">
                <h3>🍎 Emotional Eating Companion</h3>
                <p>Get AI-powered support and guidance for healthy eating habits and emotional wellness.</p>
            </div>
            """, unsafe_allow_html=True)
            if st.button("Launch Emotional Eating Support", key="launch_emotional"):
                st.session_state.current_page = 'emotional_eating'
                st.rerun()

def load_app_module(app_name):
    """Load and display the selected app"""
    st.markdown(f"""
    <div class="main-header">
        <h1>Loading {app_name.replace('_', ' ').title()}...</h1>
    </div>
    """, unsafe_allow_html=True)
    
    app_paths = {
        'injury_risk': 'streamlit_apps/injury_risk/app.py',
        'mind_muscle': 'streamlit_apps/mind_muscle/app.py',
        'recovery_score': 'streamlit_apps/recovery_score/app.py',
        'emotional_eating': 'streamlit_apps/emotional_eating/app.py',
        'neuro_trainer': 'streamlit_apps/neuro_trainer/app.py'
    }
    
    if app_name in app_paths:
        st.info(f"📂 Loading from: {app_paths[app_name]}")
        st.warning("⚠️ Note: The individual apps need to be integrated. For now, use the sidebar to navigate.")
        
        if st.button("← Back to Dashboard"):
            st.session_state.current_page = 'dashboard'
            st.rerun()
    else:
        st.error("App not found")

# Main app logic
def main():
    if not st.session_state.logged_in:
        # Not logged in - show home, login, or register
        if st.session_state.current_page == 'home':
            show_home()
        elif st.session_state.current_page == 'login':
            show_login()
        elif st.session_state.current_page == 'register':
            show_register()
    else:
        # Logged in - show dashboard or apps
        if st.session_state.current_page == 'dashboard':
            show_dashboard()
        elif st.session_state.current_page in ['injury_risk', 'mind_muscle', 'recovery_score', 'emotional_eating', 'neuro_trainer']:
            load_app_module(st.session_state.current_page)
        else:
            show_dashboard()

if __name__ == "__main__":
    main()
