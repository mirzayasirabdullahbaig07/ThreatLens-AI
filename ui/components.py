"""Shared pieces: formatting, scan rows and the scan result view."""
import html
from datetime import datetime, timezone
import streamlit as st
from reports.markdown import build
from ui.theme import LEVELS, TINTS, svg, img

def ago(created):
    t = datetime.strptime(created, "%Y-%m-%d %H:%M UTC").replace(tzinfo=timezone.utc)
    m = max(0, int((datetime.now(timezone.utc) - t).total_seconds() // 60))
    return "just now" if m < 1 else f"{m} min ago" if m < 60 else f"{m//60} h ago" if m < 1440 else f"{m//1440} d ago"

def clean(text, limit=70):
    text = " ".join(str(text).split())
    return text if len(text) <= limit else text[:limit - 1] + "…"

def scan_row(s, open_scan, prefix):
    left, right = st.columns([5, 1], vertical_alignment="center")
    color = LEVELS[s["level"]]
    mark = svg("file" if "sha256" in s else "link", color).replace("<svg ", '<svg xmlns="http://www.w3.org/2000/svg" ', 1)
    left.html(f'<div class="row">{img(mark)}<span class="name">{html.escape(clean(s["host"]))}</span>'
              f'<em style="color:{color};background:{color}14">{s["level"]}</em><small>{ago(s["created"])}</small></div>')
    right.button("Details", key=f"{prefix}{s['id']}", on_click=open_scan, args=(s["id"],), use_container_width=True)

def result(s):
    c = LEVELS[s["level"]]
    st.html(f'<div class="verdict" style="border-left-color:{c}"><strong style="color:{c}">{s["score"]}/100</strong>'
            f'<span><b>{s["level"]}</b><br>{html.escape(s["host"])}</span></div>')
    st.code(s["url"], language=None, wrap_lines=True)
    if s.get("ai"):
        st.subheader("AI investigation")
        st.code(s["ai"], language=None, wrap_lines=True)
    if s.get("ai_log"):
        st.caption("Agent tool calls: " + "; ".join(s["ai_log"]))
    if s.get("ai_error"):
        st.warning(s["ai_error"])
    left, right = st.columns([3, 2])
    with left:
        st.subheader("Indicators")
        if not s["findings"]:
            st.write("No indicators triggered. This does not guarantee the item is safe.")
        for f in s["findings"]:
            with st.expander(f"{f['title']} (+{f['points']})"):
                st.text(f"{f['detail']}\nSource: {f['source']}")
        if s["redirects"]:
            st.subheader("Redirect path")
            st.code("\n".join(s["redirects"]), language=None, wrap_lines=True)
        if "sha256" in s:
            st.subheader("File details")
            st.code("\n".join([f"SHA-256: {s['sha256']}"] + [f"{k}: {v}" for k, v in s["meta"].items()]), language=None, wrap_lines=True)
            st.subheader("Extracted links (do not open)")
            st.code("\n".join(s["links"]) or "None found", language=None, wrap_lines=True)
    with right:
        st.subheader("Reputation")
        for k, v in s["reputation"].items():
            st.text(f"{k}: {v}")
        st.subheader("What to do")
        for a in s["actions"]:
            st.write("- " + a)
        for n in s["limitations"]:
            st.caption(n)
        st.download_button("Download report", build(s), f"threatlens-{s['id']}.md", key=f"dl{s['id']}")
