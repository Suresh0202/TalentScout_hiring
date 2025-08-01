import streamlit as st
import requests
from prompts import greeting_prompt, tech_stack_prompt
from utils import save_candidate_data

st.set_page_config(page_title="TalentScout - Gemini", layout="centered")
st.title("🤖 TalentScout - Hiring Assistant chatbot")


genai_api_key = st.secrets["GEMINI_API_KEY"]
model = "gemini-2.0-flash"
genai_api_url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={genai_api_key}"


if 'stage' not in st.session_state:
    st.session_state.stage = 0
    st.session_state.candidate_info = {}
    st.session_state.tech_stack = ""
    st.session_state.questions = ""

def get_questions_from_gemini(tech_stack):
    prompt = f"""
You are a technical recruiter.

Generate 3–5 technical questions based on the following tech stack:
{tech_stack}

Ensure questions are practical and assess varying levels of skill.
"""
    data = {
        "contents": [{
            "parts": [{"text": prompt}]
        }]
    }
    try:
        response = requests.post(genai_api_url, json=data)
        response.raise_for_status()
        candidates = response.json().get("candidates", [])
        if candidates:
            return candidates[0]["content"]["parts"][0]["text"]
        else:
            return "No questions generated."
    except Exception as e:
        return f"Error from Gemini API: {e}"


if st.session_state.stage == 0:
    st.markdown(greeting_prompt())
    if st.button("Start Chat"):
        st.session_state.stage = 1


elif st.session_state.stage == 1:
    st.subheader("📋 Candidate Information")
    with st.form("candidate_form"):
        name = st.text_input("Full Name")
        email = st.text_input("Email Address")
        phone = st.text_input("Phone Number")
        experience = st.slider("Years of Experience", 0, 30, 1)
        position = st.text_input("Desired Position")
        location = st.text_input("Current Location")
        submitted = st.form_submit_button("Submit")

        if submitted:
            st.session_state.candidate_info = {
                "name": name,
                "email": email,
                "phone": phone,
                "experience": experience,
                "position": position,
                "location": location
            }
            save_candidate_data(st.session_state.candidate_info)
            st.session_state.stage = 2
            
elif st.session_state.stage == 2:
    st.markdown(tech_stack_prompt())
    stack = st.text_area("Enter your tech stack (comma separated)", placeholder="e.g., Python, Django, React")
    if st.button("Generate Questions") and stack.strip():
        st.session_state.tech_stack = stack
        with st.spinner("Generating questions using Gemini..."):
            st.session_state.questions = get_questions_from_gemini(stack)
        st.session_state.stage = 3


elif st.session_state.stage == 3:
    st.subheader("🧠 Your Technical Questions")
    st.markdown(st.session_state.questions)
    if st.button("End Chat"):
        st.session_state.stage = 4


elif st.session_state.stage == 4:
    st.success("✅ Thank you! We'll contact you with the next steps.")
