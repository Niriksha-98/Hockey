import streamlit as st
import requests
from datetime import datetime, timedelta

NHL_BASE = "https://api-web.nhle.com/v1"
NHL_STATS = "https://api.nhle.com/stats/rest/en"


@st.cache_data(ttl=300)
def get_standings():
    """Fetch current NHL standings."""
    try:
        r = requests.get(f"{NHL_BASE}/standings/now", timeout=10)
        r.raise_for_status()
        return r.json().get("standings", [])
    except Exception as e:
        return None


@st.cache_data(ttl=300)
def get_schedule_today():
    """Fetch today's NHL schedule."""
    today = datetime.now().strftime("%Y-%m-%d")
    try:
        r = requests.get(f"{NHL_BASE}/schedule/{today}", timeout=10)
        r.raise_for_status()
        data = r.json()
        game_weeks = data.get("gameWeek", [])
        for week in game_weeks:
            if week.get("date") == today:
                return week.get("games", [])
        # Return first available day if today has no games
        if game_weeks:
            return game_weeks[0].get("games", [])
        return []
    except Exception as e:
        return None


@st.cache_data(ttl=3600)
def get_team_roster(team_abbrev: str):
    """Fetch current roster for a team."""
    try:
        r = requests.get(f"{NHL_BASE}/roster/{team_abbrev}/current", timeout=10)
        r.raise_for_status()
        return r.json()
    except Exception:
        return None


CONFERENCES = {
    "Eastern": ["A", "M"],
    "Western": ["C", "P"],
}

DIVISION_NAMES = {
    "A": "Atlantic",
    "M": "Metropolitan",
    "C": "Central",
    "P": "Pacific",
}


def render():
    st.markdown("""
    <div style='font-family:"Barlow Condensed",sans-serif; font-size:2.2rem;
                font-weight:800; color:#e8f4f8; text-transform:uppercase;
                letter-spacing:0.05em; margin-bottom:0.3rem;'>
        📊 Live NHL Stats
    </div>
    <div style='color:#7a9bbf; font-size:0.88rem; margin-bottom:1.2rem;'>
        Real data from the official NHL API. Refreshes every 5 minutes.
    </div>
    """, unsafe_allow_html=True)

    tab1, tab2, tab3 = st.tabs(["STANDINGS", "TODAY'S GAMES", "TEAM ROSTER"])

    # ── Tab 1: Standings ──────────────────────────────────────────────────────
    with tab1:
        with st.spinner("Fetching standings..."):
            standings = get_standings()

        if standings is None:
            st.error("Could not fetch standings from NHL API. Check your internet connection.")
        else:
            # Group by division
            divisions: dict[str, list] = {}
            for team in standings:
                div = team.get("divisionAbbrev", "?")
                divisions.setdefault(div, []).append(team)

            # Sort each division by points then ROW
            for div in divisions:
                divisions[div].sort(key=lambda t: (
                    -(t.get("points", 0)),
                    -(t.get("regulationWins", 0)),
                ))

            col_e, col_w = st.columns(2)
            for conf_label, div_abbrevs in CONFERENCES.items():
                col = col_e if conf_label == "Eastern" else col_w
                with col:
                    st.markdown(f"""
                    <div style='font-family:"Barlow Condensed",sans-serif; font-size:1.3rem;
                                font-weight:800; color:#00b4d8; text-transform:uppercase;
                                letter-spacing:0.08em; margin-bottom:0.5rem;
                                border-bottom:2px solid #1a6eb5; padding-bottom:0.3rem;'>
                        {conf_label} Conference
                    </div>
                    """, unsafe_allow_html=True)

                    for div_abbrev in div_abbrevs:
                        div_name = DIVISION_NAMES.get(div_abbrev, div_abbrev)
                        teams = divisions.get(div_abbrev, [])
                        if not teams:
                            continue

                        st.markdown(f"""
                        <div style='font-family:"Barlow Condensed",sans-serif; font-size:1rem;
                                    font-weight:700; color:#f0a500; text-transform:uppercase;
                                    letter-spacing:0.06em; margin: 1rem 0 0.4rem;'>
                            {div_name} Division
                        </div>
                        """, unsafe_allow_html=True)

                        # Header row
                        hcols = st.columns([3, 1, 1, 1, 1, 1, 1])
                        headers = ["Team", "GP", "W", "L", "OTL", "PTS", "L10"]
                        for hc, h in zip(hcols, headers):
                            hc.markdown(f"<span style='font-size:0.7rem; color:#7a9bbf; "
                                        f"text-transform:uppercase; letter-spacing:0.08em;'>{h}</span>",
                                        unsafe_allow_html=True)

                        for i, team in enumerate(teams):
                            name = team.get("teamName", {}).get("default", "Unknown")
                            abbrev = team.get("teamAbbrev", {}).get("default", "???")
                            gp = team.get("gamesPlayed", 0)
                            w = team.get("wins", 0)
                            l = team.get("losses", 0)
                            otl = team.get("otLosses", 0)
                            pts = team.get("points", 0)
                            l10 = team.get("l10Record", "-")

                            # Highlight Seattle Kraken
                            highlight = abbrev == "SEA"
                            bg = "#1a3a5c" if highlight else ("rgba(255,255,255,0.03)" if i % 2 == 0 else "transparent")
                            border = "border-left: 3px solid #00b4d8;" if highlight else ""

                            row_cols = st.columns([3, 1, 1, 1, 1, 1, 1])
                            style = f"font-size:0.82rem; padding:0.2rem 0; background:{bg}; {border}"

                            name_display = f"{'⭐ ' if highlight else ''}{abbrev} — {name}"
                            color = "#00b4d8" if highlight else "#e8f4f8"

                            row_cols[0].markdown(
                                f"<span style='{style} color:{color};'>{name_display}</span>",
                                unsafe_allow_html=True)
                            for rc, val in zip(row_cols[1:], [gp, w, l, otl, pts, l10]):
                                rc.markdown(
                                    f"<span style='{style} color:#e8f4f8;'>{val}</span>",
                                    unsafe_allow_html=True)

            st.markdown("""
            <div style='font-size:0.72rem; color:#7a9bbf; margin-top:1rem;'>
                ⭐ Seattle Kraken highlighted. Data from NHL API, refreshed every 5 min.
            </div>
            """, unsafe_allow_html=True)

    # ── Tab 2: Schedule ───────────────────────────────────────────────────────
    with tab2:
        with st.spinner("Fetching today's schedule..."):
            games = get_schedule_today()

        if games is None:
            st.error("Could not fetch schedule from NHL API.")
        elif not games:
            st.info("No NHL games scheduled for today. Check back on a game day!")
        else:
            today_str = datetime.now().strftime("%A, %B %d %Y")
            st.markdown(f"""
            <div style='font-size:0.8rem; color:#7a9bbf; margin-bottom:1rem;
                        text-transform:uppercase; letter-spacing:0.08em;'>
                {today_str}  --  {len(games)} game(s)
            </div>
            """, unsafe_allow_html=True)

            for game in games:
                home = game.get("homeTeam", {})
                away = game.get("awayTeam", {})
                state = game.get("gameState", "")
                start = game.get("startTimeUTC", "")

                home_abbrev = home.get("abbrev", "?")
                away_abbrev = away.get("abbrev", "?")
                home_score = home.get("score", "")
                away_score = away.get("score", "")

                if start:
                    try:
                        dt = datetime.strptime(start, "%Y-%m-%dT%H:%M:%SZ")
                        dt_local = dt - timedelta(hours=5)  # rough ET
                        time_str = dt_local.strftime("%-I:%M %p ET")
                    except Exception:
                        time_str = start
                else:
                    time_str = ""

                score_str = (f"{away_score} - {home_score}"
                             if home_score != "" else time_str)
                status_color = "#f0a500" if state in ("LIVE", "CRIT") else "#7a9bbf"
                status_label = "LIVE" if state in ("LIVE", "CRIT") else state

                st.markdown(f"""
                <div style='background:#0d2240; border:1px solid #1a6eb5; border-radius:8px;
                            padding:0.9rem 1.2rem; margin-bottom:0.6rem;
                            display:flex; align-items:center;'>
                    <div style='flex:1;'>
                        <span style='font-family:"Barlow Condensed",sans-serif;
                                     font-size:1.3rem; font-weight:700; color:#e8f4f8;'>
                            {away_abbrev}
                        </span>
                        <span style='color:#7a9bbf; margin:0 0.7rem;'>@</span>
                        <span style='font-family:"Barlow Condensed",sans-serif;
                                     font-size:1.3rem; font-weight:700; color:#e8f4f8;'>
                            {home_abbrev}
                        </span>
                    </div>
                    <div style='text-align:right;'>
                        <div style='font-family:"Barlow Condensed",sans-serif;
                                    font-size:1.2rem; font-weight:700; color:#00b4d8;'>
                            {score_str}
                        </div>
                        <div style='font-size:0.7rem; color:{status_color};
                                    text-transform:uppercase; letter-spacing:0.08em;'>
                            {status_label}
                        </div>
                    </div>
                </div>
                """, unsafe_allow_html=True)

    # ── Tab 3: Roster ─────────────────────────────────────────────────────────
    with tab3:
        st.markdown("""
        <div style='font-size:0.8rem; color:#7a9bbf; margin-bottom:0.8rem;'>
            Browse current rosters. Good for learning player names before your first meeting.
        </div>
        """, unsafe_allow_html=True)

        # Common teams with abbreviations
        teams = {
            "Seattle Kraken": "SEA",
            "Boston Bruins": "BOS",
            "Colorado Avalanche": "COL",
            "Edmonton Oilers": "EDM",
            "Florida Panthers": "FLA",
            "New York Rangers": "NYR",
            "Tampa Bay Lightning": "TBL",
            "Toronto Maple Leafs": "TOR",
            "Vegas Golden Knights": "VGK",
            "Carolina Hurricanes": "CAR",
        }

        selected_team = st.selectbox(
            "Select team",
            list(teams.keys()),
            index=0,
        )
        abbrev = teams[selected_team]

        with st.spinner(f"Fetching {selected_team} roster..."):
            roster = get_team_roster(abbrev)

        if roster is None:
            st.error(f"Could not fetch roster for {selected_team}.")
        else:
            for position_group, label, color in [
                ("forwards", "Forwards", "#00b4d8"),
                ("defensemen", "Defensemen", "#f0a500"),
                ("goalies", "Goalies", "#c0392b"),
            ]:
                players = roster.get(position_group, [])
                if not players:
                    continue

                st.markdown(f"""
                <div style='font-family:"Barlow Condensed",sans-serif; font-size:1.1rem;
                            font-weight:700; color:{color}; text-transform:uppercase;
                            letter-spacing:0.08em; margin: 1rem 0 0.4rem;
                            border-bottom:1px solid {color}; padding-bottom:0.2rem;'>
                    {label} ({len(players)})
                </div>
                """, unsafe_allow_html=True)

                cols = st.columns(3)
                for i, player in enumerate(players):
                    fname = player.get("firstName", {}).get("default", "")
                    lname = player.get("lastName", {}).get("default", "")
                    number = player.get("sweaterNumber", "")
                    pos = player.get("positionCode", "")

                    with cols[i % 3]:
                        st.markdown(f"""
                        <div style='background:#0d2240; border:1px solid #1a3a5c;
                                    border-radius:6px; padding:0.5rem 0.7rem;
                                    margin-bottom:0.4rem;'>
                            <span style='font-size:0.7rem; color:#7a9bbf;'>#{number} {pos}</span><br>
                            <span style='font-size:0.88rem; color:#e8f4f8; font-weight:500;'>
                                {fname} {lname}
                            </span>
                        </div>
                        """, unsafe_allow_html=True)
