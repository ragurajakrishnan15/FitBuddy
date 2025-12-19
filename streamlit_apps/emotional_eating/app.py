import streamlit as st
import google.generativeai as genai
import os
from datetime import datetime, timedelta
import json
import pandas as pd
from typing import Dict, List
import time
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Configure page
st.set_page_config(
    page_title="Emotional Eating Companion",
    page_icon="🧘",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize Gemini API
@st.cache_resource
def initialize_gemini():
    """Initialize Gemini API with error handling"""
    try:
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            st.error("⚠️ GEMINI_API_KEY not found! Please add it to your .env file in the root directory.")
            st.info("The app requires a Google Gemini API key to function. Get one at: https://makersuite.google.com/app/apikey")
            st.stop()
            return None
        genai.configure(api_key=api_key)
        return genai.GenerativeModel('gemini-1.5-flash')
    except Exception as e:
        st.error(f"Error initializing Gemini: {str(e)}")
        return None

# Knowledge base for RAG (Retrieval Augmented Generation)
EMOTIONAL_EATING_KNOWLEDGE = {
    "stress_eating": {
        "triggers": ["work pressure", "deadlines", "conflict", "overwhelm"],
        "strategies": [
            "Take 5 deep breaths before eating",
            "Try progressive muscle relaxation",
            "Go for a 10-minute walk",
            "Practice the 5-4-3-2-1 grounding technique"
        ],
        "questions": [
            "What specific stress triggered this craving?",
            "How is your body feeling right now?",
            "What would help you feel calmer?"
        ]
    },
    "boredom_eating": {
        "triggers": ["idle time", "routine tasks", "loneliness", "procrastination"],
        "strategies": [
            "Engage in a creative activity",
            "Call a friend or family member",
            "Do a quick 5-minute exercise",
            "Practice mindful breathing"
        ],
        "questions": [
            "What activity could give you joy right now?",
            "Are you truly hungry or just bored?",
            "What would make this moment more interesting?"
        ]
    },
    "sadness_eating": {
        "triggers": ["grief", "disappointment", "loneliness", "rejection"],
        "strategies": [
            "Journal your feelings for 5 minutes",
            "Practice self-compassion meditation",
            "Listen to uplifting music",
            "Reach out to a supportive friend"
        ],
        "questions": [
            "What emotion are you trying to comfort?",
            "What would genuine self-care look like right now?",
            "How can you show yourself kindness?"
        ]
    },
    "celebration_eating": {
        "triggers": ["achievements", "social events", "rewards", "milestones"],
        "strategies": [
            "Celebrate with non-food rewards",
            "Practice mindful enjoyment if eating",
            "Focus on the accomplishment itself",
            "Share your joy with others"
        ],
        "questions": [
            "What are you celebrating?",
            "How else could you honor this moment?",
            "What would make this celebration meaningful?"
        ]
    }
}

# Initialize session state
def initialize_session_state():
    """Initialize session state variables"""
    if 'chat_history' not in st.session_state:
        st.session_state.chat_history = []
    if 'eating_log' not in st.session_state:
        st.session_state.eating_log = []
    if 'current_assessment' not in st.session_state:
        st.session_state.current_assessment = None
    if 'user_profile' not in st.session_state:
        st.session_state.user_profile = {
            'name': '',
            'common_triggers': [],
            'preferred_strategies': []
        }

def get_relevant_knowledge(user_input: str) -> Dict:
    """Simple RAG implementation - retrieve relevant knowledge based on user input"""
    user_lower = user_input.lower()
    scores = {}
    
    for category, data in EMOTIONAL_EATING_KNOWLEDGE.items():
        score = 0
        for trigger in data['triggers']:
            if trigger in user_lower:
                score += 2
        
        # Check for emotional keywords
        emotional_keywords = ['stressed', 'sad', 'bored', 'happy', 'angry', 'anxious']
        for keyword in emotional_keywords:
            if keyword in user_lower:
                score += 1
        
        scores[category] = score
    
    # Return the category with highest score
    if max(scores.values()) > 0:
        best_category = max(scores, key=scores.get)
        return EMOTIONAL_EATING_KNOWLEDGE[best_category]
    
    return None

def generate_mindful_response(user_input: str, model) -> str:
    """Generate response using Gemini with RAG context"""
    if not model:
        return "I'm having trouble connecting right now. Please try again later."
    
    # Get relevant knowledge
    relevant_knowledge = get_relevant_knowledge(user_input)
    
    # Create context-aware prompt
    system_prompt = """You are a compassionate mindful eating coach. Your role is to:
    1. Help identify emotional vs physical hunger
    2. Provide gentle, non-judgmental support
    3. Suggest practical coping strategies
    4. Ask thoughtful questions to promote self-awareness
    5. Never shame or criticize eating behaviors
    
    Always respond with empathy and focus on emotional well-being rather than restriction."""
    
    context = ""
    if relevant_knowledge:
        context = f"""
        Relevant strategies: {', '.join(relevant_knowledge['strategies'][:2])}
        Helpful questions to consider: {', '.join(relevant_knowledge['questions'][:2])}
        """
    
    prompt = f"""{system_prompt}

{context}

User message: {user_input}

Respond as a supportive mindful eating coach in 2-3 paragraphs. Be warm, understanding, and practical."""
    
    try:
        # Configure safety settings to be more permissive for wellness content
        safety_settings = [
            {
                "category": "HARM_CATEGORY_HARASSMENT",
                "threshold": "BLOCK_NONE"
            },
            {
                "category": "HARM_CATEGORY_HATE_SPEECH", 
                "threshold": "BLOCK_NONE"
            },
            {
                "category": "HARM_CATEGORY_SEXUALLY_EXPLICIT",
                "threshold": "BLOCK_MEDIUM_AND_ABOVE"
            },
            {
                "category": "HARM_CATEGORY_DANGEROUS_CONTENT",
                "threshold": "BLOCK_MEDIUM_AND_ABOVE"
            }
        ]
        
        response = model.generate_content(
            prompt,
            safety_settings=safety_settings,
            generation_config={
                'temperature': 0.7,
                'top_p': 0.8,
                'top_k': 40,
                'max_output_tokens': 1024,
            }
        )
        
        if response.text:
            return response.text
        else:
            # Better fallback response
            return generate_fallback_response(user_input)
            
    except Exception as e:
        st.error(f"⚠️ AI temporarily unavailable: {str(e)}")
        return generate_fallback_response(user_input)

def generate_fallback_response(user_input: str) -> str:
    """Generate contextual fallback response when AI is unavailable"""
    user_lower = user_input.lower()
    
    if "stress" in user_lower:
        return "I hear that you're feeling stressed, and it's completely normal for stress to trigger food cravings even when we're not physically hungry. Try this: Take 5 deep breaths, drink a glass of water slowly, and ask yourself 'What would help me feel calmer right now?' Sometimes a short walk, a few minutes of stretching, or even just acknowledging your stress can help more than food would."
    elif "sad" in user_lower or "depressed" in user_lower:
        return "I understand you're feeling down. Emotional eating often comes from trying to comfort ourselves. Instead of reaching for food right now, try: journaling for 5 minutes, calling a supportive friend, or doing something that usually brings you joy. What small act of self-care could you do right now?"
    elif "bored" in user_lower:
        return "Boredom eating is very common! The good news is there are many engaging alternatives. Try: a 5-minute creative activity, calling someone, going for a short walk, or starting a task you've been putting off. What sounds most appealing to you right now?"
    else:
        return "Let's pause together and check in with your body. Try placing your hand on your stomach and taking three deep breaths. Ask yourself: 'What am I really needing right now?' It might be comfort, a break, or just a moment of self-care. Remember, I'm here to support you."

def log_eating_episode(trigger_type: str, strategies_used: List[str], notes: str):
    """Log an eating episode for tracking patterns"""
    episode = {
        'timestamp': datetime.now().isoformat(),
        'trigger_type': trigger_type,
        'strategies_used': strategies_used,
        'notes': notes
    }
    st.session_state.eating_log.append(episode)

def display_quick_assessment():
    """Display quick emotional hunger assessment"""
    st.subheader("🎯 Quick Check-In")
    
    with st.form("hunger_assessment"):
        st.write("Let's pause and check in with yourself:")
        
        hunger_level = st.slider("Physical hunger level (1-10)", 1, 10, 5)
        emotion_level = st.slider("Emotional intensity (1-10)", 1, 10, 5)
        
        current_emotion = st.selectbox(
            "What are you feeling right now?",
            ["Stressed", "Bored", "Sad", "Happy", "Anxious", "Angry", "Neutral", "Other"]
        )
        
        recent_trigger = st.text_area("What happened recently that might have triggered this feeling?")
        
        submitted = st.form_submit_button("Get Personalized Support")
        
        if submitted:
            assessment = {
                'hunger_level': hunger_level,
                'emotion_level': emotion_level,
                'current_emotion': current_emotion,
                'trigger': recent_trigger,
                'timestamp': datetime.now().isoformat()
            }
            st.session_state.current_assessment = assessment
            
            # Provide immediate feedback
            if hunger_level < 4 and emotion_level > 6:
                st.warning("It looks like you might be experiencing emotional hunger. Let's explore some gentle strategies together.")
            elif hunger_level > 6:
                st.info("Your body seems to be signaling physical hunger. Consider nourishing yourself mindfully.")
            else:
                st.success("You seem to be in a balanced state. Great self-awareness!")

def display_coping_strategies():
    """Display interactive coping strategies"""
    st.subheader("🛠️ Mindful Strategies")
    
    strategy_categories = {
        "🧘 Mindfulness (2-5 minutes)": [
            "Take 5 deep belly breaths",
            "Do a body scan meditation",
            "Practice the 5-4-3-2-1 grounding technique",
            "Mindful observation of surroundings"
        ],
        "🏃 Movement (5-10 minutes)": [
            "Take a walk around the block",
            "Do gentle stretching",
            "Dance to your favorite song",
            "Try desk exercises"
        ],
        "💭 Emotional Processing": [
            "Journal for 5 minutes",
            "Call a supportive friend",
            "Practice self-compassion phrases",
            "Write down three things you're grateful for"
        ],
        "🎨 Engaging Activities": [
            "Do a creative activity",
            "Listen to uplifting music",
            "Read an inspiring article",
            "Organize a small space"
        ]
    }
    
    for category, strategies in strategy_categories.items():
        with st.expander(category):
            for strategy in strategies:
                col1, col2 = st.columns([3, 1])
                with col1:
                    st.write(f"• {strategy}")
                with col2:
                    if st.button("Try This", key=f"try_{strategy.replace(' ', '_')}"):
                        st.success(f"Great choice! Take your time with: {strategy}")
                        if 'tried_strategies' not in st.session_state:
                            st.session_state.tried_strategies = []
                        st.session_state.tried_strategies.append(strategy)

def display_progress_tracking():
    """Display progress and patterns"""
    st.subheader("📊 Your Journey")
    
    if st.session_state.eating_log:
        df = pd.DataFrame(st.session_state.eating_log)
        df['date'] = pd.to_datetime(df['timestamp']).dt.date
        
        # Show recent patterns
        col1, col2 = st.columns(2)
        
        with col1:
            st.write("**Recent Trigger Patterns**")
            trigger_counts = df['trigger_type'].value_counts()
            st.bar_chart(trigger_counts)
        
        with col2:
            st.write("**Weekly Overview**")
            daily_counts = df.groupby('date').size()
            st.line_chart(daily_counts)
        
        # Show insights
        st.write("**Insights & Patterns**")
        most_common_trigger = trigger_counts.index[0] if len(trigger_counts) > 0 else "None yet"
        st.info(f"Your most common trigger appears to be: **{most_common_trigger}**")
        
        if len(df) >= 3:
            st.success("You're building great self-awareness! Keep tracking your patterns.")
    else:
        st.info("Start logging your experiences to see patterns and progress over time.")

def main():
    """Main application"""
    initialize_session_state()
    model = initialize_gemini()
    
    # Header
    st.title("🧘 Emotional Eating Companion")
    st.markdown("*Your mindful eating coach for emotional well-being*")
    
    # Sidebar
    with st.sidebar:
        st.header("🌟 Quick Tools")
        
        # Profile section
        with st.expander("👤 Your Profile"):
            name = st.text_input("Your name", value=st.session_state.user_profile['name'])
            if name != st.session_state.user_profile['name']:
                st.session_state.user_profile['name'] = name
        
        # Quick mood check
        st.subheader("How are you feeling?")
        mood_options = ["Great 😊", "Good 🙂", "Okay 😐", "Struggling 😔", "Overwhelmed 😰"]
        current_mood = st.selectbox("Current mood:", mood_options)
        
        if current_mood in ["Struggling 😔", "Overwhelmed 😰"]:
            st.warning("I'm here to support you. Let's work through this together.")
        
        # Emergency support
        st.subheader("🆘 Need immediate support?")
        if st.button("Get Instant Coping Strategy"):
            emergency_strategies = [
                "Take 3 deep breaths right now",
                "Drink a glass of water slowly",
                "Step outside for 2 minutes",
                "Call someone who cares about you",
                "Write down one thing you're grateful for"
            ]
            strategy = emergency_strategies[len(st.session_state.chat_history) % len(emergency_strategies)]
            st.success(f"Try this: {strategy}")
    
    # Main content tabs
    tab1, tab2, tab3, tab4 = st.tabs(["💬 Chat", "🎯 Check-In", "🛠️ Strategies", "📊 Progress"])
    
    with tab1:
        st.subheader("💬 Talk with Your Mindful Eating Coach")
        
        # Display chat history
        for message in st.session_state.chat_history:
            if message['role'] == 'user':
                st.chat_message("user").write(message['content'])
            else:
                st.chat_message("assistant").write(message['content'])
        
        # Chat input
        user_input = st.chat_input("Share what's on your mind about food or emotions...")
        
        if user_input:
            # Add user message
            st.session_state.chat_history.append({'role': 'user', 'content': user_input})
            st.chat_message("user").write(user_input)
            
            # Generate and add assistant response
            with st.chat_message("assistant"):
                with st.spinner("Thinking..."):
                    response = generate_mindful_response(user_input, model)
                    st.write(response)
                    st.session_state.chat_history.append({'role': 'assistant', 'content': response})
    
    with tab2:
        display_quick_assessment()
    
    with tab3:
        display_coping_strategies()
    
    with tab4:
        display_progress_tracking()
    
    # Footer
    st.markdown("---")
    st.markdown("*Remember: This companion is here to support you, not replace professional help. If you're struggling significantly, please consider reaching out to a mental health professional.*")

if __name__ == "__main__":
    main()