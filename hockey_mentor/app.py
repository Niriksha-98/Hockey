from dotenv import load_dotenv
load_dotenv()

import streamlit as st

st.set_page_config(
    page_title="hockey-analytics-notes",
    page_icon="🏒",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Global CSS ───────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@400;600;800&family=Inter:wght@300;400;500&display=swap');

:root {
    --ice:   #e8f4f8;
    --deep:  #0a1628;
    --navy:  #0d2240;
    --blue:  #1a6eb5;
    --cyan:  #00b4d8;
    --gold:  #f0a500;
    --red:   #c0392b;
    --muted: #7a9bbf;
}

html, body, [data-testid="stAppViewContainer"] {
    background: var(--deep) !important;
    color: var(--ice) !important;
    font-family: 'Inter', sans-serif;
}

[data-testid="stSidebar"] {
    background: var(--navy) !important;
    border-right: 2px solid var(--blue);
}

h1, h2, h3 {
    font-family: 'Barlow Condensed', sans-serif !important;
    letter-spacing: 0.04em;
    text-transform: uppercase;
}

.stButton > button {
    background: var(--blue) !important;
    color: white !important;
    border: none !important;
    border-radius: 4px !important;
    font-family: 'Barlow Condensed', sans-serif !important;
    font-weight: 600 !important;
    letter-spacing: 0.05em !important;
    text-transform: uppercase !important;
    transition: background 0.2s;
}
.stButton > button:hover {
    background: var(--cyan) !important;
    color: var(--deep) !important;
}

[data-testid="stChatInput"] textarea {
    background: var(--navy) !important;
    color: var(--ice) !important;
    border: 1px solid var(--blue) !important;
}

[data-testid="stChatMessageContent"] {
    background: var(--navy) !important;
    border-radius: 8px;
}

.metric-card {
    background: var(--navy);
    border: 1px solid var(--blue);
    border-radius: 8px;
    padding: 1rem 1.2rem;
    margin-bottom: 0.5rem;
}

.pill {
    display: inline-block;
    background: var(--blue);
    color: white;
    border-radius: 20px;
    padding: 0.15rem 0.7rem;
    font-size: 0.7rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    margin: 0.1rem;
}

.hero-banner {
    background: linear-gradient(135deg, var(--navy) 0%, #0a2a4a 60%, var(--deep) 100%);
    border: 1px solid var(--blue);
    border-radius: 10px;
    padding: 1.5rem 2rem;
    margin-bottom: 1.5rem;
    position: relative;
    overflow: hidden;
}
.hero-banner::before {
    content: "🏒";
    font-size: 8rem;
    position: absolute;
    right: 1rem;
    top: -0.5rem;
    opacity: 0.07;
}

.stSelectbox > div > div, .stTextInput > div > div > input {
    background: var(--navy) !important;
    color: var(--ice) !important;
    border-color: var(--blue) !important;
}

div[data-testid="stTab"] button {
    color: var(--muted) !important;
    font-family: 'Barlow Condensed', sans-serif !important;
    font-weight: 600 !important;
    text-transform: uppercase !important;
    letter-spacing: 0.06em !important;
}
div[data-testid="stTab"] button[aria-selected="true"] {
    color: var(--cyan) !important;
    border-bottom-color: var(--cyan) !important;
}

.stSpinner > div { color: var(--cyan) !important; }
footer { visibility: hidden; }
</style>
""", unsafe_allow_html=True)

# ── Sidebar ──────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style='padding: 1rem 0 0.5rem;'>
        <div style='font-family:"Barlow Condensed",sans-serif; font-size:1.5rem;
                    font-weight:800; color:#00b4d8; letter-spacing:0.04em;'>
            hockey-analytics-notes
        </div>
        <div style='font-size:0.72rem; color:#7a9bbf; margin-top:0.4rem; line-height:1.6;'>
            personal project — learning hockey analytics<br>
            as a data engineer new to sports
        </div>
    </div>
    <hr style='border-color:#1a6eb5; margin: 0.5rem 0 1rem;'>
    """, unsafe_allow_html=True)

    page = st.radio(
        "Navigate",
        ["🏠  Home", "💬  Ask a Question", "📊  Live Stats", "📖  Glossary & Rules", "🛠️  DE Playbook"],
        label_visibility="collapsed",
    )

    st.markdown("""
    <hr style='border-color:#1a6eb5; margin: 1rem 0 0.5rem;'>
    <div style='font-size:0.68rem; color:#7a9bbf; line-height:1.8;'>
        stats: <a href='https://api-web.nhle.com/v1' target='_blank'
                   style='color:#1a6eb5; text-decoration:none;'>NHL API (public)</a><br>
        q&amp;a: needs <code style='color:#00b4d8;'>LLM_API_KEY</code> in .env<br>
        <br>
        <a href='https://github.com/niriksha-narendra/hockey-analytics-notes'
           target='_blank' style='color:#1a6eb5; text-decoration:none;'>
            ⭐ github.com/niriksha-narendra/<br>hockey-analytics-notes
        </a>
    </div>
    """, unsafe_allow_html=True)

# ── Routing ───────────────────────────────────────────────────────────────────
if "🏠" in page:
    from pages import home
    home.render()
elif "💬" in page:
    from pages import chat
    chat.render()
elif "📊" in page:
    from pages import stats
    stats.render()
elif "📖" in page:
    from pages import glossary
    glossary.render()
elif "🛠️" in page:
    from pages import de_playbook
    de_playbook.render()
