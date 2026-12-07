import streamlit as st
import requests
from uuid import uuid4

st.set_page_config(page_title="ReturnDesk", page_icon="🛒")

st.title("ReturnDesk")
st.caption("AI Customer Support Assistant")

API_URL = "http://127.0.0.1:8000/chat"

if "thread_id" not in st.session_state:
    st.session_state.thread_id = str(uuid4())

if "messages" not in st.session_state:
    st.session_state.messages = []

if "status" not in st.session_state:
    st.session_state.status = "completed"

if st.sidebar.button("New Chat"):
    st.session_state.thread_id = str(uuid4())
    st.session_state.messages = []
    st.session_state.status = "completed"
    st.rerun()

if not st.session_state.messages:
    with st.chat_message("assistant"):
        st.write(
            "Welcome to ReturnDesk! I can help you with "
            "product returns and damaged-item replacements. "
            "How can I assist you today?"
        )

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.write(message["content"])

prompt = None

if st.session_state.status in ("case_resolved", "declined"):

    st.info("This conversation has ended.")

    if st.button("Start New Conversation", type="primary"):
        st.session_state.thread_id = str(uuid4())
        st.session_state.messages = []
        st.session_state.status = "completed"
        st.rerun()

elif st.session_state.status == "awaiting_confirmation":

    col1, col2 = st.columns(2)

    if col1.button("Approve", type="primary"):
        prompt = "yes"

    if col2.button("Reject"):
        prompt = "no"

else:
    prompt = st.chat_input("How can we help you?")

if prompt:
    st.session_state.messages.append({
        "role": "user",
        "content": prompt
    })

    with st.chat_message("user"):
        st.write(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Processing..."):
            try:
                response = requests.post(
                    API_URL,
                    json={
                        "thread_id": st.session_state.thread_id,
                        "message": prompt
                    },
                    timeout=60
                )

                response.raise_for_status()

                data = response.json()
                reply = data["reply"]
                st.session_state.status = data["status"]

            except requests.RequestException:
                reply = "Unable to connect to the support service."

        st.write(reply)

    st.session_state.messages.append({
        "role": "assistant",
        "content": reply
    })

    st.rerun()