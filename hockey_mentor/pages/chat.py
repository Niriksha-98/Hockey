import os
import streamlit as st
from dotenv import load_dotenv
load_dotenv()


# System prompt is internal — not exposed in UI
_SYSTEM = """You are a knowledgeable hockey analyst helping someone learn hockey analytics.
Explain concepts clearly and practically. When relevant, include data engineering context:
what the data structures look like, how it's stored, what's derived from raw events.
Be direct and specific. Use real examples. If you don't know something, say so."""


def _ask(messages: list[dict]) -> str:
    try:
        import anthropic
    except ImportError:
        return "dependency missing — run `pip install anthropic`"

    key = os.environ.get("LLM_API_KEY") or os.environ.get("ANTHROPIC_API_KEY", "")
    if not key:
        return (
            "no API key found — add `LLM_API_KEY=...` to your `.env` file and restart.\n\n"
        )

    client = anthropic.Anthropic(api_key=key)
    resp = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=1024,
        system=_SYSTEM,
        messages=messages,
    )
    return resp.content[0].text


STARTERS = [
    "What is Corsi and why does it matter?",
    "Explain xG (expected goals) in hockey",
    "How does puck tracking data work structurally?",
    "What data pipelines does a hockey ops team need?",
    "Walk me through icing — when is it called?",
    "How do teams evaluate draft prospects vs NHLers?",
]


def render():
    st.markdown("""
    <div style='font-family:"Barlow Condensed",sans-serif; font-size:2rem;
                font-weight:800; color:#e8f4f8; text-transform:uppercase;
                letter-spacing:0.05em; margin-bottom:0.3rem;'>
        💬 ask a question
    </div>
    <div style='color:#7a9bbf; font-size:0.85rem; margin-bottom:1.2rem;'>
        type in anything you don't understand — rules, stats, how the data works
    </div>
    """, unsafe_allow_html=True)

    if "messages" not in st.session_state:
        st.session_state.messages = []

    if not st.session_state.messages:
        st.markdown("""
        <div style='font-size:0.72rem; color:#7a9bbf; text-transform:uppercase;
                    letter-spacing:0.1em; margin-bottom:0.5rem;'>
            or pick one of these
        </div>
        """, unsafe_allow_html=True)

        cols = st.columns(3)
        for i, q in enumerate(STARTERS):
            with cols[i % 3]:
                if st.button(q, key=f"s_{i}"):
                    st.session_state.messages.append({"role": "user", "content": q})
                    with st.spinner("..."):
                        reply = _ask(st.session_state.messages)
                    st.session_state.messages.append({"role": "assistant", "content": reply})
                    st.rerun()
        st.markdown("<br>", unsafe_allow_html=True)

    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    if prompt := st.chat_input("ask anything about hockey or hockey data..."):
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)
        with st.chat_message("assistant"):
            with st.spinner("..."):
                reply = _ask(st.session_state.messages)
            st.markdown(reply)
        st.session_state.messages.append({"role": "assistant", "content": reply})

    if st.session_state.messages:
        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("clear"):
            st.session_state.messages = []
            st.rerun()
