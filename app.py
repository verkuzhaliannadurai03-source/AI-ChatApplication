
import streamlit as st
from google import genai
from google.genai import types

# Page settings
st.set_page_config(
    page_title="AI Chat Application",
    page_icon="🤖"
)

st.title("🤖 AI Chat Application")
st.write("Welcome! Ask me anything.")

# API authentication
try:
    api_key = st.secrets["GEMINI_API_KEY"]
    client = genai.Client(api_key=api_key)
except Exception:
    st.error("API key not found. Check secrets.toml.")
    st.stop()

# Custom instructions
st.sidebar.title("Chat Settings")

instruction = st.sidebar.text_area(
    "Enter your custom instructions",
    "You are a helpful AI assistant. Explain everything in simple English."
)

# Clear conversation
if st.sidebar.button("Clear Chat"):
    st.session_state.messages = []
    st.rerun()

# Chat history
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display previous messages
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.write(msg["content"])

# User input
question = st.chat_input("Type your question here...")

if question:

    st.session_state.messages.append({
        "role": "user",
        "content": question
    })

    with st.chat_message("user"):
        st.write(question)

    try:
        # Use recent conversation history
        recent_messages = st.session_state.messages[-10:]

        conversation = []

        for msg in recent_messages:
            role = "user" if msg["role"] == "user" else "model"

            conversation.append(
                types.Content(
                    role=role,
                    parts=[types.Part(text=msg["content"])]
                )
            )

        with st.chat_message("assistant"):
            with st.spinner("AI is thinking..."):

                response = client.models.generate_content(
                    model="gemini-2.5-flash",
                    contents=conversation,
                    config=types.GenerateContentConfig(
                        system_instruction=instruction,
                        temperature=0.7,
                        max_output_tokens=500
                    )
                )

                answer = response.text or "No response received."

                st.write(answer)

        st.session_state.messages.append({
            "role": "assistant",
            "content": answer
        })

    except Exception as error:
        st.error(f"API Error: {error}")
