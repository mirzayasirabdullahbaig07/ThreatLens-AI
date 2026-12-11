"""Every page other than the dashboard."""
import csv, io, os, zipfile
from collections import Counter
from pathlib import Path
import streamlit as st
from agents.orchestrator import investigate, investigate_document
from agents.ai_agent import explain
from database import db
from ui import components as ui, dashboard

def run_scan(label, action, slot, use_ai):
    try:
        with st.spinner(label):
            res = action()
            if use_ai:
                try:
                    res["ai"], res["ai_log"], res["ai_error"] = explain(res)
                except Exception:
                    res["ai_error"] = "The AI explanation failed. The scan itself completed."
            st.session_state[slot] = db.save(res)
        st.rerun()
    except ValueError as e:
        st.error(str(e))
    except ImportError:
        st.error("A library is missing. Run: pip install -r requirements.txt")
    except OSError:
        st.error("The scan could not connect or read the data. Check your connection and try again.")

def show_last(history, slot):
    last = next((s for s in history if s["id"] == st.session_state.get(slot)), None)
    if last:
        ui.result(last)

def url_scanner(history, prefs, **_):
    with st.form("url"):
        raw = st.text_input("URL to investigate", placeholder="https://example.com")
        probe = st.checkbox("Check redirects (this server contacts the site)", value=prefs["probe"])
        use_ai = st.checkbox("AI investigation (sends findings and the URL without its query to Groq)", value=prefs["ai"])
        sent = st.form_submit_button("Scan URL", type="primary")
    if sent and not raw.strip():
        st.error("Enter a URL to scan.")
    elif sent:
        run_scan("Investigating", lambda: investigate(raw.strip(), probe), "last", use_ai)
    show_last(history, "last")

def document_scanner(history, prefs, **_):
    up = st.file_uploader("PDF or Word file, up to 10 MB", type=["pdf", "docx", "docm"])
    use_ai = st.checkbox("AI explanation (sends findings, not the file, to Groq)", value=prefs["ai"])
    if st.button("Scan document", type="primary", disabled=not up):
        run_scan("Inspecting without running anything", lambda: investigate_document(up.name, up.getvalue()), "last_doc", use_ai)
    show_last(history, "last_doc")

def privacy_auditor(**_):
    st.write("The Chrome extension reads a site's camera, microphone, location and notification settings. "
             "It shows what is permitted, not whether a device was actually used.")
    st.markdown("1. Download and unzip the extension.\n2. Open `chrome://extensions` and turn on **Developer mode**.\n"
                "3. Choose **Load unpacked** and select the unzipped folder.\n4. Visit a website and click the ThreatLens icon.")
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        for f in (Path(__file__).parent.parent / "extension").iterdir():
            z.write(f, f.name)
    st.download_button("Download extension", buf.getvalue(), "threatlens-extension.zip", type="primary")

def empty(go):
    st.info("No scans yet. Run your first scan to fill this page.")
    st.button("Scan a URL", type="primary", on_click=go, args=("URL Scanner",))

def ai_investigation(history, go, **_):
    if not history:
        return empty(go)
    pick = st.selectbox("Scan to investigate", history, format_func=lambda s: f"#{s['id']} {s['level']}: {ui.clean(s['host'])}")
    if st.button("Run AI investigation", type="primary"):
        try:
            with st.spinner("The agent is reviewing the evidence"):
                pick["ai"], pick["ai_log"], pick["ai_error"] = explain(pick)
            db.update(pick)
        except Exception:
            st.error("The AI investigation failed. Check your Groq key in Settings and try again.")
    ui.result(pick)

def scan_history(history, go, open_scan, **_):
    if not history:
        return empty(go)
    chosen = next((s for s in history if s["id"] == st.session_state.get("open")), None)
    if chosen:
        st.button("Back to all scans", icon=":material/arrow_back:", on_click=lambda: st.session_state.pop("open", None))
        return ui.result(chosen)
    level = st.radio("Risk level", ["All", "High Risk", "Suspicious", "Low Risk"], horizontal=True)
    shown = [s for s in history if level in ("All", s["level"])]
    if not shown:
        st.info(f"No {level.lower()} scans.")
    size = 15
    pages = max(1, -(-len(shown) // size))
    n = st.number_input(f"Page (of {pages})", 1, pages, 1) if pages > 1 else 1
    for s in shown[(n - 1) * size:n * size]:
        ui.scan_row(s, open_scan, "hist")

def safe_cell(value):
    text = str(value)
    return "'" + text if text.startswith(("=", "+", "-", "@", "\t", "\r")) else text

def reports(history, go, open_scan, **_):
    if not history:
        return empty(go)
    dashboard.stats(history)
    left, right = st.columns(2)
    with left:
        st.subheader("Risk levels")
        counts = Counter(s["level"] for s in history)
        st.bar_chart({"Scans": {k: counts[k] for k in ("High Risk", "Suspicious", "Low Risk")}}, color="#A30F37")
    with right:
        st.subheader("Most frequent indicators")
        common = Counter(f["title"] for s in history for f in s["findings"]).most_common(6)
        if not common:
            st.write("No indicators recorded.")
        for title, n in common:
            st.text(f"{n} × {title}")
    out = io.StringIO()
    w = csv.writer(out)
    w.writerow(["id", "created", "level", "score", "host", "url"])
    for s in history:
        w.writerow([safe_cell(s[k]) for k in ("id", "created", "level", "score", "host", "url")])
    st.download_button("Export all scans (CSV)", out.getvalue(), "threatlens-scans.csv", "text/csv", type="primary")
    st.subheader("Individual reports")
    pick = st.selectbox("Scan", history, format_func=lambda s: f"#{s['id']} {s['level']}: {ui.clean(s['host'])}")
    st.button("Open report", on_click=open_scan, args=(pick["id"],))

def settings(history, prefs, **_):
    with st.form("prefs"):
        name = st.text_input("Display name", prefs["name"], max_chars=40)
        ai = st.checkbox("Use AI explanations by default", prefs["ai"])
        probe = st.checkbox("Check redirects by default", prefs["probe"])
        if st.form_submit_button("Save settings", type="primary"):
            db.save_settings({"name": name.strip() or prefs["name"], "ai": ai, "probe": probe})
            st.session_state.flash = "Settings saved"
            st.rerun()
    st.subheader("API keys")
    st.caption("Add keys to a .env file, then restart the app. Keys are never shown here.")
    for var in ("GROQ_API_KEY", "VIRUSTOTAL_API_KEY", "SAFE_BROWSING_API_KEY"):
        st.write(f"`{var}`: {'set' if os.getenv(var) else 'not set'}")
    st.subheader("Data")
    sure = st.checkbox(f"I want to permanently delete all {len(history)} saved scans")
    if st.button("Delete scan history", disabled=not (sure and history)):
        db.clear()
        st.session_state.flash = "Scan history deleted"
        st.rerun()

PAGES = {"Dashboard": ("home", None), "URL Scanner": ("link", url_scanner),
         "Document Scanner": ("description", document_scanner), "Browser Privacy Auditor": ("shield", privacy_auditor),
         "AI Investigation": ("auto_awesome", ai_investigation), "Scan History": ("history", scan_history),
         "Security Reports": ("summarize", reports), "Settings": ("settings", settings)}
