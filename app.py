import streamlit as st
from google import genai

# 1. Page Configuration
st.set_page_config(page_title="StudyBuddy", page_icon="🚀", layout="wide")

# 2. Bulletproof CSS for Readability & Visible Buttons
st.markdown("""
<style>
    .stApp { background: linear-gradient(135deg, #e6e9f0 0%, #eef1f5 100%); }
    h1, h2, h3, h4, p, [data-testid="stMarkdownContainer"] { color: #1a1a1a !important; }
    .stTabs [data-baseweb="tab-list"] { background-color: white; padding: 10px; border-radius: 10px; box-shadow: 0 2px 4px rgba(0,0,0,0.05); }
    .stTabs [data-baseweb="tab"] { color: #1a1a1a !important; font-weight: bold; }
    div[data-testid="stAlert"] { background-color: rgba(255, 255, 255, 0.95) !important; color: #1a1a1a !important; border-left: 5px solid #4A90E2 !important; box-shadow: 0 4px 6px rgba(0,0,0,0.05); }
    div[data-testid="stAlert"] * { color: #1a1a1a !important; }
    
    /* CRITICAL BUTTON FIX */
    div.stButton > button, div.stFormSubmitButton > button {
        background-color: #4A90E2 !important; color: white !important; font-weight: bold !important;
        border: none !important; border-radius: 8px !important; padding: 10px 24px !important;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1) !important; transition: all 0.3s ease !important;
    }
    div.stButton > button:hover, div.stFormSubmitButton > button:hover { background-color: #357ABD !important; box-shadow: 0 6px 8px rgba(0,0,0,0.15) !important; color: white !important; }
    div.stButton > button p, div.stFormSubmitButton > button p { color: white !important; }
    
    .flashcard-box { background-color: white; padding: 40px; border-radius: 15px; text-align: center; box-shadow: 0 10px 20px rgba(0,0,0,0.1); font-size: 24px; color: #1a1a1a !important; border: 2px solid #4A90E2; margin-bottom: 20px; }
</style>
""", unsafe_allow_html=True)

# 3. Session State Memory
if 'notes' not in st.session_state: st.session_state.notes = []
if 'flashcards' not in st.session_state: st.session_state.flashcards = [{"q": "What is the powerhouse of the cell?", "a": "Mitochondria"}]
if 'fc_index' not in st.session_state: st.session_state.fc_index = 0
if 'show_answer' not in st.session_state: st.session_state.show_answer = False

# 4. Security Sidebar
st.sidebar.title("⚙️ Brain Settings")
api_key = st.sidebar.text_input("Enter your Gemini API Key:", type="password")

# 5. Main Header
st.title("🚀 StudyBuddy")
st.markdown("Welcome to your focused learning area. High contrast, low distractions.")

# 6. Create Tabs
tab1, tab2, tab3, tab4 = st.tabs(["🤖 AI Quick Teacher", "🃏 Flashcard Arena", "🗺️ AI Mind Map", "📝 Smart Notes"])

# --- TAB 1: AI QUICK TEACHER ---
with tab1:
    st.header("Understand dense topics clearly.")
    with st.form(key="quick_teacher_form"):
        topic = st.text_input("What do you want to learn today?", placeholder="e.g., Photosynthesis, Newton's Laws...")
        submit_button = st.form_submit_button(label="Teach Me!")
    
    if submit_button:
        if not api_key:
            st.error("⚠️ Please paste your API Key in the sidebar first!")
        elif topic:
            try:
                client = genai.Client(api_key=api_key)
                prompt = f"Explain the topic '{topic}' to a high school student. Provide two detailed paragraphs of clear explanation. Then, provide 3 important key takeaways as bullet points. Finally, provide one mnemonic device. Do not use more than 2 emojis in the entire response. Keep the tone professional but accessible."
                
                with st.spinner("Writing your lesson..."):
                    response = client.models.generate_content(model='gemini-2.5-flash', contents=prompt)
                st.success(f"**Topic Unlocked:** {topic}")
                st.info(response.text)
                
            except Exception as e:
                # GRACEFUL ERROR HANDLING
                if "503" in str(e) or "demand" in str(e):
                    st.warning("🚦 Google's AI brain is experiencing a temporary traffic jam! Please wait 30 seconds and try again.")
                else:
                    st.error(f"Oops! The brain hit a snag: {e}")
        else:
            st.error("Please type a topic first!")

# --- TAB 2: FLASHCARD ARENA ---
with tab2:
    st.header("AI Flashcard Generator")
    fc_topic = st.text_input("Type a topic to generate a new flashcard:")
    if st.button("Generate Card"):
        if api_key and fc_topic:
            try:
                client = genai.Client(api_key=api_key)
                prompt = f"Create a single, challenging flashcard question and a short answer about '{fc_topic}'. Format your response exactly like this:\nQuestion: [Your question]\nAnswer: [Your answer]"
                
                res = client.models.generate_content(model='gemini-2.5-flash', contents=prompt).text
                q = res.split("Question:")[1].split("Answer:")[0].strip()
                a = res.split("Answer:")[1].strip()
                
                st.session_state.flashcards.append({"q": q, "a": a})
                st.session_state.fc_index = len(st.session_state.flashcards) - 1
                st.session_state.show_answer = False
            except Exception as e:
                if "503" in str(e) or "demand" in str(e):
                    st.warning("🚦 Google's AI brain is experiencing a temporary traffic jam! Please wait 30 seconds and try again.")
                else:
                    st.error("Failed to generate card. Make sure your API key is entered correctly.")
        else:
            st.warning("Please enter your API key and a topic.")

    st.markdown("---")
    current_card = st.session_state.flashcards[st.session_state.fc_index]
    
    if st.session_state.show_answer:
        st.markdown(f'<div class="flashcard-box" style="background-color: #e8f4f8;"><strong>Answer:</strong><br><br>{current_card["a"]}</div>', unsafe_allow_html=True)
    else:
        st.markdown(f'<div class="flashcard-box"><strong>Question:</strong><br><br>{current_card["q"]}</div>', unsafe_allow_html=True)
        
    col1, col2, col3 = st.columns([1, 1, 1])
    with col2:
        if st.button("Flip Card 🔄", use_container_width=True):
            st.session_state.show_answer = not st.session_state.show_answer
            st.rerun()

# --- TAB 3: AI MIND MAP ---
with tab3:
    st.header("AI Concept Breaker")
    st.markdown("Type a massive concept, and the AI will break it down into core sub-topics.")
    mm_topic = st.text_input("Enter a core concept to map out (e.g., The Cell, World War 2):")
    if st.button("Break it Down"):
        if api_key and mm_topic:
            try:
                client = genai.Client(api_key=api_key)
                prompt = f"I am building a mind map. Give me exactly 3 sub-topics that make up the core concept of '{mm_topic}'. For each sub-topic, provide a brief 5-word description. Format strictly as a numbered list."
                
                with st.spinner("Mapping connections..."):
                    res = client.models.generate_content(model='gemini-2.5-flash', contents=prompt).text
                st.success(f"**Core Concept:** {mm_topic}")
                st.info(res)
            except Exception as e:
                if "503" in str(e) or "demand" in str(e):
                    st.warning("🚦 Google's AI brain is experiencing a temporary traffic jam! Please wait 30 seconds and try again.")
                else:
                    st.error("Error generating map. Check your API key.")
        else:
            st.warning("Please enter your API key and a topic.")

# --- TAB 4: SMART NOTES ---
with tab4:
    st.header("Digital Note Taker")
    new_note = st.text_area("Type your study notes here:")
    if st.button("Save Note"):
        if new_note:
            st.session_state.notes.append(new_note)
            st.success("Note saved securely to your session!")
            
    st.markdown("### Your Notebook")
    for i, note in enumerate(st.session_state.notes):
        st.info(f"**Note {i+1}:** {note}")