import streamlit as st

TERMS = [
    # ── Rules ─────────────────────────────────────────────────────────────────
    {
        "term": "Icing",
        "category": "Rules",
        "definition": (
            "When a player shoots the puck from their own side of center ice all the way "
            "past the opposing team's goal line without it being touched. Play is stopped "
            "and a faceoff returns to the offending team's defensive zone. Teams on the "
            "penalty kill are exempt — they can ice the puck freely."
        ),
        "data_context": (
            "Icing events are tagged in event-stream data. Useful as a zone pressure signal: "
            "high icing rates in the defensive zone suggest a team is pinned back."
        ),
    },
    {
        "term": "Offside",
        "category": "Rules",
        "definition": (
            "A player cannot precede the puck into the attacking zone. The puck must fully "
            "cross the blue line before any attacking player. If offside is called, a "
            "faceoff occurs at the nearest neutral zone dot. Video review can challenge "
            "offside on goals."
        ),
        "data_context": (
            "Zone entry data tracks whether entries are made with or without possession — "
            "offside calls often appear in tracking data as failed controlled entries."
        ),
    },
    {
        "term": "Power Play (PP)",
        "category": "Rules",
        "definition": (
            "When a team has a numerical advantage due to an opponent serving a penalty. "
            "Typically 5-on-4 for a 2-minute minor penalty. If the team with the power "
            "play scores, a minor penalty ends early. Major penalties (5 min) run their "
            "full duration regardless."
        ),
        "data_context": (
            "PP% (power play percentage) = PP goals / PP opportunities. One of the most "
            "tracked team metrics. PP and PK (penalty kill) situations are filtered by "
            "strength state in all analytics — you'll see 5v4, 5v5, 4v5 etc. as event filters."
        ),
    },
    {
        "term": "Penalty Kill (PK)",
        "category": "Rules",
        "definition": (
            "The team that is shorthanded (has a player in the penalty box) plays defense "
            "trying to prevent the other team from scoring. PK% = times killed / times shorthanded."
        ),
        "data_context": "Strength state in event data: 4v5. Filtered out of most even-strength models.",
    },
    {
        "term": "Overtime (OT)",
        "category": "Rules",
        "definition": (
            "Regular season: 5-minute 3-on-3 sudden death, then shootout if still tied. "
            "Playoffs: 20-minute 5-on-5 sudden death periods repeat until a goal is scored. "
            "No shootouts in the playoffs."
        ),
        "data_context": (
            "OT and shootout results are tracked separately. OT goals count as 'regulation' "
            "in some models. Shootout results are excluded from player-level analytics — "
            "they are considered low sample, high-variance events."
        ),
    },
    # ── Analytics ─────────────────────────────────────────────────────────────
    {
        "term": "Corsi",
        "category": "Analytics",
        "definition": (
            "A shot attempt metric. Counts all shots toward the net including those that "
            "hit the post, are blocked, or go wide — not just shots on goal. Corsi For % "
            "(CF%) = team's shot attempts / (team's + opponent's shot attempts) while a "
            "player is on ice. A proxy for puck possession and territorial control."
        ),
        "data_context": (
            "Derived from shot event data. CF% at 5v5 with score and venue adjustments "
            "is a standard feature in possession models. You'll build the query joining "
            "shot events to player-on-ice records by period and game clock."
        ),
    },
    {
        "term": "Fenwick",
        "category": "Analytics",
        "definition": (
            "Like Corsi but excludes blocked shots. Only counts unblocked shot attempts "
            "(shots on goal + missed shots). Some analysts prefer it because blocked shots "
            "are partially a function of defensive structure, not just shot volume."
        ),
        "data_context": "FF% computed the same as CF% but with a different event filter on shot type.",
    },
    {
        "term": "Expected Goals (xG)",
        "category": "Analytics",
        "definition": (
            "A model-based metric that estimates the probability a given shot results in a "
            "goal, based on shot location, shot type, traffic, angle, whether it followed a "
            "rush or rebound, and other contextual factors. xG > raw shot counts because it "
            "weights shot quality."
        ),
        "data_context": (
            "xG models are trained on historical shot + outcome data. Features include "
            "x/y coordinates from tracking, shot type (wrist, slap, backhand), preceding "
            "event type and time. The model you work with may be proprietary or built on "
            "public data. xGF% is a core player evaluation metric."
        ),
    },
    {
        "term": "PDO",
        "category": "Analytics",
        "definition": (
            "Sh% (shooting percentage) + Sv% (save percentage) at 5v5 while a player or "
            "team is on ice. Regresses toward 100 over large samples — used as a luck "
            "indicator. Teams or players with very high PDO are likely to regress; very "
            "low PDO may be due for improvement."
        ),
        "data_context": (
            "PDO is one of the simplest derived stats: just sum two rates. Useful in "
            "dashboards as a regression warning flag."
        ),
    },
    {
        "term": "GSAA (Goals Saved Above Average)",
        "category": "Analytics",
        "definition": (
            "Goaltender metric. How many goals a goalie saved vs. what an average goalie "
            "would have allowed given the same shots. Positive GSAA = above average. "
            "Usually computed using xG as the baseline rather than raw shot counts."
        ),
        "data_context": (
            "Requires joining goalie save records to the xG model. GSAA is the main "
            "goalie evaluation metric used alongside save percentage."
        ),
    },
    {
        "term": "WAR (Wins Above Replacement)",
        "category": "Analytics",
        "definition": (
            "A catch-all player value metric attempting to summarize a player's total "
            "contribution in wins above a replacement-level player. Hockey WAR models "
            "vary significantly by methodology — Evolving Hockey's GAR/WAR model is the "
            "most widely used public version."
        ),
        "data_context": (
            "WAR models combine multiple components (offense, defense, goaltending) into "
            "a single number. Building one requires ridge regression or similar on "
            "play-level data with player-on-ice fixed effects."
        ),
    },
    {
        "term": "Zone Entry / Exit",
        "category": "Analytics",
        "definition": (
            "Manual or automated tracking of how teams enter and exit the offensive and "
            "defensive zones. Entries can be controlled (player carries puck in) or "
            "dumped (puck shot in ahead of players). Controlled entries lead to more "
            "shots and scoring chances."
        ),
        "data_context": (
            "Zone entry/exit data is often manually tracked or derived from player tracking "
            "coordinates. A key feature in forechecking and breakout efficiency models."
        ),
    },
    # ── Data / Infrastructure ─────────────────────────────────────────────────
    {
        "term": "Puck and Player Tracking (PPT)",
        "category": "Infrastructure",
        "definition": (
            "NHL-mandated technology (since 2019-20 season) that tracks the x/y/z position "
            "of every player and the puck at 60 frames per second. Data is collected via "
            "sensors in the puck and cameras/antennas around the arena."
        ),
        "data_context": (
            "Raw tracking data is positional time-series: player_id, timestamp, x, y, z, "
            "velocity. Extremely high volume (60fps * 40+ entities * 3600 sec/game). "
            "Stored in columnar format (Parquet), queried with partitioning by game and period. "
            "Derived metrics (speed, acceleration, distance from net, zone) are computed "
            "in Silver/Gold layers."
        ),
    },
    {
        "term": "Strength State",
        "category": "Infrastructure",
        "definition": (
            "The player count on the ice: 5v5 (even strength), 5v4 (power play), "
            "4v5 (penalty kill), 4v4, 3v3 (OT), etc. Nearly all hockey analytics filter "
            "by strength state because the game dynamics are completely different."
        ),
        "data_context": (
            "Strength state is derived from the penalty log and game clock. You'll compute "
            "it by joining penalty start/end events to the shot/event feed and tracking "
            "how many players each team has on ice at each second."
        ),
    },
    {
        "term": "Score State",
        "category": "Infrastructure",
        "definition": (
            "The goal differential at the time of a given event. Teams trailing by 2+ goals "
            "play more offensively; teams leading play more defensively. Score-state "
            "adjustment removes this bias when evaluating shot metrics."
        ),
        "data_context": (
            "Score state is computed as (home_goals - away_goals) at time of event. "
            "Typically binned: trailing 2+, trailing 1, tied, leading 1, leading 2+."
        ),
    },
    {
        "term": "Faceoff Win % (FO%)",
        "category": "Analytics",
        "definition": (
            "Percentage of faceoffs won. Matters because possession starts at faceoffs. "
            "Zone-specific faceoff win rates (offensive zone, defensive zone, neutral zone) "
            "are more informative than overall FO%."
        ),
        "data_context": "Simple ratio derived from faceoff event records. Easy first model to build.",
    },
    {
        "term": "Evolving Hockey / MoneyPuck / Natural Stat Trick",
        "category": "Analytics",
        "definition": (
            "Public hockey analytics sites that provide advanced stats derived from NHL "
            "play-by-play data. Useful for benchmarking internal models and learning what "
            "the analytics community has standardized on."
        ),
        "data_context": (
            "These sites scrape the same NHL API play-by-play data you'll work with. "
            "Comparing your internal pipeline outputs against these sites is a good "
            "data quality check."
        ),
    },
    {
        "term": "Draft Pick Value / Pick Trading",
        "category": "Hockey Ops",
        "definition": (
            "Teams trade current players for future draft picks, or trade picks to get "
            "players now. Pick value models (similar to NFL draft pick charts) estimate "
            "the expected value of picks at each position in each round."
        ),
        "data_context": (
            "Draft models are a major analytics deliverable. They combine draft position, "
            "historical player outcomes (by position, league, age), and often scouting "
            "grades into a pick value curve."
        ),
    },
    {
        "term": "Cap Space / LTIR",
        "category": "Hockey Ops",
        "definition": (
            "NHL teams must stay under the salary cap. LTIR (Long-Term Injured Reserve) "
            "allows teams to exceed the cap by the cap hit of an injured player under "
            "specific conditions. Cap management is a major hockey ops function."
        ),
        "data_context": (
            "Cap data pipelines ingest contract data (often from CapFriendly or PuckPedia), "
            "project future cap hits, model LTIR scenarios, and feed into trade evaluation tools."
        ),
    },
]

CATEGORIES = ["All", "Rules", "Analytics", "Infrastructure", "Hockey Ops"]


def render():
    st.markdown("""
    <div style='font-family:"Barlow Condensed",sans-serif; font-size:2.2rem;
                font-weight:800; color:#e8f4f8; text-transform:uppercase;
                letter-spacing:0.05em; margin-bottom:0.3rem;'>
        📖 Glossary and Rules
    </div>
    <div style='color:#7a9bbf; font-size:0.88rem; margin-bottom:1.2rem;'>
        Hockey terms, analytics metrics, and data engineering context. Searchable.
    </div>
    """, unsafe_allow_html=True)

    col_search, col_cat = st.columns([3, 1])
    with col_search:
        search = st.text_input("Search terms...", placeholder="e.g. Corsi, icing, xG...")
    with col_cat:
        category = st.selectbox("Category", CATEGORIES)

    filtered = TERMS
    if search:
        q = search.lower()
        filtered = [t for t in filtered if
                    q in t["term"].lower() or
                    q in t["definition"].lower() or
                    q in t.get("data_context", "").lower()]
    if category != "All":
        filtered = [t for t in filtered if t["category"] == category]

    st.markdown(f"""
    <div style='font-size:0.75rem; color:#7a9bbf; text-transform:uppercase;
                letter-spacing:0.1em; margin: 0.5rem 0 1rem;'>
        {len(filtered)} term{'s' if len(filtered) != 1 else ''} shown
    </div>
    """, unsafe_allow_html=True)

    CAT_COLORS = {
        "Rules": "#c0392b",
        "Analytics": "#00b4d8",
        "Infrastructure": "#9b59b6",
        "Hockey Ops": "#f0a500",
    }

    for term in filtered:
        color = CAT_COLORS.get(term["category"], "#7a9bbf")
        st.markdown(f"""
        <div style='background:#0d2240; border-left:3px solid {color};
                    border-radius:0 8px 8px 0; padding:1rem 1.2rem;
                    margin-bottom:0.8rem;'>
            <div style='display:flex; align-items:center; gap:0.6rem; margin-bottom:0.4rem;'>
                <span style='font-family:"Barlow Condensed",sans-serif; font-size:1.2rem;
                             font-weight:800; color:{color}; text-transform:uppercase;
                             letter-spacing:0.04em;'>
                    {term['term']}
                </span>
                <span style='background:{color}22; color:{color}; border:1px solid {color}44;
                             border-radius:20px; padding:0.05rem 0.5rem;
                             font-size:0.65rem; font-weight:600; text-transform:uppercase;
                             letter-spacing:0.08em;'>
                    {term['category']}
                </span>
            </div>
            <div style='font-size:0.85rem; color:#e8f4f8; line-height:1.55; margin-bottom:0.5rem;'>
                {term['definition']}
            </div>
            <div style='background:#0a1628; border-radius:4px; padding:0.5rem 0.7rem;'>
                <span style='font-size:0.68rem; color:#f0a500; text-transform:uppercase;
                             letter-spacing:0.1em; font-weight:600;'>Data Engineering Context</span><br>
                <span style='font-size:0.78rem; color:#7a9bbf; line-height:1.5;'>
                    {term.get('data_context', 'N/A')}
                </span>
            </div>
        </div>
        """, unsafe_allow_html=True)
