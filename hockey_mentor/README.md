# hockey-analytics-notes

A personal Streamlit app I built to learn hockey analytics as a data engineer with no sports background.

I kept Googling the same terms (Corsi? xG? what even is icing?) and hitting Wikipedia pages that didn't connect to the data engineering side at all. So I built this — part reference tool, part live stats explorer, part notes dump.

## what it does

| page | what |
|------|------|
| **Ask a Question** | type in any concept, get an explanation with data context |
| **Live Stats** | current NHL standings, today's scores, team rosters via the public NHL API |
| **Glossary** | hockey terms I kept looking up, each with a "what does this mean for the pipeline" note |
| **DE Playbook** | the actual schemas, pipelines, hockey calendar, and stack breakdown |

## setup

```bash
git clone https://github.com/niriksha-narendra/hockey-analytics-notes
cd hockey-analytics-notes
pip install -r requirements.txt
```

create a `.env` file for the Q&A tab (everything else works without it):

```
LLM_API_KEY=your-key-here
```

run it:

```bash
streamlit run app.py
```

opens at `http://localhost:8501`

## structure

```
├── app.py                  # entry point, routing, global styles
├── requirements.txt
├── .env                    # not committed — add your key here
├── .gitignore
└── pages/
    ├── home.py             # landing page
    ├── chat.py             # Q&A tab
    ├── stats.py            # live NHL API data
    ├── glossary.py         # searchable term reference
    └── de_playbook.py      # pipelines, schemas, calendar, stack
```

## data sources

- **NHL API** (`api-web.nhle.com/v1`) — public, no auth required, used for standings/scores/rosters
- **Q&A** — needs an LLM API key (Anthropic works, set `LLM_API_KEY` in `.env`)

NHL API calls are cached for 5 minutes so you don't hammer it while poking around.

## things I learned building this

- the NHL API coordinate system flips every period — you have to normalize to attacking direction before doing anything spatial
- tracking data player IDs don't match the NHL API player IDs — you need a crosswalk table
- strength state (5v5, 5v4, 4v5, etc.) has to be filtered on basically every model — even-strength and power play are completely different games
- the hockey calendar drives everything: trade deadline in March means cap models need to be live and reliable; draft prep in April-June means prospect pipelines spike

## resources that helped

- [Evolving Hockey](https://evolving-hockey.com) — best public advanced stats site
- [Natural Stat Trick](https://www.naturalstattrick.com) — shot quality and possession data
- [MoneyPuck](https://moneypuck.com) — xG model and methodology writeup
- [NHL API docs (community)](https://gitlab.com/dword4/nhlapi) — the API isn't officially documented so this is essential

## notes

this is a learning project, not production code. the glossary is my understanding as of when i wrote it — some definitions might be simplified. if something's wrong, open an issue.
