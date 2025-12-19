import streamlit as st
import os
import requests
from bs4 import BeautifulSoup
import random
import time
from dotenv import load_dotenv
import google.generativeai as genai
import json
import re
from typing import Dict, List, Tuple
from dataclasses import dataclass

# Load environment variables
load_dotenv()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

if not GEMINI_API_KEY:
    st.error("⚠️ GEMINI_API_KEY not found! Please add it to your .env file in the root directory.")
    st.info("The app requires a Google Gemini API key to function. Get one at: https://makersuite.google.com/app/apikey")
    st.stop()

genai.configure(api_key=GEMINI_API_KEY)

# Configure page
st.set_page_config(
    page_title="Mind-Muscle Connection Analyzer",
    page_icon="💪",
    layout="wide",
    initial_sidebar_state="expanded"
)

@dataclass
class ExerciseAnalysis:
    target_muscles: List[str]
    common_mistakes: List[str]
    form_cues: List[str]
    activation_tips: List[str]
    alternative_exercises: List[str]

# Exercise database with detailed information
EXERCISE_DATABASE = {
    "bicep curl": ExerciseAnalysis(
        target_muscles=["Biceps brachii", "Brachialis", "Brachioradialis"],
        common_mistakes=["Swinging the weight", "Using shoulders", "Partial range of motion", "Gripping too tight"],
        form_cues=["Keep elbows stationary", "Slow controlled movement", "Squeeze at the top", "Feel the stretch at bottom"],
        activation_tips=["Start with lighter weight", "Focus on the squeeze", "Use a mirror", "Pre-exhaust with hammer curls"],
        alternative_exercises=["Hammer curls", "Concentration curls", "Cable curls", "Resistance band curls"]
    ),
    "squat": ExerciseAnalysis(
        target_muscles=["Quadriceps", "Glutes", "Hamstrings", "Core"],
        common_mistakes=["Knees caving in", "Forward lean", "Shallow depth", "Weight on toes"],
        form_cues=["Chest up", "Knees track over toes", "Hip hinge first", "Drive through heels"],
        activation_tips=["Goblet squats first", "Wall sits for awareness", "Glute activation warmup", "Focus on hip drive"],
        alternative_exercises=["Goblet squats", "Leg press", "Bulgarian split squats", "Wall sits"]
    ),
    "bench press": ExerciseAnalysis(
        target_muscles=["Pectorals", "Anterior deltoids", "Triceps"],
        common_mistakes=["Bouncing off chest", "Flared elbows", "Arched back", "Uneven grip"],
        form_cues=["Retract shoulder blades", "Control the descent", "Drive through chest", "Stable feet"],
        activation_tips=["Lighter weight focus", "Pause reps", "Pre-exhaust with flyes", "Mind-muscle cues"],
        alternative_exercises=["Dumbbell press", "Push-ups", "Chest flyes", "Incline press"]
    ),
    "deadlift": ExerciseAnalysis(
        target_muscles=["Hamstrings", "Glutes", "Erector spinae", "Traps", "Lats"],
        common_mistakes=["Rounded back", "Bar drift", "Hyperextension", "Wrong hip hinge"],
        form_cues=["Neutral spine", "Bar close to body", "Hip hinge pattern", "Engage lats"],
        activation_tips=["Romanian deadlifts first", "Hip hinge practice", "Glute activation", "Light weight focus"],
        alternative_exercises=["Romanian deadlifts", "Sumo deadlifts", "Trap bar deadlifts", "Hip thrusts"]
    )
}

def get_random_user_agent():
    agents = [
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    ]
    return random.choice(agents)

def extract_exercise_name(user_input: str) -> str:
    """Extract exercise name from user input using NLP patterns"""
    user_input_lower = user_input.lower()
    
    # Common exercise patterns
    exercise_patterns = {
        r'\b(bicep|biceps)\s+(curl|curls)\b': 'bicep curl',
        r'\b(squat|squats|squatting)\b': 'squat',
        r'\b(bench\s+press|benchpress)\b': 'bench press',
        r'\b(deadlift|deadlifts|deadlifting)\b': 'deadlift',
        r'\b(push\s*up|pushup|push-up)\b': 'push up',
        r'\b(pull\s*up|pullup|pull-up)\b': 'pull up',
        r'\b(lat\s+pulldown|lat\s+pull\s+down)\b': 'lat pulldown',
        r'\b(shoulder\s+press|overhead\s+press)\b': 'shoulder press',
        r'\b(chest\s+fly|chest\s+flye|pec\s+fly)\b': 'chest fly',
        r'\b(tricep\s+extension|triceps\s+extension)\b': 'tricep extension'
    }
    
    for pattern, exercise in exercise_patterns.items():
        if re.search(pattern, user_input_lower):
            return exercise
    
    return ""

def analyze_user_sensations(user_input: str, exercise: str) -> Dict:
    """Analyze what the user is feeling and provide feedback"""
    user_input_lower = user_input.lower()
    
    # Sensation analysis patterns
    good_sensations = ["burn", "pump", "tight", "engaged", "squeeze", "contraction", "activation"]
    bad_sensations = ["pain", "strain", "uncomfortable", "wrong", "nothing", "weak", "unstable"]
    location_issues = ["back", "neck", "shoulder", "joint", "elbow", "knee", "wrist"]
    
    feedback = {
        "positive_signs": [],
        "warning_signs": [],
        "recommendations": []
    }
    
    # Analyze sensations
    for sensation in good_sensations:
        if sensation in user_input_lower:
            feedback["positive_signs"].append(f"Good! Feeling '{sensation}' indicates proper muscle engagement.")
    
    for sensation in bad_sensations:
        if sensation in user_input_lower:
            feedback["warning_signs"].append(f"Warning: '{sensation}' may indicate form issues or overload.")
    
    for location in location_issues:
        if location in user_input_lower and "pain" in user_input_lower:
            feedback["warning_signs"].append(f"⚠️ {location.title()} pain requires immediate attention!")
    
    return feedback

def generate_personalized_advice(exercise: str, user_feedback: str, analysis: Dict) -> str:
    """Generate personalized advice using AI"""
    try:
        model = genai.GenerativeModel("gemini-1.5-flash")
        
        exercise_info = EXERCISE_DATABASE.get(exercise, None)
        exercise_context = ""
        if exercise_info:
            exercise_context = f"""
            Target muscles: {', '.join(exercise_info.target_muscles)}
            Common mistakes: {', '.join(exercise_info.common_mistakes)}
            Key form cues: {', '.join(exercise_info.form_cues)}
            """
        
        prompt = f"""
        You are an expert personal trainer and exercise physiologist. A user is performing {exercise} and reports: "{user_feedback}"
        
        Exercise context: {exercise_context}
        
        Analysis results:
        - Positive signs: {analysis.get('positive_signs', [])}
        - Warning signs: {analysis.get('warning_signs', [])}
        
        Provide specific, actionable advice in this format:
        1. **Assessment**: What does their feedback tell you about their form and muscle engagement?
        2. **Immediate Adjustments**: 2-3 specific form corrections they should make right now
        3. **Mind-Muscle Tips**: Techniques to better feel and engage the target muscles
        4. **Progressive Steps**: How to improve their connection over the next few workouts
        
        Be encouraging but precise. Focus on practical, immediately actionable advice.
        """
        
        response = model.generate_content(prompt)
        return response.text.strip()
    
    except Exception as e:
        return f"Error generating personalized advice: {e}"

def create_exercise_visual_guide(exercise: str) -> str:
    """Create ASCII art or text-based visual guide"""
    guides = {
        "bicep curl": """
        🏋️ BICEP CURL FORM:
        
        Starting Position:    Peak Contraction:    Return:
            |   |                 💪 |             |   |
            |   |       →         /  |     →       |   |
            🔸  🔸               🔸  🔸             🔸  🔸
        
        ✅ Keep elbows stable    ✅ Squeeze biceps    ✅ Control descent
        """,
        
        "squat": """
        🏋️ SQUAT FORM:
        
        Setup:           Descent:         Bottom:          Ascent:
          👤              👤              👤               👤
         /||\\           /  \\           /    \\           /||\\
         🔸🔸            🔸  🔸          🔸    🔸          🔸🔸
        
        ✅ Chest up    ✅ Hip hinge    ✅ Depth    ✅ Drive through heels
        """,
        
        "bench press": """
        🏋️ BENCH PRESS FORM:
        
           Setup:                    Descent:                 Press:
        ═══════════              ═══════════              ═══════════
            👤                        👤                       👤
            🔸                        🔸                       🔸
        
        ✅ Retract shoulders    ✅ Control bar to chest    ✅ Drive through chest
        """
    }
    
    return guides.get(exercise, "Visual guide not available for this exercise.")

# Streamlit UI
st.title("💪 Advanced Mind-Muscle Connection Analyzer")
st.markdown("""
<div style='background: linear-gradient(90deg, #667eea 0%, #764ba2 100%); padding: 1rem; border-radius: 10px; color: white; margin-bottom: 2rem;'>
    <h3>🎯 Perfect Your Form & Maximize Muscle Engagement</h3>
    <p>Tell us about your exercise and what you're feeling - get instant, personalized feedback to optimize your mind-muscle connection!</p>
</div>
""", unsafe_allow_html=True)

# Sidebar for quick exercise selection
st.sidebar.header("🏋️ Quick Exercise Select")
popular_exercises = ["Bicep Curl", "Squat", "Bench Press", "Deadlift", "Push Up", "Pull Up"]
selected_exercise = st.sidebar.selectbox("Choose an exercise:", [""] + popular_exercises)

# Main input area
col1, col2 = st.columns([2, 1])

with col1:
    st.subheader("📝 Describe Your Experience")
    
    if selected_exercise:
        user_input = st.text_area(
            f"What are you feeling when doing {selected_exercise.lower()}s?",
            placeholder=f"e.g., 'When I do {selected_exercise.lower()}s, I feel most of the work in my shoulders instead of my chest. My arms feel tired but I don't feel a pump in the target muscle.'",
            height=100
        )
    else:
        user_input = st.text_area(
            "Describe the exercise you're doing and what you're feeling:",
            placeholder="e.g., 'When I do bicep curls, I feel most of the work in my shoulders and forearms. I don't feel much in my biceps even though I'm using heavy weight.'",
            height=100
        )

with col2:
    st.subheader("💡 Tips")
    st.info("""
    **Be Specific About:**
    • Which exercise you're doing
    • Where you feel the work
    • Any pain or discomfort
    • What feels "wrong" or "right"
    • Your experience level
    """)

# Analysis button
if st.button("🔍 Analyze My Form & Connection", type="primary", use_container_width=True):
    if user_input.strip():
        with st.spinner("🤖 Analyzing your form and muscle engagement..."):
            # Extract exercise name
            detected_exercise = extract_exercise_name(user_input)
            if selected_exercise and not detected_exercise:
                detected_exercise = selected_exercise.lower()
            
            # Analyze sensations
            sensation_analysis = analyze_user_sensations(user_input, detected_exercise)
            
            # Create results layout
            st.markdown("---")
            st.subheader("📊 Your Analysis Results")
            
            # Exercise identification
            if detected_exercise:
                st.success(f"🎯 **Detected Exercise:** {detected_exercise.title()}")
                
                # Show exercise info if available
                if detected_exercise in EXERCISE_DATABASE:
                    exercise_info = EXERCISE_DATABASE[detected_exercise]
                    
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        st.markdown("**🎯 Target Muscles:**")
                        for muscle in exercise_info.target_muscles:
                            st.write(f"• {muscle}")
                    
                    with col2:
                        st.markdown("**⚠️ Common Mistakes:**")
                        for mistake in exercise_info.common_mistakes[:3]:
                            st.write(f"• {mistake}")
                    
                    with col3:
                        st.markdown("**✅ Key Form Cues:**")
                        for cue in exercise_info.form_cues[:3]:
                            st.write(f"• {cue}")
            else:
                st.warning("🤔 Couldn't identify the specific exercise. Please be more specific in your description.")
            
            # Sensation feedback
            if sensation_analysis["positive_signs"]:
                st.success("**✅ Positive Signs Detected:**")
                for sign in sensation_analysis["positive_signs"]:
                    st.write(f"• {sign}")
            
            if sensation_analysis["warning_signs"]:
                st.error("**⚠️ Warning Signs Detected:**")
                for warning in sensation_analysis["warning_signs"]:
                    st.write(f"• {warning}")
            
            # Generate AI advice
            st.subheader("🤖 Personalized AI Coaching")
            with st.spinner("Generating personalized advice..."):
                ai_advice = generate_personalized_advice(detected_exercise, user_input, sensation_analysis)
                st.markdown(ai_advice)
            
            # Visual guide
            if detected_exercise in ["bicep curl", "squat", "bench press"]:
                st.subheader("👁️ Visual Form Guide")
                with st.expander("Show Form Visualization"):
                    visual_guide = create_exercise_visual_guide(detected_exercise)
                    st.code(visual_guide, language="")
            
            # Alternative exercises
            if detected_exercise in EXERCISE_DATABASE:
                exercise_info = EXERCISE_DATABASE[detected_exercise]
                st.subheader("🔄 Alternative Exercises to Try")
                cols = st.columns(len(exercise_info.alternative_exercises))
                for i, alt_exercise in enumerate(exercise_info.alternative_exercises):
                    with cols[i]:
                        st.info(f"**{alt_exercise}**\nGreat for beginners or different muscle emphasis")
    
    else:
        st.error("Please describe your exercise experience first!")

# Footer with additional resources
st.markdown("---")
st.markdown("""
<div style='text-align: center; padding: 2rem; background-color: #f0f2f6; border-radius: 10px; margin-top: 2rem;'>
    <h4 style='color: #333; margin-bottom: 1.5rem;'>🎓 Quick Learning Resources</h4>
    <div style='display: flex; justify-content: space-around; flex-wrap: wrap;'>
        <div style='margin: 1rem; padding: 1rem; background-color: white; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1);'>
            <h5 style='color: #667eea; margin-bottom: 0.5rem;'>📚 Form Fundamentals</h5>
            <p style='color: #555; margin: 0;'>Master the basics of proper exercise form</p>
        </div>
        <div style='margin: 1rem; padding: 1rem; background-color: white; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1);'>
            <h5 style='color: #667eea; margin-bottom: 0.5rem;'>🧠 Mind-Muscle Mastery</h5>
            <p style='color: #555; margin: 0;'>Advanced techniques for better muscle engagement</p>
        </div>
        <div style='margin: 1rem; padding: 1rem; background-color: white; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1);'>
            <h5 style='color: #667eea; margin-bottom: 0.5rem;'>⚡ Progressive Training</h5>
            <p style='color: #555; margin: 0;'>How to gradually improve your connection</p>
        </div>
    </div>
</div>
""", unsafe_allow_html=True)

st.sidebar.markdown("---")
st.sidebar.markdown("""
### 📈 Track Your Progress
- Note which cues work best for you
- Record your improvements
- Share your success stories

### 🆘 Need Help?
Having persistent form issues? Consider:
- Video form analysis
- Working with a trainer
- Mobility assessment
""")

st.sidebar.caption("Built with ❤️ using Streamlit & Gemini AI")