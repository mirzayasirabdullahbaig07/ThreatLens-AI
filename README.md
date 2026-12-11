# ThreatLens AI
Evidence-based security investigation. This milestone: dashboard, URL scanner, history, reports.

## Setup (Python 3.10+)
    python -m venv .venv
    source .venv/bin/activate      # Windows: .venv\Scripts\activate
    pip install -r requirements.txt
    cp .env.example .env           # optional API keys
    streamlit run app.py
    python -m unittest discover -s tests -t .

## Architecture
`app.py` UI, `ui/` components, `analyzers/` URL checks, `intel/` reputation, `agents/` orchestrator,
`scoring/` risk, `database/` SQLite, `reports/` Markdown export.

## Scoring
Indicator points are summed and capped at 100. 0-29 Low Risk, 30-59 Suspicious, 60+ High Risk.
Points are defined next to each check. The score is not a probability.

## Status
Done: URL scanning, history, report download.
Groq agent (`agents/ai_agent.py`): decides when to look up domain registration (RDAP), then explains the evidence. The score stays rule-based.
PDF and DOCX/DOCM static analysis (`analyzers/document.py`), VirusTotal hash lookup.
Not yet: YARA rules, Chrome extension.

## Deployment (Streamlit Community Cloud)
Push to GitHub, create an app pointing to `app.py`, and add keys as root-level secrets.
There is no login and history is shared by all visitors, so do not scan private links on a public deployment.
SQLite there is not persistent.

VirusTotal's public API and Safe Browsing are for non-commercial use; check their terms before any commercial launch.
