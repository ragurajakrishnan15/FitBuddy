import streamlit as st
import google.generativeai as genai
import os
from dotenv import load_dotenv
import requests
from bs4 import BeautifulSoup
import time
import random

# Load Gemini API key securely
load_dotenv()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

if not GEMINI_API_KEY:
    st.error("⚠️ GEMINI_API_KEY not found! Please add it to your .env file.")
    st.stop()

genai.configure(api_key=GEMINI_API_KEY)

st.title("🏋️ Fitness Injury Risk Predictor & Q&A")
st.markdown("*Your AI-powered guide to preventing gym and fitness injuries*")

# Comprehensive fitness injury content database
FITNESS_INJURY_CONTENT = {
    "general": """
COMMON GYM AND FITNESS INJURIES:

UPPER BODY INJURIES:
1. Shoulder Impingement - Caused by repetitive overhead movements, poor form in shoulder presses
2. Rotator Cuff Tears - From heavy lifting without proper warm-up, sudden jerky movements
3. Tennis/Golfer's Elbow - Overuse of forearm muscles, improper grip techniques
4. Wrist Strains - Poor wrist positioning during push-ups, planks, or heavy lifting
5. Neck Strains - Poor posture during exercises, sudden head movements

LOWER BODY INJURIES:
1. Knee Injuries (ACL, MCL tears) - Poor landing mechanics, sudden direction changes
2. Ankle Sprains - Unstable surfaces, inadequate footwear, poor balance
3. Hip Flexor Strains - Tight hip muscles, sudden acceleration movements
4. Hamstring Strains - Muscle imbalances, inadequate warm-up
5. Shin Splints - Overuse, poor running technique, inadequate footwear

BACK INJURIES:
1. Lower Back Strains - Poor lifting technique, weak core muscles
2. Herniated Discs - Heavy lifting with rounded back, twisting under load
3. Muscle Spasms - Sudden movements, muscle fatigue

PREVENTION STRATEGIES:
- Proper warm-up (5-10 minutes dynamic movements)
- Progressive overload - gradual increase in intensity
- Correct form and technique
- Adequate rest and recovery
- Balanced training programs
- Proper hydration and nutrition
- Quality sleep (7-9 hours)
- Regular stretching and mobility work

RISK FACTORS:
- Previous injury history
- Poor movement patterns
- Muscle imbalances
- Inadequate recovery time
- Overtraining
- Poor nutrition
- Dehydration
- Inadequate sleep
- Age and fitness level
- Environmental factors

TREATMENT PRINCIPLES:
- RICE protocol (Rest, Ice, Compression, Elevation)
- Progressive rehabilitation
- Professional medical assessment for severe injuries
- Gradual return to activity
- Address underlying causes
""",
    
    "shoulder": """
SHOULDER INJURIES IN FITNESS:

COMMON SHOULDER INJURIES:
1. Shoulder Impingement Syndrome
2. Rotator Cuff Tendonitis/Tears
3. Shoulder Dislocation/Instability
4. AC Joint Injuries
5. Frozen Shoulder

CAUSES:
- Overhead pressing movements with poor form
- Muscle imbalances (weak posterior deltoids, tight chest)
- Inadequate warm-up
- Sudden increases in training volume
- Poor posture from desk work

PREVENTION:
- Balanced training (pull exercises for every push)
- Proper shoulder blade mobility
- Rotator cuff strengthening
- Correct pressing technique
- Adequate rest between sessions

EXERCISES TO AVOID/MODIFY:
- Behind-the-neck presses
- Upright rows (wide grip)
- Dips (if experiencing pain)
- Bench press (lower to chest level only)
""",
    
    "knee": """
KNEE INJURIES IN FITNESS:

COMMON KNEE INJURIES:
1. Patellofemoral Pain Syndrome (Runner's Knee)
2. IT Band Syndrome
3. ACL/MCL Injuries
4. Meniscus Tears
5. Patellar Tendonitis (Jumper's Knee)

CAUSES:
- Poor landing mechanics
- Muscle imbalances (weak glutes, tight hip flexors)
- Overuse and inadequate recovery
- Poor footwear
- Sudden direction changes

PREVENTION:
- Strengthen glutes and hip muscles
- Improve landing technique
- Progressive training increases
- Proper footwear for activity
- Balance and proprioception training

HIGH-RISK ACTIVITIES:
- Plyometric exercises
- Deep squats with poor form
- Running on hard surfaces
- Sports with cutting movements
""",
    
    "back": """
BACK INJURIES IN FITNESS:

COMMON BACK INJURIES:
1. Lower Back Strain/Sprain
2. Herniated/Bulging Discs
3. Muscle Spasms
4. Facet Joint Dysfunction
5. Sacroiliac Joint Dysfunction

CAUSES:
- Poor lifting technique (rounded back)
- Weak core muscles
- Hip mobility restrictions
- Sudden twisting under load
- Muscle imbalances

PREVENTION:
- Master proper lifting technique
- Strengthen core muscles
- Maintain hip and thoracic spine mobility
- Progressive loading
- Avoid morning heavy lifting (spine is more vulnerable)

DANGEROUS MOVEMENTS:
- Deadlifts with rounded back
- Good mornings with heavy weight
- Twisting while lifting
- Sit-ups with hands behind head
"""
}

def get_random_user_agent():
    user_agents = [
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:109.0) Gecko/20100101 Firefox/121.0",
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10.15; rv:109.0) Gecko/20100101 Firefox/121.0"
    ]
    return random.choice(user_agents)

def get_fitness_sources_by_topic(topic):
    """Get relevant fitness/medical sources based on the injury topic"""
    base_sources = {
        "general": [
            {
                "name": "Mayo Clinic - Exercise Safety",
                "url": "https://www.mayoclinic.org/healthy-lifestyle/fitness/in-depth/fitness/art-20048269",
                "content_selector": [".content", ".main-content", "article"]
            },
            {
                "name": "WebMD - Fitness Injuries",
                "url": "https://www.webmd.com/fitness-exercise/features/avoid-common-workout-injuries",
                "content_selector": [".article-page", ".content-wrapper", "article"]
            }
        ],
        "shoulder": [
            {
                "name": "Mayo Clinic - Shoulder Pain",
                "url": "https://www.mayoclinic.org/diseases-conditions/shoulder-pain/symptoms-causes/syc-20374151",
                "content_selector": [".content", ".main-content", "article"]
            },
            {
                "name": "Cleveland Clinic - Shoulder Injuries",
                "url": "https://my.clevelandclinic.org/health/diseases/17482-shoulder-injuries",
                "content_selector": [".body-copy", ".main-content", "article"]
            }
        ],
        "knee": [
            {
                "name": "Mayo Clinic - Knee Pain",
                "url": "https://www.mayoclinic.org/diseases-conditions/knee-pain/symptoms-causes/syc-20350849",
                "content_selector": [".content", ".main-content", "article"]
            },
            {
                "name": "WebMD - Knee Injuries",
                "url": "https://www.webmd.com/pain-management/knee-pain/understanding-knee-problems-basics",
                "content_selector": [".article-page", ".content-wrapper", "article"]
            }
        ],
        "back": [
            {
                "name": "Mayo Clinic - Back Pain",
                "url": "https://www.mayoclinic.org/diseases-conditions/back-pain/symptoms-causes/syc-20369906",
                "content_selector": [".content", ".main-content", "article"]
            },
            {
                "name": "Cleveland Clinic - Lower Back Pain",
                "url": "https://my.clevelandclinic.org/health/diseases/7936-lower-back-pain",
                "content_selector": [".body-copy", ".main-content", "article"]
            }
        ]
    }
    
    # Determine topic from query
    query_lower = topic.lower()
    if any(word in query_lower for word in ['shoulder', 'rotator', 'impingement']):
        return base_sources.get("shoulder", base_sources["general"])
    elif any(word in query_lower for word in ['knee', 'acl', 'mcl', 'patella']):
        return base_sources.get("knee", base_sources["general"])
    elif any(word in query_lower for word in ['back', 'spine', 'disc', 'lumbar']):
        return base_sources.get("back", base_sources["general"])
    else:
        return base_sources["general"]

def try_fitness_medical_sources(query="fitness injury"):
    """Try to fetch content from fitness and medical sources"""
    sources = get_fitness_sources_by_topic(query)
    
    for source in sources:
        st.info(f"Trying {source['name']}...")
        content = fetch_page_content_advanced(source['url'], source['content_selector'])
        if content:
            st.success(f"✅ Successfully fetched from {source['name']}")
            return content, source['name'], source['url']
        time.sleep(2)  # Be respectful between requests
    
    return None, None, None

def fetch_page_content_advanced(url, content_selectors=None):
    """Advanced web scraping with multiple fallback strategies"""
    headers = {
        "User-Agent": get_random_user_agent(),
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.9",
        "Accept-Encoding": "gzip, deflate, br",
        "Connection": "keep-alive",
        "Upgrade-Insecure-Requests": "1",
        "Sec-Fetch-Dest": "document",
        "Sec-Fetch-Mode": "navigate",
        "Sec-Fetch-Site": "none",
        "Cache-Control": "max-age=0"
    }
    
    session = requests.Session()
    session.headers.update(headers)
    
    try:
        time.sleep(random.uniform(1, 3))
        response = session.get(url, timeout=15)
        st.info(f"Status: {response.status_code} for {url}")
        
        if response.status_code == 403:
            st.warning("403 Forbidden - Website is blocking requests")
            return ""
        elif response.status_code != 200:
            st.warning(f"HTTP {response.status_code} - Unable to fetch content")
            return ""
        
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # Remove unwanted elements
        for element in soup(['script', 'style', 'nav', 'header', 'footer', 'aside']):
            element.decompose()
        
        content_text = ""
        
        if content_selectors:
            for selector in content_selectors:
                content = soup.select_one(selector)
                if content:
                    content_text = content.get_text(separator=' ', strip=True)
                    if len(content_text) > 500:
                        break
        
        if not content_text or len(content_text) < 500:
            selectors = [
                'article', 'main', '.content', '.main-content', 
                '.article-content', '.post-content', '.entry-content',
                '[role="main"]', '#content', '#main-content'
            ]
            
            for selector in selectors:
                elements = soup.select(selector)
                if elements:
                    content_text = ' '.join([el.get_text(separator=' ', strip=True) for el in elements])
                    if len(content_text) > 500:
                        break
        
        if not content_text or len(content_text) < 200:
            elements = soup.find_all(['p', 'h1', 'h2', 'h3', 'h4', 'li'])
            content_text = ' '.join([el.get_text(strip=True) for el in elements if el.get_text(strip=True)])
        
        content_text = ' '.join(content_text.split())
        return content_text if len(content_text) > 100 else ""
        
    except Exception as e:
        st.error(f"Error fetching {url}: {str(e)}")
        return ""

def get_relevant_content(query):
    """Get the most relevant built-in content based on the query"""
    query_lower = query.lower()
    
    if any(word in query_lower for word in ['shoulder', 'rotator', 'impingement', 'overhead']):
        return FITNESS_INJURY_CONTENT["shoulder"]
    elif any(word in query_lower for word in ['knee', 'acl', 'mcl', 'patella', 'runner']):
        return FITNESS_INJURY_CONTENT["knee"]
    elif any(word in query_lower for word in ['back', 'spine', 'disc', 'lumbar', 'deadlift']):
        return FITNESS_INJURY_CONTENT["back"]
    else:
        return FITNESS_INJURY_CONTENT["general"]

# UI Components
st.sidebar.title("🎯 Injury Categories")
injury_category = st.sidebar.selectbox(
    "Select injury category for focused advice:",
    ["General Fitness", "Shoulder Injuries", "Knee Injuries", "Back Injuries"]
)

st.subheader("📊 Data Source Options")
source_option = st.radio(
    "Choose content source:",
    ["Try Web Scraping", "Use Built-in Fitness Database", "Both (Recommended)"]
)

user_query = st.text_input(
    "Ask about fitness injuries, prevention, or risk assessment:", 
    placeholder="e.g., How can I prevent shoulder injuries while bench pressing?"
)

if st.button("🔍 Get Answer") and user_query.strip():
    content_found = False
    source_info = "Built-in fitness injury database"
    content_to_use = get_relevant_content(user_query)
    
    if source_option in ["Try Web Scraping", "Both (Recommended)"]:
        with st.spinner("Fetching from medical and fitness websites..."):
            scraped_content, source_name, source_url = try_fitness_medical_sources(user_query)
            
            if scraped_content and len(scraped_content) > 500:
                content_to_use = scraped_content
                source_info = f"{source_name} ({source_url})"
                content_found = True
                st.success(f"✅ Successfully scraped content from {source_name}")
            else:
                st.warning("⚠️ Web scraping failed, using built-in fitness content")
    
    # Generate answer using Gemini
    with st.spinner("Generating personalized fitness advice..."):
        try:
            prompt = f"""You are a fitness injury prevention expert and sports medicine AI assistant. Use the following content to provide comprehensive, actionable advice.

Content:
{content_to_use}

Question: {user_query}

Please provide a detailed response that includes:

🎯 DIRECT ANSWER: Address the specific question asked

⚠️ INJURY RISK ASSESSMENT: Identify potential risk factors mentioned

🛡️ PREVENTION STRATEGIES: Specific techniques to prevent the injury/issue

🏋️ EXERCISE MODIFICATIONS: Safe alternatives or form corrections

📊 RISK FACTORS: Personal factors that increase injury risk

🚨 RED FLAGS: When to seek medical attention

💡 EXPERT TIPS: Additional advice for optimal safety

Format your response clearly with appropriate sections and emojis. Be specific about exercise technique, sets/reps when relevant, and progressive approaches."""

            model = genai.GenerativeModel('gemini-1.5-flash')
            response = model.generate_content(prompt)
            answer = response.text
            
            st.success("🤖 Expert Fitness Advice:")
            st.write(answer)
            
            st.info(f"📚 Content Source: {source_info}")
            
            if content_found:
                st.success("✅ Answer based on live medical/fitness website content")
            else:
                st.info("ℹ️ Answer based on comprehensive fitness injury database")
                
        except Exception as e:
            st.error(f"Error generating answer: {str(e)}")

# Suggested questions section organized by category
st.subheader("💡 Popular Questions by Category")

question_categories = {
    "🏋️ General Prevention": [
        "What are the most common gym injuries and how to prevent them?",
        "How should I warm up before lifting weights?",
        "What are the signs of overtraining?",
        "How much rest do I need between workout sessions?"
    ],
    "💪 Upper Body": [
        "How can I prevent shoulder injuries while bench pressing?",
        "What causes tennis elbow and how to avoid it?",
        "Is behind-the-neck pressing safe?",
        "How to prevent wrist pain during push-ups?"
    ],
    "🦵 Lower Body": [
        "How to prevent knee injuries during squats?",
        "What causes shin splints and how to avoid them?",
        "How to prevent ankle sprains during plyometrics?",
        "What are the best exercises for hip flexor health?"
    ],
    "🧠 Form & Technique": [
        "What's the proper deadlift form to prevent back injury?",
        "How deep should I squat to avoid knee problems?",
        "What's the safest way to increase workout intensity?",
        "How to recognize muscle imbalances?"
    ]
}

selected_category = st.selectbox("Choose question category:", list(question_categories.keys()))

cols = st.columns(2)
for i, question in enumerate(question_categories[selected_category]):
    col = cols[i % 2]
    if col.button(question, key=f"q_{selected_category}_{i}"):
        st.rerun()

# Injury Risk Assessment Tool
st.subheader("⚡ Quick Injury Risk Assessment")
with st.expander("Take a quick risk assessment"):
    st.write("**Answer these questions to get personalized injury prevention advice:**")
    
    experience_level = st.select_slider(
        "Fitness Experience Level:",
        options=["Beginner (< 6 months)", "Intermediate (6 months - 2 years)", "Advanced (2+ years)"]
    )
    
    workout_frequency = st.select_slider(
        "Workout Frequency:",
        options=["1-2 times/week", "3-4 times/week", "5-6 times/week", "Daily"]
    )
    
    injury_history = st.multiselect(
        "Previous Injuries (select all that apply):",
        ["None", "Shoulder", "Back", "Knee", "Ankle", "Wrist", "Neck", "Other"]
    )
    
    current_issues = st.multiselect(
        "Current Pain/Discomfort:",
        ["None", "Lower back tightness", "Shoulder stiffness", "Knee discomfort", "Wrist pain", "Neck tension"]
    )
    
    if st.button("Get Risk Assessment"):
        risk_factors = []
        recommendations = []
        
        if "Daily" in workout_frequency:
            risk_factors.append("High training frequency - increased overuse injury risk")
            recommendations.append("Ensure adequate rest days and vary intensity")
        
        if "Beginner" in experience_level and ("5-6 times/week" in workout_frequency or "Daily" in workout_frequency):
            risk_factors.append("New to exercise with high frequency - technique may suffer")
            recommendations.append("Focus on form over frequency, consider 3-4 sessions per week")
        
        if len(injury_history) > 2 and "None" not in injury_history:
            risk_factors.append("Multiple previous injuries - increased re-injury risk")
            recommendations.append("Focus on injury-specific prevention exercises")
        
        if len(current_issues) > 1 and "None" not in current_issues:
            risk_factors.append("Multiple current pain areas - possible movement compensations")
            recommendations.append("Consider professional movement screening")
        
        if risk_factors:
            st.warning("⚠️ **Identified Risk Factors:**")
            for risk in risk_factors:
                st.write(f"• {risk}")
            
            st.info("💡 **Recommendations:**")
            for rec in recommendations:
                st.write(f"• {rec}")
        else:
            st.success("✅ **Low injury risk profile** - Keep up the good work!")

# Debug section
with st.expander("🔧 Debug Information"):
    st.write("**Current Configuration:**")
    st.write(f"- Gemini API Key: {'✅ Configured' if GEMINI_API_KEY else '❌ Missing'}")
    st.write(f"- Fitness Content Categories: {len(FITNESS_INJURY_CONTENT)} databases")
    st.write("- Medical Sources: Mayo Clinic, WebMD, Cleveland Clinic")
    st.write(f"- Selected Category: {injury_category}")
    
    if st.button("Test Single URL"):
        test_url = st.text_input("Enter URL to test:", "https://www.mayoclinic.org/healthy-lifestyle/fitness/in-depth/fitness/art-20048269")
        if test_url:
            content = fetch_page_content_advanced(test_url)
            if content:
                st.success(f"✅ Successfully fetched {len(content)} characters")
                st.text_area("Preview:", content[:500] + "..." if len(content) > 500 else content)
            else:
                st.error("❌ Failed to fetch content")