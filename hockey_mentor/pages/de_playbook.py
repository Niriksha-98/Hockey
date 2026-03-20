import streamlit as st

# ── Content: pipeline cards, schema examples, calendar, stack ────────────────

PIPELINES = [
    {
        "name": "Tracking Data Ingestion",
        "icon": "📡",
        "urgency": "Real-time / Post-game",
        "description": (
            "Ingests raw puck and player positional data (x, y, z coordinates at 60fps) "
            "from the NHL tracking vendor after each game. Lands raw frames into Bronze, "
            "derives velocity, acceleration, zone location in Silver, aggregates to "
            "per-shift and per-game metrics in Gold."
        ),
        "stack": ["Python", "Airflow", "S3 / Parquet", "Snowflake", "dbt"],
        "volume": "~50M rows/game",
        "schema": {
            "bronze_tracking_frames": [
                ("game_id", "VARCHAR", "Unique game identifier"),
                ("period", "INT", "1, 2, 3, OT"),
                ("clock_seconds", "INT", "Seconds elapsed in period"),
                ("entity_id", "VARCHAR", "Player or puck ID"),
                ("entity_type", "VARCHAR", "'player' or 'puck'"),
                ("x", "FLOAT", "Ice x-coordinate (-100 to 100 ft)"),
                ("y", "FLOAT", "Ice y-coordinate (-42.5 to 42.5 ft)"),
                ("z", "FLOAT", "Height off ice in feet"),
                ("team_id", "VARCHAR", "Team affiliation"),
                ("ingested_at", "TIMESTAMP", "Pipeline load time"),
            ]
        },
        "gotchas": [
            "Tracking data arrives late for some arenas — build idempotent loads with game_id + clock_seconds as natural key",
            "Puck loses signal behind the net and in scrums — null z values are normal, not a data quality failure",
            "Player IDs in tracking don't always match NHL API roster IDs — you need a crosswalk table",
        ],
    },
    {
        "name": "Play-by-Play Event Pipeline",
        "icon": "🏒",
        "urgency": "Post-game (within 30 min)",
        "description": (
            "Ingests structured game events from the NHL API: shots, goals, penalties, "
            "faceoffs, hits, takeaways, giveaways. Each event includes game clock, "
            "strength state, zone, coordinates, and players involved. This is the "
            "foundation for Corsi, xG, and most player evaluation models."
        ),
        "stack": ["Python", "REST API", "PostgreSQL / Snowflake", "dbt"],
        "volume": "~300–600 events/game",
        "schema": {
            "silver_game_events": [
                ("event_id", "VARCHAR", "Unique event key"),
                ("game_id", "VARCHAR", "FK to dim_games"),
                ("period", "INT", "Period number"),
                ("clock_seconds", "INT", "Time of event"),
                ("event_type", "VARCHAR", "SHOT, GOAL, PENALTY, FACEOFF..."),
                ("team_id", "VARCHAR", "Team that generated the event"),
                ("player_id", "VARCHAR", "Primary player involved"),
                ("x_coord", "FLOAT", "Event location x"),
                ("y_coord", "FLOAT", "Event location y"),
                ("strength_state", "VARCHAR", "5v5, 5v4, 4v5, 3v3..."),
                ("score_state", "INT", "Goal diff at time of event"),
                ("shot_type", "VARCHAR", "WRIST, SLAP, BACKHAND, TIP..."),
                ("is_goal", "BOOLEAN", "Whether event resulted in goal"),
                ("xg_probability", "FLOAT", "Model output (Silver+)"),
            ]
        },
        "gotchas": [
            "The NHL API updates play-by-play mid-game — you need incremental loads, not full refreshes",
            "Coordinate system flips each period — always normalize to attacking direction before modeling",
            "Penalty shots and shootout events need to be filtered from 5v5 models",
        ],
    },
    {
        "name": "Roster & Contract Pipeline",
        "icon": "📋",
        "urgency": "Daily",
        "description": (
            "Syncs current rosters, player metadata, and contract data. Tracks transactions "
            "like trades, waivers, recalls, and LTIR placements. Essential for accurate "
            "player-on-ice attribution and cap space modeling going into the trade deadline."
        ),
        "stack": ["Python", "NHL API", "CapFriendly / PuckPedia scrape", "Snowflake", "dbt"],
        "volume": "~750 active NHL players",
        "schema": {
            "dim_players": [
                ("player_id", "VARCHAR", "NHL API player ID (primary key)"),
                ("full_name", "VARCHAR", "Player display name"),
                ("position_code", "VARCHAR", "C, LW, RW, D, G"),
                ("current_team_id", "VARCHAR", "Active roster team"),
                ("birth_date", "DATE", "For age calculations"),
                ("birth_country", "VARCHAR", "ISO country code"),
                ("cap_hit", "FLOAT", "Annual average value in USD"),
                ("contract_expiry_year", "INT", "Last year of current deal"),
                ("nhl_rights_status", "VARCHAR", "ELC, RFA, UFA, Unsigned"),
                ("is_active", "BOOLEAN", "Currently on NHL roster"),
                ("updated_at", "TIMESTAMP", "Last sync time"),
            ]
        },
        "gotchas": [
            "Players move between AHL affiliates and NHL rosters constantly — track effective dates not just current state",
            "Cap hit changes with performance bonuses — build as SCD Type 2 if you need history",
            "Player IDs are stable in the NHL API but external scrapers sometimes reassign — always use NHL ID as your master key",
        ],
    },
    {
        "name": "Scout Report Ingestion",
        "icon": "🔭",
        "urgency": "On-demand / Draft season",
        "description": (
            "Ingests structured and semi-structured scouting reports submitted by scouts "
            "across various leagues (AHL, CHL, SHL, KHL, NCAA). Normalizes subjective "
            "grades into a common schema. Feeds the draft board model alongside statistical features."
        ),
        "stack": ["Python", "Internal API or flat file", "PostgreSQL", "dbt", "Streamlit"],
        "volume": "Thousands of reports/draft year",
        "schema": {
            "silver_scout_reports": [
                ("report_id", "VARCHAR", "Unique report UUID"),
                ("player_id", "VARCHAR", "FK to dim_players or prospect registry"),
                ("scout_id", "VARCHAR", "Submitting scout"),
                ("report_date", "DATE", "Date of observation"),
                ("league", "VARCHAR", "League player was observed in"),
                ("skating_grade", "FLOAT", "1–10 normalized grade"),
                ("hockey_sense_grade", "FLOAT", "1–10 normalized grade"),
                ("compete_grade", "FLOAT", "1–10 normalized grade"),
                ("shot_grade", "FLOAT", "1–10 normalized grade"),
                ("raw_notes", "TEXT", "Free-text scout observations"),
                ("nhl_eta_year", "INT", "Projected NHL readiness year"),
                ("overall_grade", "FLOAT", "Composite score"),
            ]
        },
        "gotchas": [
            "Scouts use inconsistent player name spellings across leagues — fuzzy matching on name + DOB is your friend",
            "Grade inflation varies by scout — normalize grades relative to each scout's historical distribution",
            "Free text notes are a goldmine for NLP — consider embedding them for semantic search",
        ],
    },
]

CALENDAR = [
    {
        "event": "Training Camp",
        "months": "Sep",
        "color": "#2ecc71",
        "de_tasks": [
            "Refresh roster dimension tables with training camp invitees",
            "Stand up camp performance dashboards for coaching staff",
            "Backfill prospect stats from development leagues over summer",
        ],
    },
    {
        "event": "Regular Season",
        "months": "Oct – Apr",
        "color": "#00b4d8",
        "de_tasks": [
            "Nightly play-by-play and tracking ingestion runs after each game",
            "Weekly model refresh: Corsi, xG, WAR for coaching reports",
            "On-call rotation for pipeline failures before morning meetings",
            "Ad-hoc reports for coaching staff on opponent tendencies",
        ],
    },
    {
        "event": "Trade Deadline",
        "months": "Mar",
        "color": "#f0a500",
        "de_tasks": [
            "Cap space models run continuously as deals are rumored",
            "Player evaluation packages built for trade targets (xG, WAR, contract)",
            "Roster projection models: what does the lineup look like post-trade?",
            "Data reliability is critical — scouts are acting on your numbers in real time",
        ],
    },
    {
        "event": "Draft Prep",
        "months": "Apr – Jun",
        "color": "#9b59b6",
        "de_tasks": [
            "Consolidate multi-league prospect stats into unified schema",
            "Join scout grades to statistical features for draft model",
            "Build draft board application for hockey ops staff",
            "Historical draft analysis: how do pick positions translate to NHL outcomes?",
        ],
    },
    {
        "event": "NHL Draft",
        "months": "Jun",
        "color": "#c0392b",
        "de_tasks": [
            "Live draft board updates as picks are made",
            "Ingest newly drafted player profiles into prospect registry",
            "Post-draft: update model training sets with new draft class data",
        ],
    },
    {
        "event": "Free Agency",
        "months": "Jul",
        "color": "#e67e22",
        "de_tasks": [
            "Cap projection models for FA signings",
            "Comparable contract analysis: what did similar players sign for?",
            "Update roster and contract pipelines as signings are announced",
        ],
    },
    {
        "event": "Offseason / Development",
        "months": "Jul – Sep",
        "color": "#7a9bbf",
        "de_tasks": [
            "Model retraining on full season data",
            "Infrastructure improvements and technical debt paydown",
            "Build new tooling requested during the season",
            "Ingest summer league and development camp data",
        ],
    },
]

STACK = [
    {
        "layer": "Ingestion",
        "tools": ["Python (requests, httpx)", "Airflow / Prefect", "Fivetran (3rd party sources)"],
        "what": "Pull data from NHL API, tracking vendors, internal scout systems, cap data scrapers",
        "color": "#c0392b",
    },
    {
        "layer": "Storage — Bronze",
        "tools": ["S3 / GCS", "Parquet", "Snowflake raw schema"],
        "what": "Land raw data exactly as received. Append-only. No transformations. Source of truth.",
        "color": "#e67e22",
    },
    {
        "layer": "Transform — Silver",
        "tools": ["dbt Core", "Jinja", "Snowflake"],
        "what": "Clean, normalize, join, derive fields. Strength state, score state, zone normalization, xG features.",
        "color": "#f0a500",
    },
    {
        "layer": "Model — Gold",
        "tools": ["dbt", "Python (scikit-learn, statsmodels)", "Snowflake"],
        "what": "Corsi, Fenwick, xG model outputs, WAR, GSAA, draft grades. What scouts and coaches query.",
        "color": "#2ecc71",
    },
    {
        "layer": "Serving",
        "tools": ["Streamlit", "Power BI / Tableau", "REST API", "Snowflake Cortex"],
        "what": "Dashboards for coaching, scouting reports, draft boards, trade deadline tools.",
        "color": "#00b4d8",
    },
    {
        "layer": "Orchestration & Quality",
        "tools": ["Airflow", "dbt tests", "Great Expectations", "GitHub Actions CI/CD"],
        "what": "Schedule pipelines, assert data quality, alert on failures before staff notice.",
        "color": "#9b59b6",
    },
]


def render():
    st.markdown("""
    <div style='font-family:"Barlow Condensed",sans-serif; font-size:2.2rem;
                font-weight:800; color:#e8f4f8; text-transform:uppercase;
                letter-spacing:0.05em; margin-bottom:0.3rem;'>
        🛠️ Data Engineer Playbook
    </div>
    <div style='color:#7a9bbf; font-size:0.88rem; margin-bottom:1.5rem;'>
        What you will actually build, own, and debug in a hockey ops data role.
        Pipelines, schemas, the hockey calendar, and the full stack.
    </div>
    """, unsafe_allow_html=True)

    tab1, tab2, tab3 = st.tabs(["PIPELINES & SCHEMAS", "HOCKEY CALENDAR", "THE STACK"])

    # ── Tab 1: Pipelines ──────────────────────────────────────────────────────
    with tab1:
        st.markdown("""
        <div style='font-size:0.8rem; color:#7a9bbf; margin-bottom:1rem;'>
            The four core pipelines in a hockey ops data platform — with real schemas,
            volume estimates, and the gotchas nobody tells you about.
        </div>
        """, unsafe_allow_html=True)

        for pipeline in PIPELINES:
            with st.expander(f"{pipeline['icon']}  {pipeline['name']}  —  {pipeline['urgency']}"):

                col_desc, col_meta = st.columns([3, 1])
                with col_desc:
                    st.markdown(f"""
                    <div style='font-size:0.88rem; color:#e8f4f8; line-height:1.6;
                                margin-bottom:1rem;'>
                        {pipeline['description']}
                    </div>
                    """, unsafe_allow_html=True)

                with col_meta:
                    st.markdown(f"""
                    <div style='background:#0a1628; border-radius:6px; padding:0.7rem;'>
                        <div style='font-size:0.65rem; color:#7a9bbf; text-transform:uppercase;
                                    letter-spacing:0.1em;'>Volume</div>
                        <div style='font-size:0.9rem; color:#00b4d8; font-weight:600;
                                    margin-bottom:0.5rem;'>{pipeline['volume']}</div>
                        <div style='font-size:0.65rem; color:#7a9bbf; text-transform:uppercase;
                                    letter-spacing:0.1em; margin-bottom:0.3rem;'>Stack</div>
                        {''.join(f"<span class='pill'>{t}</span>" for t in pipeline['stack'])}
                    </div>
                    """, unsafe_allow_html=True)

                # Schema table
                for table_name, columns in pipeline["schema"].items():
                    st.markdown(f"""
                    <div style='font-family:"Barlow Condensed",sans-serif; font-size:0.95rem;
                                font-weight:700; color:#f0a500; text-transform:uppercase;
                                letter-spacing:0.06em; margin: 0.8rem 0 0.4rem;'>
                        Schema: {table_name}
                    </div>
                    """, unsafe_allow_html=True)

                    # Header
                    hcols = st.columns([2, 1.2, 3])
                    for h, label in zip(hcols, ["Column", "Type", "Description"]):
                        h.markdown(f"<span style='font-size:0.68rem; color:#7a9bbf; "
                                   f"text-transform:uppercase; letter-spacing:0.08em;'>{label}</span>",
                                   unsafe_allow_html=True)

                    for i, (col_name, col_type, col_desc) in enumerate(columns):
                        bg = "rgba(255,255,255,0.03)" if i % 2 == 0 else "transparent"
                        rcols = st.columns([2, 1.2, 3])
                        rcols[0].markdown(
                            f"<span style='font-size:0.8rem; color:#00b4d8; "
                            f"font-family:monospace; background:{bg}; padding:0.1rem 0.3rem; "
                            f"border-radius:3px;'>{col_name}</span>",
                            unsafe_allow_html=True)
                        rcols[1].markdown(
                            f"<span style='font-size:0.75rem; color:#9b59b6; "
                            f"font-family:monospace;'>{col_type}</span>",
                            unsafe_allow_html=True)
                        rcols[2].markdown(
                            f"<span style='font-size:0.78rem; color:#7a9bbf;'>{col_desc}</span>",
                            unsafe_allow_html=True)

                # Gotchas
                st.markdown("""
                <div style='font-family:"Barlow Condensed",sans-serif; font-size:0.9rem;
                            font-weight:700; color:#c0392b; text-transform:uppercase;
                            letter-spacing:0.06em; margin: 1rem 0 0.4rem;'>
                    ⚠️ Gotchas
                </div>
                """, unsafe_allow_html=True)

                for gotcha in pipeline["gotchas"]:
                    st.markdown(f"""
                    <div style='background:#1a0a0a; border-left:2px solid #c0392b;
                                border-radius:0 4px 4px 0; padding:0.5rem 0.8rem;
                                margin-bottom:0.4rem; font-size:0.8rem; color:#e8f4f8;'>
                        {gotcha}
                    </div>
                    """, unsafe_allow_html=True)

    # ── Tab 2: Hockey Calendar ────────────────────────────────────────────────
    with tab2:
        st.markdown("""
        <div style='font-size:0.8rem; color:#7a9bbf; margin-bottom:1.2rem;'>
            The hockey calendar drives your roadmap. Priorities shift dramatically
            between seasons, draft prep, and the trade deadline. Here is what DE work
            looks like at each phase.
        </div>
        """, unsafe_allow_html=True)

        for phase in CALENDAR:
            st.markdown(f"""
            <div style='background:#0d2240; border:1px solid {phase["color"]}44;
                        border-left:4px solid {phase["color"]}; border-radius:0 8px 8px 0;
                        padding:1rem 1.2rem; margin-bottom:0.8rem;'>
                <div style='display:flex; justify-content:space-between; align-items:center;
                            margin-bottom:0.6rem;'>
                    <div style='font-family:"Barlow Condensed",sans-serif; font-size:1.2rem;
                                font-weight:800; color:{phase["color"]}; text-transform:uppercase;
                                letter-spacing:0.06em;'>
                        {phase["event"]}
                    </div>
                    <div style='background:{phase["color"]}22; color:{phase["color"]};
                                border:1px solid {phase["color"]}44; border-radius:20px;
                                padding:0.1rem 0.6rem; font-size:0.72rem; font-weight:600;
                                text-transform:uppercase; letter-spacing:0.08em;'>
                        {phase["months"]}
                    </div>
                </div>
                <div style='display:grid; grid-template-columns: 1fr 1fr; gap:0.4rem;'>
                    {''.join(f"""
                    <div style='background:#0a1628; border-radius:4px; padding:0.4rem 0.6rem;
                                font-size:0.78rem; color:#e8f4f8;'>
                        <span style='color:{phase["color"]}; margin-right:0.3rem;'>▸</span>
                        {task}
                    </div>
                    """ for task in phase["de_tasks"])}
                </div>
            </div>
            """, unsafe_allow_html=True)

    # ── Tab 3: The Stack ──────────────────────────────────────────────────────
    with tab3:
        st.markdown("""
        <div style='font-size:0.8rem; color:#7a9bbf; margin-bottom:1.2rem;'>
            A typical modern hockey ops data stack — Medallion architecture from raw
            ingestion to coach-facing dashboards. Each layer has a clear owner and contract.
        </div>
        """, unsafe_allow_html=True)

        for i, layer in enumerate(STACK):
            connector = "" if i == len(STACK) - 1 else f"""
            <div style='text-align:center; color:{layer["color"]}; font-size:1.2rem;
                        margin:-0.3rem 0; line-height:1;'>↓</div>
            """
            st.markdown(f"""
            <div style='background:#0d2240; border:1px solid {layer["color"]}55;
                        border-radius:8px; padding:1rem 1.2rem; margin-bottom:0.2rem;'>
                <div style='display:flex; align-items:flex-start; gap:1rem;'>
                    <div style='min-width:140px;'>
                        <div style='font-family:"Barlow Condensed",sans-serif; font-size:1rem;
                                    font-weight:800; color:{layer["color"]}; text-transform:uppercase;
                                    letter-spacing:0.05em;'>{layer["layer"]}</div>
                        <div style='margin-top:0.3rem;'>
                            {''.join(f"<span class='pill' style='background:{layer['color']}33; color:{layer['color']}; border:1px solid {layer['color']}55;'>{t}</span>" for t in layer['tools'])}
                        </div>
                    </div>
                    <div style='font-size:0.82rem; color:#7a9bbf; line-height:1.55; padding-top:0.1rem;'>
                        {layer["what"]}
                    </div>
                </div>
            </div>
            {connector}
            """, unsafe_allow_html=True)

        st.markdown("""
        <br>
        <div style='background:#0a1628; border:1px solid #1a6eb5; border-radius:8px;
                    padding:1rem 1.2rem;'>
            <div style='font-family:"Barlow Condensed",sans-serif; font-size:1rem;
                        font-weight:700; color:#00b4d8; text-transform:uppercase;
                        margin-bottom:0.5rem;'>
                Key Principle: Data Reliability Over Features
            </div>
            <div style='font-size:0.83rem; color:#7a9bbf; line-height:1.6;'>
                In hockey ops, a scout making a trade recommendation or a coach building
                a game plan is trusting your numbers. A pipeline that returns wrong data
                silently is worse than one that fails loudly. Build dbt tests on every
                critical assertion, alert before staff notice, and document your SLA for
                each pipeline relative to the hockey calendar.
            </div>
        </div>
        """, unsafe_allow_html=True)
