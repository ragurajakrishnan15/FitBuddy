import streamlit as st
import google.generativeai as genai
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import plotly.express as px
import plotly.graph_objects as go
from typing import Dict, List, Tuple
import os
from dotenv import load_dotenv
import json

# Load environment variables
load_dotenv()

# Configure Gemini API
GEMINI_API_KEY = os.getenv('GEMINI_API_KEY')
if not GEMINI_API_KEY:
    st.error("⚠️ GEMINI_API_KEY not found! Please add it to your .env file in the root directory.")
    st.info("The app requires a Google Gemini API key to function. Get one at: https://makersuite.google.com/app/apikey")
    st.stop()

genai.configure(api_key=GEMINI_API_KEY)

class RecoveryAssessment:
    def __init__(self):
        self.model = genai.GenerativeModel("gemini-1.5-flash")
        
    def calculate_base_score(self, responses: Dict) -> float:
        """Calculate base recovery score from user responses"""
        # Scoring weights
        weights = {
            'sleep_quality': 0.25,
            'sleep_hours': 0.15,
            'soreness_level': 0.20,
            'energy_level': 0.20,
            'mood_score': 0.10,
            'hrv_score': 0.10
        }
        
        # Normalize responses to 0-10 scale
        normalized_scores = {}
        
        # Sleep quality (1-5 scale to 0-10)
        normalized_scores['sleep_quality'] = (responses['sleep_quality'] - 1) * 2.5
        
        # Sleep hours (optimal 7-9 hours)
        sleep_hours = responses['sleep_hours']
        if 7 <= sleep_hours <= 9:
            normalized_scores['sleep_hours'] = 10
        elif 6 <= sleep_hours < 7 or 9 < sleep_hours <= 10:
            normalized_scores['sleep_hours'] = 7
        else:
            normalized_scores['sleep_hours'] = max(0, 10 - abs(sleep_hours - 8) * 2)
        
        # Soreness (1-5 scale, inverted to 0-10)
        normalized_scores['soreness_level'] = (5 - responses['soreness_level']) * 2.5
        
        # Energy level (1-5 scale to 0-10)
        normalized_scores['energy_level'] = (responses['energy_level'] - 1) * 2.5
        
        # Mood score (1-5 scale to 0-10)
        normalized_scores['mood_score'] = (responses['mood_score'] - 1) * 2.5
        
        # HRV score (if available)
        if responses.get('hrv_available') and responses.get('hrv_trend'):
            hrv_mapping = {'much_lower': 2, 'lower': 4, 'normal': 8, 'higher': 10, 'much_higher': 9}
            normalized_scores['hrv_score'] = hrv_mapping.get(responses['hrv_trend'], 8)
        else:
            normalized_scores['hrv_score'] = 8  # neutral if no HRV data
            weights['hrv_score'] = 0  # redistribute weight
            total_weight = sum(w for k, w in weights.items() if k != 'hrv_score')
            for key in weights:
                if key != 'hrv_score':
                    weights[key] = weights[key] / total_weight
        
        # Calculate weighted score
        total_score = sum(normalized_scores[key] * weights[key] * 10 for key in weights)
        return min(100, max(0, total_score))
    
    def get_ai_recommendations(self, score: float, responses: Dict) -> str:
        """Get AI-powered recommendations using Gemini"""
        prompt = f"""
        Based on the following recovery data, provide personalized training recommendations:
        
        Recovery Readiness Score: {score:.1f}/100
        Sleep Quality: {responses['sleep_quality']}/5
        Sleep Hours: {responses['sleep_hours']} hours
        Soreness Level: {responses['soreness_level']}/5
        Energy Level: {responses['energy_level']}/5
        Mood: {responses['mood_score']}/5
        HRV Available: {responses.get('hrv_available', False)}
        {f"HRV Trend: {responses.get('hrv_trend', 'N/A')}" if responses.get('hrv_available') else ""}
        
        Provide:
        1. A brief assessment of their recovery status
        2. Specific workout intensity recommendation for today
        3. 2-3 actionable tips to improve recovery
        4. What to focus on for tomorrow's assessment
        
        Keep it concise, encouraging, and practical. Format with clear sections.
        """
        
        try:
            response = self.model.generate_content(prompt)
            return response.text
        except Exception as e:
            return f"Error generating recommendations: {str(e)}"
    
    def get_recovery_category(self, score: float) -> Tuple[str, str, str]:
        """Return category, color, and emoji based on score"""
        if score >= 80:
            return "Excellent Recovery", "#2E8B57", "🟢"
        elif score >= 65:
            return "Good Recovery", "#32CD32", "🟡" 
        elif score >= 50:
            return "Moderate Recovery", "#FFD700", "🟠"
        elif score >= 35:
            return "Poor Recovery", "#FF6347", "🔴"
        else:
            return "Very Poor Recovery", "#DC143C", "⚫"

def main():
    st.set_page_config(
        page_title="Recovery Readiness Score",
        page_icon="💪",
        layout="wide"
    )
    
    # Initialize session state
    if 'history' not in st.session_state:
        st.session_state.history = []
    
    # Header
    st.title("💪 Recovery Readiness Score")
    st.markdown("### Optimize your training with AI-powered recovery assessment")
    
    # Initialize recovery assessment
    recovery_app = RecoveryAssessment()
    
    # Initialize session state for UI controls
    if 'show_detailed_trends' not in st.session_state:
        st.session_state.show_detailed_trends = False
    if 'reminder_set' not in st.session_state:
        st.session_state.reminder_set = False

    # Sidebar for history
    with st.sidebar:
        st.header("📊 Recovery History")
        if st.session_state.history:
            df_history = pd.DataFrame(st.session_state.history)
            
            # Convert date to datetime for better plotting
            df_history['date'] = pd.to_datetime(df_history['date'])
            
            # Create a more detailed chart
            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=df_history['date'], 
                y=df_history['score'],
                mode='lines+markers',
                name='Recovery Score',
                line=dict(color='#1f77b4', width=3),
                marker=dict(size=8)
            ))
            
            # Add colored zones
            fig.add_hline(y=80, line_dash="dash", line_color="green", 
                         annotation_text="Excellent", annotation_position="bottom right")
            fig.add_hline(y=65, line_dash="dash", line_color="yellow", 
                         annotation_text="Good", annotation_position="bottom right")
            fig.add_hline(y=50, line_dash="dash", line_color="orange", 
                         annotation_text="Moderate", annotation_position="bottom right")
            fig.add_hline(y=35, line_dash="dash", line_color="red", 
                         annotation_text="Poor", annotation_position="bottom right")
            
            fig.update_layout(
                title='Recovery Score Trend',
                xaxis_title='Date',
                yaxis_title='Score',
                height=300,
                showlegend=False,
                yaxis=dict(range=[0, 100])
            )
            st.plotly_chart(fig, use_container_width=True)
            
            # Show recent scores
            st.subheader("Recent Scores")
            for record in st.session_state.history[-5:]:
                category, color, emoji = recovery_app.get_recovery_category(record['score'])
                st.markdown(f"{emoji} **{record['date']}**: {record['score']:.1f}")
                
            # Show statistics
            if len(st.session_state.history) > 1:
                avg_score = np.mean([r['score'] for r in st.session_state.history])
                latest_score = st.session_state.history[-1]['score']
                trend = "📈" if latest_score > avg_score else "📉"
                st.markdown(f"**Average**: {avg_score:.1f} | **Trend**: {trend}")
        else:
            st.info("Complete your first assessment to see history!")
    
    # Main assessment form
    st.header("🔍 Today's Recovery Assessment")
    
    with st.form("recovery_form"):
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Sleep & Rest")
            sleep_quality = st.select_slider(
                "How was your sleep quality last night?",
                options=[1, 2, 3, 4, 5],
                format_func=lambda x: {1: "Very Poor", 2: "Poor", 3: "Fair", 4: "Good", 5: "Excellent"}[x],
                value=3
            )
            
            sleep_hours = st.slider(
                "How many hours did you sleep?",
                min_value=3.0, max_value=12.0, value=7.5, step=0.5
            )
            
            st.subheader("Physical State")
            soreness_level = st.select_slider(
                "Overall muscle soreness/stiffness?",
                options=[1, 2, 3, 4, 5],
                format_func=lambda x: {1: "None", 2: "Minimal", 3: "Moderate", 4: "High", 5: "Very High"}[x],
                value=2
            )
        
        with col2:
            st.subheader("Energy & Mood")
            energy_level = st.select_slider(
                "Current energy level?",
                options=[1, 2, 3, 4, 5],
                format_func=lambda x: {1: "Very Low", 2: "Low", 3: "Moderate", 4: "High", 5: "Very High"}[x],
                value=3
            )
            
            mood_score = st.select_slider(
                "How's your mood today?",
                options=[1, 2, 3, 4, 5],
                format_func=lambda x: {1: "Very Poor", 2: "Poor", 3: "Neutral", 4: "Good", 5: "Great"}[x],
                value=3
            )
            
            st.subheader("Heart Rate Variability (Optional)")
            hrv_available = st.checkbox("I have HRV data from a wearable device")
            
            hrv_trend = None
            if hrv_available:
                hrv_trend = st.selectbox(
                    "HRV compared to your baseline:",
                    ["much_lower", "lower", "normal", "higher", "much_higher"],
                    format_func=lambda x: x.replace("_", " ").title()
                )
        
        submitted = st.form_submit_button("Calculate Recovery Score", type="primary")
    
    # Handle form submission outside the form
    if submitted:
        # Collect responses
        responses = {
            'sleep_quality': sleep_quality,
            'sleep_hours': sleep_hours,
            'soreness_level': soreness_level,
            'energy_level': energy_level,
            'mood_score': mood_score,
            'hrv_available': hrv_available,
            'hrv_trend': hrv_trend
        }
        
        # Calculate score
        with st.spinner("Calculating your recovery score..."):
            score = recovery_app.calculate_base_score(responses)
            category, color, emoji = recovery_app.get_recovery_category(score)
            
            # Store in history
            st.session_state.history.append({
                'date': datetime.now().strftime('%Y-%m-%d'),
                'score': score,
                'category': category
            })
            
            # Display results
            st.success("Assessment Complete!")
            
            # Score display
            col1, col2, col3 = st.columns([1, 2, 1])
            with col2:
                st.markdown(f"""
                <div style="text-align: center; padding: 20px; border-radius: 10px; background-color: {color}20; border: 2px solid {color};">
                    <h1 style="color: {color}; margin: 0;">{emoji} {score:.1f}/100</h1>
                    <h3 style="color: {color}; margin: 10px 0;">{category}</h3>
                </div>
                """, unsafe_allow_html=True)
            
            # Get AI recommendations
            with st.spinner("Generating personalized recommendations..."):
                recommendations = recovery_app.get_ai_recommendations(score, responses)
            
            st.header("🤖 AI-Powered Recommendations")
            st.markdown(recommendations)
            
            # Quick action buttons (outside the form)
            st.header("⚡ Quick Actions")
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                if st.button("📱 Set Reminder"):
                    st.session_state.reminder_set = True
                    st.success("✅ Reminder set! Come back tomorrow at the same time for your next assessment.")
                    st.balloons()
            
            with col2:
                if st.button("📊 View Detailed Trends"):
                    st.session_state.show_detailed_trends = True
            
            with col3:
                if st.button("💡 Recovery Tips"):
                    with st.expander("🔍 Additional Recovery Tips", expanded=True):
                        st.markdown("""
                        **General Recovery Strategies:**
                        - 🛌 **Sleep**: Maintain consistent sleep schedule (7-9 hours)
                        - 💧 **Hydration**: Drink 2-3L water daily, more if training hard
                        - 🥗 **Nutrition**: Eat protein within 2 hours post-workout
                        - 🧘 **Stress Management**: Practice meditation or deep breathing
                        - 🚶 **Active Recovery**: Light walks, yoga, or swimming
                        - ❄️ **Cold Therapy**: Ice baths or cold showers can help
                        - 🔥 **Heat Therapy**: Saunas can improve circulation
                        - 📱 **Screen Time**: Limit blue light 1 hour before bed
                        """)
            
            with col4:
                if st.button("🔄 New Assessment"):
                    # Clear the current session results to start fresh
                    for key in ['show_detailed_trends', 'reminder_set']:
                        if key in st.session_state:
                            st.session_state[key] = False
                    st.rerun()
            
            # Show reminder status
            if st.session_state.reminder_set:
                st.info("🔔 Daily reminder is active! Check back tomorrow.")
            
            # Show detailed trends if requested
            if st.session_state.show_detailed_trends and len(st.session_state.history) > 1:
                st.header("📈 Detailed Recovery Analysis")
                
                df_analysis = pd.DataFrame(st.session_state.history)
                df_analysis['date'] = pd.to_datetime(df_analysis['date'])
                
                col1, col2 = st.columns(2)
                
                with col1:
                    # Recovery score distribution
                    fig_dist = px.histogram(df_analysis, x='score', nbins=10, 
                                          title='Recovery Score Distribution',
                                          color_discrete_sequence=['#1f77b4'])
                    fig_dist.update_layout(height=300)
                    st.plotly_chart(fig_dist, use_container_width=True)
                
                with col2:
                    # Weekly patterns (if enough data)
                    if len(df_analysis) >= 7:
                        df_analysis['day_of_week'] = df_analysis['date'].dt.day_name()
                        weekly_avg = df_analysis.groupby('day_of_week')['score'].mean().reset_index()
                        
                        # Reorder days
                        day_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
                        weekly_avg['day_of_week'] = pd.Categorical(weekly_avg['day_of_week'], categories=day_order, ordered=True)
                        weekly_avg = weekly_avg.sort_values('day_of_week')
                        
                        fig_weekly = px.bar(weekly_avg, x='day_of_week', y='score',
                                          title='Average Score by Day of Week',
                                          color_discrete_sequence=['#2ca02c'])
                        fig_weekly.update_layout(height=300, xaxis_title='Day', yaxis_title='Average Score')
                        st.plotly_chart(fig_weekly, use_container_width=True)
                    else:
                        st.info("📅 Track for a week to see daily patterns!")
                
                # Recovery insights
                st.subheader("🧠 Recovery Insights")
                scores = [r['score'] for r in st.session_state.history]
                
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("Average Score", f"{np.mean(scores):.1f}", 
                             delta=f"{scores[-1] - np.mean(scores[:-1]):.1f}" if len(scores) > 1 else None)
                with col2:
                    st.metric("Best Score", f"{max(scores):.1f}")
                with col3:
                    st.metric("Lowest Score", f"{min(scores):.1f}")
                
                # Trend analysis
                if len(scores) >= 3:
                    recent_trend = np.mean(scores[-3:]) - np.mean(scores[:-3])
                    if recent_trend > 5:
                        st.success("📈 Great! Your recovery is trending upward!")
                    elif recent_trend < -5:
                        st.warning("📉 Your recovery scores are declining. Consider more rest.")
                    else:
                        st.info("📊 Your recovery is stable.")
                
                # Hide detailed trends button
                if st.button("🔽 Hide Detailed Analysis"):
                    st.session_state.show_detailed_trends = False
                    st.rerun()
    
    # Footer
    st.markdown("---")
    st.markdown("""
    <div style="text-align: center; color: gray;">
        <p>💡 <strong>Tip:</strong> Consistency is key! Assess your recovery daily for best results.</p>
        <p>⚠️ This tool is for informational purposes only. Consult healthcare professionals for medical advice.</p>
    </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()