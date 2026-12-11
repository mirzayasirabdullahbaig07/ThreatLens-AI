import html, os
import streamlit as st
from dotenv import load_dotenv

load_dotenv()
from database import db
from ui import components as ui, dashboard, theme
from ui.pages import PAGES

st.set_page_config(page_title="ThreatLens AI", page_icon="🛡️", layout="wide")
theme.style()
st.session_state.setdefault("page", "Dashboard")

def go(name):
    st.session_state.page = name
    st.session_state.search = ""
    st.session_state.pop("open", None)

def open_scan(scan_id):
    go("Scan History")
    st.session_state.open = scan_id

prefs = {"name": os.getenv("PROFILE_NAME", "Hamna Munir"), "ai": True, "probe": True, **db.settings()}
history = db.scans()
page = st.session_state.page

with st.sidebar:
    mark = theme.svg("shield", "#A30F37", 38)
    mark = mark.replace("<svg ", '<svg xmlns="http://www.w3.org/2000/svg" ', 1)
    st.html(f'<div class="brand">{theme.img(mark)}<div><b>ThreatLens <span>AI</span></b>'
            '<small>Investigate, analyze, stay safe</small></div></div>')
    for name, (ic, _) in PAGES.items():
        st.button(name, key=f"nav_{name}", icon=f":material/{ic}:", on_click=go, args=(name,), use_container_width=True,
                  type="primary" if page == name else "secondary")

search_col, bell, me = st.columns([6, 1, 2], vertical_alignment="center")
query = search_col.text_input("Search", key="search", placeholder="Search scanned links and files",
                              label_visibility="collapsed").strip()
high = [s for s in history if s["level"] == "High Risk"]
with bell.popover(f"🔔 {len(high)}", help="High-risk scans"):
    st.caption("Latest high-risk scans" if high else "No high-risk scans")
    for s in high[:5]:
        st.button(ui.clean(s["host"], 40), key=f"bell{s['id']}", on_click=open_scan, args=(s["id"],))
initials = "".join(w[0] for w in prefs["name"].split()[:2]).upper()
me.html(f'<div class="me"><i>{html.escape(initials)}</i><span>{html.escape(prefs["name"])}</span></div>')

if "flash" in st.session_state:
    st.toast(st.session_state.pop("flash"))

if query:
    st.title("Search results")
    matches = [s for s in history if query.lower() in (s["url"] + " " + s["host"]).lower()]
    if not matches:
        st.info("No saved scan matches that search.")
    for s in matches[:20]:
        ui.scan_row(s, open_scan, "find")
elif page == "Dashboard":
    dashboard.render(history, go, open_scan)
else:
    st.title(page)
    PAGES[page][1](history=history, prefs=prefs, go=go, open_scan=open_scan)
