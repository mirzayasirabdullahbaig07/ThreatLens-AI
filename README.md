<p align="center"><img src="docs/banner.png" alt="ThreatLens AI" width="100%"></p>

<h1 align="center">ThreatLens AI</h1>

<p align="center">An AI investigator for suspicious links and documents.<br>It shows the evidence behind every risk score and recommends safe next steps.</p>

<p align="center">
<img alt="Python" src="https://img.shields.io/badge/Python-3.10%2B-BE123C">
<img alt="Streamlit" src="https://img.shields.io/badge/Streamlit-App-7C3AED">
<img alt="AI" src="https://img.shields.io/badge/AI-Groq%20agent-0F766E">
<img alt="Hackathon" src="https://img.shields.io/badge/Hackathon-Agent%20Stack%2048-F59E0B">
</p>

---

**An AI investigator for suspicious links and documents.** Small teams get phishing links and strange attachments every day but rarely have a security analyst. ThreatLens AI inspects them, shows the evidence behind every risk score, and recommends safe next steps.

Built for the Agent Stack 48 AI Agents Hackathon (track: Specialized AI Agents).

## What it does

| Module | Capabilities |
|---|---|
| **URL Scanner** | Validation, HTTPS and structure checks, IP-based and lookalike host detection, SSRF-safe redirect tracing, VirusTotal and Google Safe Browsing lookups |
| **Document Scanner** | Static PDF and DOCX/DOCM inspection: JavaScript, automatic actions, embedded files, macros, external references, DDE fields, embedded links, metadata, VirusTotal hash lookup |
| **AI Investigation** | A Groq-hosted model reviews the collected evidence, can look up domain registration (RDAP) on its own, and writes an explanation with limitations and next steps |
| **Browser Privacy Auditor** | A Manifest V3 Chrome extension that shows a site's camera, microphone, location and notification settings |
| **History and Reports** | SQLite scan history, per-scan detail view, downloadable Markdown reports with defanged links |

Every dashboard number is calculated from saved scans. There is no sample data.

## How it works

```
Input (URL or file)
   |
Orchestrator  ->  URL agent / Document agent  (rule-based static analysis)
              ->  Threat Intelligence agent   (VirusTotal, Safe Browsing)
              ->  Risk scoring                (transparent rules)
              ->  AI Investigator (Groq)      (explains evidence, may call the RDAP tool)
              ->  Report + SQLite history
```

- The score comes only from documented rules. The AI cannot change it.
- The AI receives findings, not files, and URLs without query strings or credentials.
- If Groq or any reputation service is unavailable, scanning still works and the limitation is shown.

### Scoring

Indicator points are added together and capped at 100. **0-29 Low Risk, 30-59 Suspicious, 60+ High Risk.** The score is a heuristic, not a probability of infection.

| URL indicator | Points | Document indicator | Points |
|---|---|---|---|
| Safe Browsing match | 70 | Launch action | 40 |
| VirusTotal, 3+ engines malicious | 60 | External content reference, DDE field | 40 each |
| VirusTotal, 1-2 malicious | 30 | Office macros | 35 |
| IP address host, user info in URL | 30 each | PDF JavaScript | 30 |
| Internationalized domain | 20 | Embedded file or object, extension mismatch | 25 each |
| No HTTPS, URL shortener, redirect to another host | 15 each | Auto-run macro keywords, password-protected file | 25, 20 |
| Credential words, many subdomains | 10 each | Suspicious macro keywords, risky embedded link | 20 each |
| Very long URL | 5 | VirusTotal file hash, 3+ engines malicious | 60 |

## Safety

- Submitted URLs are never opened in your browser, and extracted links are shown as text.
- Redirect probing uses public addresses only, ports 80 and 443, no bodies, and connects to the validated IP to prevent DNS rebinding. It can be switched off per scan.
- Uploaded files are parsed statically and never executed. Size limit 10 MB, with archive size checks for Word files.
- API keys are read from environment variables and never displayed.
- A clean result does not prove a link or file is safe. Every report states its limitations.

## Quick start (Python 3.10+)

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env             # then add your keys
streamlit run app.py
```

| Variable | Purpose | Where to get it |
|---|---|---|
| `GROQ_API_KEY` | AI investigator | console.groq.com/keys (free tier) |
| `VIRUSTOTAL_API_KEY` | URL and file-hash reputation | virustotal.com, profile, API key (free) |
| `SAFE_BROWSING_API_KEY` | Optional URL reputation | Google Cloud, enable Safe Browsing API |
| `GROQ_MODEL` | Optional, default `openai/gpt-oss-120b` | |
| `PROFILE_NAME` | Optional name in the header | |

All keys are optional. Without them, the scanner runs on rule-based checks only.

## Chrome extension

1. Open the **Browser Privacy Auditor** page and download the extension, or use the `extension/` folder.
2. Open `chrome://extensions` and turn on Developer mode.
3. Choose **Load unpacked** and select the extension folder.
4. Open a website and click the ThreatLens icon.

The extension reads Chrome's permission settings for the current site. It shows what is permitted, not whether a camera, microphone or location was actually used.

## Project structure

```
app.py          Streamlit app and navigation
ui/             Styling, dashboard, result view
analyzers/      URL and document analysis
intel/          VirusTotal and Safe Browsing clients
agents/         Orchestrator and Groq AI investigator
scoring/        Risk scoring
database/       SQLite history
reports/        Markdown report builder
extension/      Chrome extension (Manifest V3)
tests/          Unit tests
```

Run the tests with `python -m unittest discover -s tests -t .`

## Deployment (Streamlit Community Cloud)

1. Push this repository to GitHub without your `.env` file.
2. At share.streamlit.io create an app pointing to `app.py`.
3. Add your keys under Advanced settings, Secrets, as `GROQ_API_KEY = "..."`.

The demo has no login, all visitors share one history, and the database is not persistent, so do not scan private links or files on a public deployment.

## Limitations

- Static analysis only. It cannot detect everything and does not run files in a sandbox.
- Legacy `.doc` files are not supported. YARA rules are not included yet.
- VirusTotal's public API and Safe Browsing are for non-commercial use. Check their terms before commercial use.
- AI explanations can contain mistakes. Treat them as a summary of the evidence, and make the final decision yourself.

## Team

- Mirza Yasir Abdullah Baig
- Hamna Munir
