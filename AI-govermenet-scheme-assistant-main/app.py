import json
import logging
import os

import requests
import streamlit as st
from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

API_URL = os.getenv("API_URL", "http://localhost:8000").rstrip("/")

SUGGESTED_QUESTIONS = [
    "What scholarships are available for SC students?",
    "What is PM-KISAN and who is eligible?",
    "What documents are needed for PM-JAY?",
    "How to apply for NMMS scholarship?",
    "What health schemes are available for poor families?",
    "What is Atal Pension Yojana and its benefits?",
    "Tell me about Beti Bachao Beti Padhao",
    "What agriculture schemes does the government offer?",
]


def init_session_state():
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "conversation_history" not in st.session_state:
        st.session_state.conversation_history = []


def display_chat_message(role: str, content: str, sources: list | None = None):
    with st.chat_message(role):
        st.markdown(content)
        if sources and role == "assistant":
            with st.expander("Official sources", expanded=False):
                for src in sources:
                    name = src.get("name", "Unknown")
                    url = src.get("url", "")
                    if url:
                        st.markdown(f"- **{name}**: [Verify on official website]({url})")
                    else:
                        st.markdown(f"- **{name}**")


def call_api(question: str, history: list) -> dict:
    try:
        payload = {"question": question}
        if history:
            payload["conversation_history"] = history[-6:]
        response = requests.post(f"{API_URL}/chat", json=payload, timeout=60)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.ConnectionError:
        return {"answer": f"Could not connect to the backend at {API_URL}.", "sources": [], "chunks_used": 0}
    except requests.exceptions.Timeout:
        return {"answer": "The request timed out. Please try again.", "sources": [], "chunks_used": 0}
    except Exception as exc:
        logger.exception("API request failed")
        return {"answer": f"An error occurred: {exc}", "sources": [], "chunks_used": 0}


def main():
    st.set_page_config(page_title="Government Scheme Assistant", page_icon="🏛️", layout="wide")
    init_session_state()
    st.title("🏛️ AI Government Scheme Assistant")
    st.caption("Ask about Indian government schemes. Answers are grounded in retrieved official-source data.")

    with st.sidebar:
        st.header("About")
        st.markdown("Information about Indian government schemes from official sources. Always verify eligibility with the linked authority.")
        st.divider()
        st.header("Suggested Questions")
        for question in SUGGESTED_QUESTIONS:
            if st.button(question, key=f"sug_{question[:20]}", use_container_width=True):
                st.session_state.pending_question = question
        st.divider()
        st.caption(f"Backend: `{API_URL}`")
        if st.button("Clear Chat", use_container_width=True):
            st.session_state.messages = []
            st.session_state.conversation_history = []
            st.rerun()

    question = st.session_state.pop("pending_question", None) or st.chat_input("Ask about any government scheme...")
    if question:
        st.session_state.messages.append({"role": "user", "content": question})
        st.session_state.conversation_history.append({"role": "user", "content": question})
        with st.spinner("Searching government schemes..."):
            result = call_api(question, st.session_state.conversation_history)
        st.session_state.messages.append({"role": "assistant", "content": result.get("answer", "No answer returned."), "sources": result.get("sources", [])})
        st.session_state.conversation_history.append({"role": "assistant", "content": result.get("answer", "")})

    for message in st.session_state.messages:
        display_chat_message(message["role"], message["content"], message.get("sources"))


if __name__ == "__main__":
    main()
