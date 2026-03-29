import streamlit as st
import requests

BASE_URL = "http://127.0.0.1:8000/api"

st.set_page_config(page_title="Scheme Copilot", page_icon="🏛️", layout="wide")

st.title("🏛️ Scheme Eligibility Copilot")
st.markdown("Discover government schemes you're eligible for using GenAI.")

# State initialization
if "user_id" not in st.session_state:
    st.session_state.user_id = None
if "schemes" not in st.session_state:
    st.session_state.schemes = None
if "messages" not in st.session_state:
    st.session_state.messages = []

# Sidebar for User Details
with st.sidebar:
    st.header("👤 Your Profile")
    
    with st.form("profile_form"):
        name = st.text_input("Full Name")
        profile_type = st.selectbox("Profile Type", ["Individual", "Student", "Farmer", "MSME"])
        age = st.number_input("Age", min_value=1, max_value=120, value=25)
        income = st.selectbox("Annual Income", ["Below 2 Lakhs", "2 - 5 Lakhs", "5 - 8 Lakhs", "Above 8 Lakhs"])
        category = st.selectbox("Category", ["General", "OBC", "SC", "ST"])
        state = st.text_input("State", value="Maharashtra")
        additional_details = st.text_area("Specific Needs / Keywords", placeholder="e.g. Need education loan, or farm equipment subsidy")
        
        submitted = st.form_submit_button("Find My Schemes")
        
        if submitted:
            user_data = {
                "name": name,
                "profile_type": profile_type,
                "age": age,
                "income": income,
                "category": category,
                "state": state,
                "additional_details": additional_details
            }
            
            with st.spinner("Saving profile..."):
                try:
                    resp = requests.post(f"{BASE_URL}/profile", json=user_data)
                    resp.raise_for_status()
                    st.session_state.user_id = resp.json().get("user_id")
                    st.success(f"Profile saved! ID: {st.session_state.user_id}")
                except Exception as e:
                    st.error(f"Error saving profile: {e}")
                    
            if st.session_state.user_id:
                with st.spinner("Finding eligible schemes using AI... this may take up to a minute."):
                    try:
                        eval_resp = requests.get(f"{BASE_URL}/evaluate_schemes/{st.session_state.user_id}")
                        eval_resp.raise_for_status()
                        st.session_state.schemes = eval_resp.json().get("recommendations")
                    except Exception as e:
                        st.error(f"Error evaluating schemes: {e}")

# Main Layout
if st.session_state.schemes:
    st.subheader("✅ Recommended Schemes")
    st.markdown(st.session_state.schemes)
    
    st.divider()
    
    # Chatbot Interface
    st.subheader("💬 Ask about these schemes")
    
    # Display previous chat messages
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
            
    # Chat input box
    if prompt := st.chat_input("E.g., What are the exact documents needed for Ayushman Bharat?"):
        st.session_state.messages.append({"role": "user", "content": prompt})
        
        with st.chat_message("user"):
            st.markdown(prompt)
            
        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                try:
                    chat_resp = requests.post(f"{BASE_URL}/chat", json={"question": prompt})
                    chat_resp.raise_for_status()
                    answer = chat_resp.json().get("answer")
                    st.markdown(answer)
                    st.session_state.messages.append({"role": "assistant", "content": answer})
                except Exception as e:
                    st.error(f"Error generating chat response: {e}")
else:
    st.info("👈 Please fill out the form in the sidebar to find government schemes you are eligible for.")
    
    st.divider()
    
    st.subheader("Admin Setup")
    st.write("Ensure your FastAPI backend is running before searching (`uvicorn main:app --reload`).")
    if st.button("Ingest Knowledge Base Documents (Run Once)"):
        with st.spinner("Processing scheme PDFs from knowledge base folder..."):
            try:
                ingest_resp = requests.post(f"{BASE_URL}/ingest")
                ingest_resp.raise_for_status()
                st.success(ingest_resp.json().get("message"))
            except Exception as e:
                st.error(f"Failed to ingest documents: {e}")
