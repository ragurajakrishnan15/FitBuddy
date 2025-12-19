import streamlit as st

# THIS MUST BE THE FIRST STREAMLIT COMMAND
st.set_page_config(
    page_title="NeuroResponse Trainer",
    page_icon="🧠",
    layout="wide"
)

import google.generativeai as genai
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, timedelta
import json
import os
from dotenv import load_dotenv
import pandas as pd
import numpy as np

# Load environment variables
load_dotenv()

# Check for API key
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)
else:
    st.warning("⚠️ GEMINI_API_KEY not found. The app will use smart local classification. For AI-powered insights, add your API key to the .env file.")

# Initialize Gemini model
@st.cache_resource
def initialize_model():
    if GEMINI_API_KEY:
        return genai.GenerativeModel('gemini-1.5-flash')
    return None

model = initialize_model()

# Neuroscience knowledge base for RAG
NEUROSCIENCE_KNOWLEDGE = {
    "foods": {
        "high_sugar": {
            "dopamine": "rapid spike then crash",
            "serotonin": "temporary boost",
            "cortisol": "increases after crash",
            "endorphins": "minimal impact",
            "timeline": [2, 1, 3, 0.5],  # hours to peak effect
            "duration": [0.5, 1, 4, 0],  # hours duration
        },
        "protein_rich": {
            "dopamine": "steady moderate increase",
            "serotonin": "gradual increase",
            "cortisol": "slight decrease",
            "endorphins": "minimal impact",
            "timeline": [1, 2, 3, 0],
            "duration": [4, 6, 2, 0],
        },
        "complex_carbs": {
            "dopamine": "moderate steady increase",
            "serotonin": "significant increase",
            "cortisol": "decreases",
            "endorphins": "slight increase",
            "timeline": [1.5, 1, 2, 1],
            "duration": [3, 4, 3, 2],
        },
        "healthy_fats": {
            "dopamine": "slight increase",
            "serotonin": "moderate increase",
            "cortisol": "decreases",
            "endorphins": "minimal impact",
            "timeline": [2, 1.5, 1, 0],
            "duration": [6, 5, 4, 0],
        },
        "caffeine": {
            "dopamine": "significant increase",
            "serotonin": "slight decrease",
            "cortisol": "increases",
            "endorphins": "minimal impact",
            "timeline": [0.5, 1, 0.5, 0],
            "duration": [4, 2, 6, 0],
        }
    },
    "workouts": {
        "cardio_moderate": {
            "dopamine": "significant increase",
            "serotonin": "moderate increase",
            "cortisol": "temporary increase then decrease",
            "endorphins": "significant increase",
            "timeline": [0.5, 1, 0.25, 0.25],
            "duration": [3, 4, 2, 6],
        },
        "strength_training": {
            "dopamine": "moderate increase",
            "serotonin": "slight increase",
            "cortisol": "increases during, decreases after",
            "endorphins": "significant increase",
            "timeline": [1, 2, 0.5, 0.5],
            "duration": [4, 3, 1, 8],
        },
        "yoga_meditation": {
            "dopamine": "slight increase",
            "serotonin": "significant increase",
            "cortisol": "significant decrease",
            "endorphins": "moderate increase",
            "timeline": [1, 0.5, 0.25, 0.5],
            "duration": [2, 6, 4, 4],
        },
        "hiit": {
            "dopamine": "very high increase",
            "serotonin": "moderate increase",
            "cortisol": "high increase then sharp decrease",
            "endorphins": "very high increase",
            "timeline": [0.25, 1, 0.1, 0.25],
            "duration": [2, 3, 0.5, 12],
        }
    }
}

def classify_input_with_gemini(user_input, input_type):
    """Use Gemini to classify and analyze user input"""
    
    # Check if API key is available
    if not os.getenv("GEMINI_API_KEY"):
        st.warning("⚠️ Gemini API key not found. Using smart local classification instead.")
        return local_classify(user_input, input_type)
    
    # Smart local classification first (fallback)
    def local_classify(text, input_type):
        text_lower = text.lower()
        
        if input_type == "food":
            if any(word in text_lower for word in ['sugar', 'candy', 'soda', 'cookie', 'cake', 'donut', 'ice cream', 'chocolate', 'energy drink']):
                return {"category": "high_sugar", "intensity": 8, "explanation": "High sugar content detected", "considerations": "Expect rapid energy spike followed by crash"}
            elif any(word in text_lower for word in ['protein', 'chicken', 'fish', 'meat', 'egg', 'yogurt', 'nuts', 'beans']):
                return {"category": "protein_rich", "intensity": 6, "explanation": "Rich in protein for sustained energy", "considerations": "Good for muscle recovery and satiety"}
            elif any(word in text_lower for word in ['coffee', 'tea', 'caffeine', 'espresso', 'energy drink']):
                return {"category": "caffeine", "intensity": 7, "explanation": "Contains stimulants", "considerations": "Monitor timing to avoid sleep disruption"}
            elif any(word in text_lower for word in ['avocado', 'nuts', 'oil', 'salmon', 'fatty', 'omega']):
                return {"category": "healthy_fats", "intensity": 5, "explanation": "Rich in healthy fats", "considerations": "Supports brain function and hormone production"}
            else:
                return {"category": "complex_carbs", "intensity": 5, "explanation": "Likely contains complex carbohydrates", "considerations": "Provides steady energy release"}
        else:  # workout
            if any(word in text_lower for word in ['hiit', 'intense', 'sprint', 'burpee', 'tabata', 'circuit']):
                return {"category": "hiit", "intensity": 9, "explanation": "High-intensity interval training", "considerations": "Expect strong endorphin release and metabolic boost"}
            elif any(word in text_lower for word in ['yoga', 'meditat', 'stretch', 'gentle', 'breathing']):
                return {"category": "yoga_meditation", "intensity": 4, "explanation": "Mind-body focused activity", "considerations": "Promotes relaxation and stress reduction"}
            elif any(word in text_lower for word in ['weight', 'strength', 'lift', 'resistance', 'muscle']):
                return {"category": "strength_training", "intensity": 7, "explanation": "Resistance-based training", "considerations": "Builds strength and releases growth hormones"}
            else:
                return {"category": "cardio_moderate", "intensity": 6, "explanation": "Cardiovascular exercise", "considerations": "Improves heart health and endurance"}
    
    # Try Gemini API first
    prompt = f"""
    Analyze this {input_type}: "{user_input}"
    
    Classify into one of these categories:
    {"high_sugar, protein_rich, complex_carbs, healthy_fats, or caffeine" if input_type == "food" else "cardio_moderate, strength_training, yoga_meditation, or hiit"}
    
    Respond ONLY with valid JSON:
    {{"category": "category_name", "intensity": number_1_to_10, "explanation": "brief_explanation", "considerations": "helpful_notes"}}
    """
    
    try:
        response = model.generate_content(prompt)
        text = response.text.strip()
        
        # Clean up the response to extract JSON
        if '{' in text and '}' in text:
            json_start = text.find('{')
            json_end = text.rfind('}') + 1
            json_str = text[json_start:json_end]
            result = json.loads(json_str)
            
            # Validate the result
            valid_categories = {
                "food": ["high_sugar", "protein_rich", "complex_carbs", "healthy_fats", "caffeine"],
                "workout": ["cardio_moderate", "strength_training", "yoga_meditation", "hiit"]
            }
            
            if result.get("category") in valid_categories[input_type]:
                return result
            else:
                # Fall back to local classification
                return local_classify(user_input, input_type)
        else:
            return local_classify(user_input, input_type)
            
    except Exception as e:
        st.warning(f"⚠️ AI analysis unavailable, using smart local classification. Error: {str(e)}")
        return local_classify(user_input, input_type)

def simulate_neurochemical_response(category, input_type, intensity=5):
    """Simulate neurochemical response over 24 hours"""
    base_data = NEUROSCIENCE_KNOWLEDGE[input_type + "s"][category]
    
    # Create 24-hour timeline (every 30 minutes)
    times = [datetime.now() + timedelta(minutes=30*i) for i in range(48)]
    
    # Initialize neurochemical levels
    neurotransmitters = ["dopamine", "serotonin", "cortisol", "endorphins"]
    baseline = {"dopamine": 50, "serotonin": 50, "cortisol": 30, "endorphins": 40}
    
    responses = {nt: [baseline[nt]] * 48 for nt in neurotransmitters}
    
    # Apply effects based on timeline and duration
    intensity_factor = intensity / 5.0  # Scale intensity
    
    for i, nt in enumerate(neurotransmitters):
        peak_time_hours = base_data["timeline"][i]
        duration_hours = base_data["duration"][i]
        
        if peak_time_hours > 0 and duration_hours > 0:
            # Calculate effect curve
            peak_index = int(peak_time_hours * 2)  # Convert to 30-min intervals
            duration_indices = int(duration_hours * 2)
            
            # Create bell curve effect
            for j in range(min(48, peak_index + duration_indices)):
                if j >= peak_index:
                    # Decay after peak
                    progress = (j - peak_index) / duration_indices if duration_indices > 0 else 0
                    effect_strength = max(0, 1 - progress) * intensity_factor
                else:
                    # Build up to peak
                    progress = j / peak_index if peak_index > 0 else 1
                    effect_strength = progress * intensity_factor
                
                # Apply different effect types
                effect_description = base_data[nt]
                if "increase" in effect_description:
                    multiplier = 2 if "significant" in effect_description else 1.5 if "moderate" in effect_description else 1.2
                    responses[nt][j] = baseline[nt] + (baseline[nt] * (multiplier - 1) * effect_strength)
                elif "decrease" in effect_description:
                    multiplier = 0.5 if "significant" in effect_description else 0.7
                    responses[nt][j] = baseline[nt] + (baseline[nt] * (multiplier - 1) * effect_strength)
    
    return times, responses

def create_neurochemical_chart(times, responses, title):
    """Create interactive chart showing neurochemical responses"""
    fig = go.Figure()
    
    colors = {"dopamine": "#FF6B6B", "serotonin": "#4ECDC4", "cortisol": "#45B7D1", "endorphins": "#96CEB4"}
    
    for nt, values in responses.items():
        fig.add_trace(go.Scatter(
            x=times,
            y=values,
            mode='lines+markers',
            name=nt.capitalize(),
            line=dict(color=colors[nt], width=3),
            marker=dict(size=4)
        ))
    
    fig.update_layout(
        title=f"Neurochemical Response: {title}",
        xaxis_title="Time",
        yaxis_title="Relative Levels",
        hovermode='x unified',
        template="plotly_white",
        height=500,
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
    )
    
    return fig

def generate_insights_with_gemini(analysis_data, user_inputs):
    """Generate personalized insights using Gemini"""
    
    # Generate smart local insights as fallback
    def generate_local_insights(analysis_data, user_inputs):
        insights = []
        
        if analysis_data.get("food_analysis"):
            food_cat = analysis_data["food_analysis"]["category"]
            food_intensity = analysis_data["food_analysis"]["intensity"]
            
            if food_cat == "high_sugar":
                insights.append("🍭 **Energy Pattern**: Expect a quick energy spike in 30-60 minutes, followed by a potential crash in 2-3 hours.")
                insights.append("⏰ **Focus Window**: Best concentration likely in the next 1-2 hours before blood sugar drops.")
                insights.append("💡 **Tip**: Have a protein snack ready for when energy dips around hour 3.")
            
            elif food_cat == "protein_rich":
                insights.append("🥩 **Sustained Energy**: Steady energy levels for 3-4 hours ahead.")
                insights.append("🧠 **Mental Clarity**: Peak focus expected in 1-2 hours as amino acids reach the brain.")
                insights.append("💪 **Recovery**: Great for muscle repair and maintaining stable mood.")
            
            elif food_cat == "caffeine":
                insights.append("☕ **Alertness Boost**: Peak alertness in 30-45 minutes, lasting 3-4 hours.")
                insights.append("⚠️ **Watch For**: Potential jitters or anxiety if sensitive to caffeine.")
                insights.append("😴 **Sleep Impact**: May affect sleep if consumed after 2 PM.")
        
        if analysis_data.get("workout_analysis"):
            workout_cat = analysis_data["workout_analysis"]["category"]
            workout_intensity = analysis_data["workout_analysis"]["intensity"]
            
            if workout_cat == "hiit":
                insights.append("🔥 **Endorphin Rush**: Expect strong mood boost lasting 6-12 hours.")
                insights.append("⚡ **Metabolic Boost**: Elevated metabolism for next 12-24 hours.")
                insights.append("💤 **Recovery**: You may feel energized now but need quality sleep tonight.")
            
            elif workout_cat == "yoga_meditation":
                insights.append("🧘 **Calm Focus**: Enhanced mental clarity and reduced stress for 4-6 hours.")
                insights.append("😌 **Mood Stability**: Balanced serotonin levels promoting emotional well-being.")
                insights.append("💤 **Sleep Quality**: Improved sleep quality tonight likely.")
        
        if len(insights) == 0:
            insights.append("📊 **General**: Your choices will influence your neurochemical balance over the next 24 hours.")
            insights.append("⏰ **Monitoring**: Pay attention to energy levels, mood, and focus patterns.")
        
        return "\n\n".join(insights)
    
    # Try Gemini API first
    if os.getenv("GEMINI_API_KEY"):
        prompt = f"""
        Based on this analysis: {json.dumps(analysis_data, indent=2)}
        User inputs: {user_inputs}
        
        Provide personalized insights about:
        1. Expected mood and energy patterns (next 24 hours)
        2. Optimal timing for focus work
        3. Potential challenges and solutions
        4. Recommendations
        
        Keep it practical and friendly. Use emojis for visual appeal.
        """
        
        try:
            response = model.generate_content(prompt)
            if response and response.text and len(response.text) > 50:
                return response.text
            else:
                return generate_local_insights(analysis_data, user_inputs)
        except Exception as e:
            st.info(f"Using smart local analysis (Gemini unavailable): {str(e)}")
            return generate_local_insights(analysis_data, user_inputs)
    else:
        return generate_local_insights(analysis_data, user_inputs)

# Streamlit App
def main():
    # Custom CSS
    st.markdown("""
    <style>
    .main-header {
        text-align: center;
        color: #2E86AB;
        margin-bottom: 2rem;
    }
    .subtitle {
        text-align: center;
        color: #6C757D;
        font-size: 1.2em;
        margin-bottom: 2rem;
    }
    .insight-box {
        background-color: #F8F9FA;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #2E86AB;
        margin: 1rem 0;
        color: #2D3748;
        line-height: 1.6;
    }
    .insight-box h3, .insight-box h4 {
        color: #2E86AB;
        margin-top: 1rem;
        margin-bottom: 0.5rem;
    }
    .insight-box strong {
        color: #1A202C;
    }
    </style>
    """, unsafe_allow_html=True)
    
    # Header
    st.markdown("<h1 class='main-header'>🧠 NeuroResponse Trainer</h1>", unsafe_allow_html=True)
    st.markdown("<p class='subtitle'>See how your brain rewards you based on what you eat and how you train</p>", unsafe_allow_html=True)
    
    # Sidebar
    st.sidebar.header("Configuration")
    analysis_type = st.sidebar.selectbox("What would you like to analyze?", 
                                       ["Food", "Workout", "Both"])
    
    # Main content area
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.subheader("Input Your Activity")
        
        food_input = ""
        workout_input = ""
        
        if analysis_type in ["Food", "Both"]:
            food_input = st.text_area(
                "Describe your meal/food:",
                placeholder="e.g., Greek yogurt with berries and honey, coffee, whole grain toast..."
            )
        
        if analysis_type in ["Workout", "Both"]:
            workout_input = st.text_area(
                "Describe your workout:",
                placeholder="e.g., 30 minutes jogging, weight training legs, yoga session..."
            )
        
        analyze_button = st.button("🧬 Analyze Neurochemical Response", type="primary")
    
    with col2:
        st.subheader("Quick Reference")
        with st.expander("🧠 Neurotransmitter Guide"):
            st.write("""
            **Dopamine**: Motivation, reward, focus  
            **Serotonin**: Mood, happiness, sleep regulation  
            **Cortisol**: Stress response, alertness  
            **Endorphins**: Natural pain relief, euphoria  
            """)
        
        with st.expander("📊 How to Read Your Chart"):
            st.write("""
            - **Y-axis**: Relative levels (higher = more active)
            - **X-axis**: Time progression (next 24 hours)
            - **Peaks**: Maximum effect periods
            - **Valleys**: Lower activity periods
            """)
    
    # Analysis section
    if analyze_button and (food_input or workout_input):
        st.markdown("---")
        st.subheader("📈 Your Neurochemical Response")
        
        with st.spinner("Analyzing your inputs with AI..."):
            results = []
            
            # Analyze food if provided
            if food_input:
                food_analysis = classify_input_with_gemini(food_input, "food")
                food_times, food_responses = simulate_neurochemical_response(
                    food_analysis["category"], "food", food_analysis["intensity"]
                )
                results.append(("Food", food_input, food_times, food_responses, food_analysis))
            
            # Analyze workout if provided
            if workout_input:
                workout_analysis = classify_input_with_gemini(workout_input, "workout")
                workout_times, workout_responses = simulate_neurochemical_response(
                    workout_analysis["category"], "workout", workout_analysis["intensity"]
                )
                results.append(("Workout", workout_input, workout_times, workout_responses, workout_analysis))
        
        # Display results
        for result_type, user_input, times, responses, analysis in results:
            st.subheader(f"{result_type} Response: {user_input[:50]}...")
            
            # Create and display chart
            chart = create_neurochemical_chart(times, responses, f"{result_type}")
            st.plotly_chart(chart, use_container_width=True)
            
            # Show analysis details
            col1, col2 = st.columns([1, 1])
            with col1:
                st.write(f"**Category**: {analysis['category'].replace('_', ' ').title()}")
                st.write(f"**Intensity Level**: {analysis['intensity']}/10")
            with col2:
                st.write(f"**Analysis**: {analysis['explanation']}")
                if analysis['considerations']:
                    st.write(f"**Notes**: {analysis['considerations']}")
        
        # Generate comprehensive insights
        st.subheader("🎯 Personalized Insights")
        with st.spinner("Generating insights..."):
            # Prepare data for insights
            insight_data = {
                "food_analysis": food_analysis if food_input else None,
                "workout_analysis": workout_analysis if workout_input else None,
                "combined_effects": "analyzed" if len(results) > 1 else "single_input"
            }
            
            user_inputs_summary = {
                "food": food_input if food_input else "None",
                "workout": workout_input if workout_input else "None"
            }
            
            insights = generate_insights_with_gemini(insight_data, user_inputs_summary)
            
            # Display insights with better formatting
            st.markdown(f"""
            <div class='insight-box'>
                {insights.replace('**', '<strong>').replace('**', '</strong>').replace('\n', '<br>')}
            </div>
            """, unsafe_allow_html=True)
    
    elif analyze_button:
        st.warning("Please enter at least one food or workout to analyze!")
    
    # Footer
    st.markdown("---")
    st.markdown("""
    <div style='text-align: center; color: #6C757D;'>
    <p>NeuroResponse Trainer - Emotion-first fitness tracking</p>
    <p><small>Powered by advanced AI and neuroscience research</small></p>
    </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()