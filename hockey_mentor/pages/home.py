import streamlit as st


def render():
    st.markdown("""
    <div class='hero-banner'>
        <div style='font-family:"Barlow Condensed",sans-serif; font-size:2.6rem;
                    font-weight:800; color:#e8f4f8; line-height:1.1;'>
            hockey-analytics-notes
        </div>
        <div style='font-size:0.88rem; color:#7a9bbf; margin-top:0.7rem; max-width:560px; line-height:1.7;'>
            I'm a data engineer learning hockey analytics from scratch. This is my running notes
            app — somewhere to look things up, explore live NHL data, and make sense of the
            stats people throw around. Built it because reading about Corsi on Wikipedia wasn't cutting it.
        </div>
    </div>
    """, unsafe_allow_html=True)

    col1, col2, col3, col4 = st.columns(4)

    cards = [
        ("💬", "Ask a Question", "#1a6eb5",
         "Type in a concept you don't understand. Tries to explain it with data context."),
        ("📊", "Live Stats", "#1a6eb5",
         "Current standings, today's games, team rosters. Real NHL API data, no scraping."),
        ("📖", "Glossary", "#1a6eb5",
         "Terms I keep Googling — Corsi, xG, PDO, strength state — with notes on the data side."),
        ("🛠️", "DE Playbook", "#f0a500",
         "What the actual pipelines look like. Schemas, the hockey calendar, the stack."),
    ]

    for col, (icon, title, color, desc) in zip([col1, col2, col3, col4], cards):
        with col:
            st.markdown(f"""
            <div class='metric-card' style='border-color:{color}44;'>
                <div style='font-size:1.6rem; margin-bottom:0.4rem;'>{icon}</div>
                <div style='font-family:"Barlow Condensed",sans-serif; font-size:1.05rem;
                            font-weight:700; color:{color};'>{title}</div>
                <div style='font-size:0.78rem; color:#7a9bbf; margin-top:0.3rem; line-height:1.5;'>
                    {desc}
                </div>
            </div>
            """, unsafe_allow_html=True)

    # ── Things I've learned ───────────────────────────────────────────────────
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("""
    <div style='font-family:"Barlow Condensed",sans-serif; font-size:1.3rem;
                font-weight:700; color:#e8f4f8; text-transform:uppercase;
                letter-spacing:0.06em; margin-bottom:0.3rem;'>
        Things that confused me when I started
    </div>
    <div style='font-size:0.78rem; color:#7a9bbf; margin-bottom:0.9rem;'>
        questions I had in week one — click any to ask
    </div>
    """, unsafe_allow_html=True)

    prompts = [
        ("🧮", "What actually is Corsi and why do teams care about it?"),
        ("🎯", "Explain xG like I understand ML but not hockey"),
        ("📡", "What does puck tracking data look like at the schema level?"),
        ("🗓️", "How does the trade deadline change what a data team works on?"),
        ("🏒", "When is icing called and when is it not?"),
        ("📋", "How do teams evaluate draft prospects vs active NHL players differently?"),
        ("💰", "What is cap space and why does LTIR matter?"),
        ("🔢", "What is PDO and why does everyone say it regresses?"),
    ]

    cols = st.columns(2)
    for i, (icon, prompt) in enumerate(prompts):
        with cols[i % 2]:
            st.markdown(f"""
            <div style='background:#0d2240; border:1px solid #1a3a5c; border-radius:6px;
                        padding:0.55rem 0.9rem; margin-bottom:0.45rem;'>
                <span style='margin-right:0.5rem; font-size:0.85rem;'>{icon}</span>
                <span style='font-size:0.82rem; color:#c8dff0;'>{prompt}</span>
            </div>
            """, unsafe_allow_html=True)

    # ── DE fast track ─────────────────────────────────────────────────────────
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("""
    <div style='font-family:"Barlow Condensed",sans-serif; font-size:1.3rem;
                font-weight:700; color:#f0a500; text-transform:uppercase;
                letter-spacing:0.06em; margin-bottom:0.8rem;
                border-bottom:1px solid #f0a50033; padding-bottom:0.3rem;'>
        notes for data engineers specifically
    </div>
    """, unsafe_allow_html=True)

    de_col1, de_col2, de_col3 = st.columns(3)

    with de_col1:
        st.markdown("""
        <div style='background:#0d2240; border:1px solid #f0a50033; border-radius:8px; padding:1rem;'>
            <div style='font-size:0.75rem; color:#f0a500; text-transform:uppercase;
                        letter-spacing:0.1em; margin-bottom:0.6rem; font-weight:600;'>
                what you'll build
            </div>
            <div style='font-size:0.79rem; color:#7a9bbf; line-height:1.8;'>
                <span style='color:#00b4d8;'>→</span> play-by-play event ingestion<br>
                <span style='color:#00b4d8;'>→</span> puck + player tracking loads<br>
                <span style='color:#00b4d8;'>→</span> medallion dbt models<br>
                <span style='color:#00b4d8;'>→</span> Corsi / xG feature tables<br>
                <span style='color:#00b4d8;'>→</span> draft board pipelines<br>
                <span style='color:#00b4d8;'>→</span> cap space projections
            </div>
        </div>
        """, unsafe_allow_html=True)

    with de_col2:
        st.markdown("""
        <div style='background:#0d2240; border:1px solid #f0a50033; border-radius:8px; padding:1rem;'>
            <div style='font-size:0.75rem; color:#f0a500; text-transform:uppercase;
                        letter-spacing:0.1em; margin-bottom:0.6rem; font-weight:600;'>
                things that tripped me up
            </div>
            <div style='font-size:0.79rem; color:#7a9bbf; line-height:1.8;'>
                <span style='color:#00b4d8;'>→</span> <b style='color:#c8dff0;'>strength state</b> — filter everything by it<br>
                <span style='color:#00b4d8;'>→</span> <b style='color:#c8dff0;'>coordinate flip</b> — reverses each period<br>
                <span style='color:#00b4d8;'>→</span> <b style='color:#c8dff0;'>player ID crosswalk</b> — tracking ≠ API IDs<br>
                <span style='color:#00b4d8;'>→</span> <b style='color:#c8dff0;'>score state</b> — teams play differently when trailing<br>
                <span style='color:#00b4d8;'>→</span> <b style='color:#c8dff0;'>idempotent loads</b> — API updates mid-game
            </div>
        </div>
        """, unsafe_allow_html=True)

    with de_col3:
        st.markdown("""
        <div style='background:#0d2240; border:1px solid #f0a50033; border-radius:8px; padding:1rem;'>
            <div style='font-size:0.75rem; color:#f0a500; text-transform:uppercase;
                        letter-spacing:0.1em; margin-bottom:0.6rem; font-weight:600;'>
                when the calendar gets intense
            </div>
            <div style='font-size:0.79rem; color:#7a9bbf; line-height:1.8;'>
                <span style='color:#c0392b;'>→</span> <b style='color:#c8dff0;'>trade deadline (mar)</b> — cap models, live eval<br>
                <span style='color:#9b59b6;'>→</span> <b style='color:#c8dff0;'>draft prep (apr–jun)</b> — prospect pipelines<br>
                <span style='color:#2ecc71;'>→</span> <b style='color:#c8dff0;'>training camp (sep)</b> — roster refresh<br>
                <span style='color:#00b4d8;'>→</span> <b style='color:#c8dff0;'>season (oct–apr)</b> — nightly game runs<br>
                <span style='color:#e67e22;'>→</span> <b style='color:#c8dff0;'>free agency (jul)</b> — contract comps
            </div>
        </div>
        """, unsafe_allow_html=True)

    # ── Setup note ────────────────────────────────────────────────────────────
    st.markdown("""
    <br>
    <div style='background:#0d2240; border:1px solid #1a6eb5; border-radius:8px;
                padding:0.9rem 1.1rem;'>
        <div style='font-size:0.75rem; color:#7a9bbf; line-height:1.7;'>
            <b style='color:#e8f4f8;'>Running locally:</b>
            install deps with <code style='color:#00b4d8;'>pip install -r requirements.txt</code>,
            then add an <code style='color:#00b4d8;'>LLM_API_KEY</code> to a
            <code style='color:#00b4d8;'>.env</code> file for the Q&amp;A tab.
            Everything else (live stats, glossary, DE playbook) works without a key.
        </div>
    </div>
    """, unsafe_allow_html=True)
