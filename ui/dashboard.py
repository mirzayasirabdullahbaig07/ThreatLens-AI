"""Dashboard. Every number comes from saved scans."""
from collections import Counter
from datetime import datetime, timedelta, timezone
import html
import streamlit as st
from ui.components import scan_row, clean
from ui.theme import LEVELS, TINTS, glyph, icon, img

ART = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 420 250" fill="none">
<ellipse cx="210" cy="215" rx="125" ry="25" fill="#FADCE3"/><ellipse cx="210" cy="207" rx="90" ry="17" fill="#fff" stroke="#EFB9C5"/>
<ellipse cx="210" cy="130" rx="165" ry="42" stroke="#D63A5E" opacity=".35" transform="rotate(-7 210 130)"/>
<path d="M210 28l70 25v56c0 43-30 71-70 88-40-17-70-45-70-88V53z" fill="#A30F37" stroke="#F4A9B9" stroke-width="5"/>
<path d="M210 44l55 20v46c0 33-22 55-55 71z" fill="#fff" opacity=".08"/>
<path d="M195 106V93a15 15 0 0130 0v13" stroke="#fff" stroke-width="8"/><rect x="184" y="105" width="52" height="43" rx="9" fill="#fff"/>
<circle cx="210" cy="123" r="6" fill="#A30F37"/><path d="M210 126v10" stroke="#A30F37" stroke-width="4"/>
<g fill="#fff" stroke="#EFC3CD"><rect x="62" y="40" width="52" height="58" rx="12"/><rect x="30" y="130" width="52" height="58" rx="12"/><rect x="320" y="62" width="52" height="58" rx="12"/></g>
<g stroke="#A30F37" stroke-width="3" stroke-linecap="round"><path d="M84 73l9-9a7 7 0 0110 10l-8 8M91 68L81 78M87 64l-8 8a7 7 0 0010 10"/>
<path d="M44 148h22M44 159h24M44 170h15"/><path d="M335 92l8 8 15-17"/></g>
<g fill="#D63A5E"><circle cx="52" cy="112" r="4"/><circle cx="357" cy="142" r="4"/><circle cx="298" cy="40" r="3"/></g></svg>"""

TIPS = ("Enter sensitive website addresses directly instead of following links.",
        "Do not enable macros in unsolicited documents.",
        "Verify urgent payment or password requests through a trusted channel.",
        "Enable two-factor authentication on important accounts.")

def spark(values, color):
    top = max(values) or 1
    pts = " ".join(f"{i*15},{28-24*v/top:.1f}" for i, v in enumerate(values))
    return img(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 90 32"><polyline points="{pts}" fill="none" '
               f'stroke="{color}" stroke-width="2"/></svg>', "spark", "Last 7 days: " + ", ".join(map(str, values)))

def stats(history):
    days = [(datetime.now(timezone.utc) - timedelta(days=d)).strftime("%Y-%m-%d") for d in range(6, -1, -1)]
    low = [s for s in history if s["level"] == "Low Risk"]
    cards = (("Total scans", "scan", "crimson", history),
             ("Threats detected", "alert", "crimson", [s for s in history if s["level"] != "Low Risk"]),
             ("Files analyzed", "file", "blue", [s for s in history if "sha256" in s]),
             ("Low-risk share", "shield", "green", low))
    with st.container(key="stats"):
        for col, (label, ic, tint, hits) in zip(st.columns(4), cards):
            series = [sum(s["created"].startswith(d) for s in hits) for d in days]
            value, note = len(hits), f"{series[-1]} today"
            if label == "Low-risk share":
                value = f"{round(100*len(low)/len(history))}%" if history else "–"
                note = f"{len(low)} of {len(history)} scans"
            col.html(f'<div class="stat">{icon(ic, tint)}<div><small>{label}</small><b>{value}</b>'
                     f'<small>{note}</small></div>{spark(series, TINTS[tint][0])}</div>')

def intelligence(history):
    counts = Counter(s["level"] for s in history)
    indicators = Counter(f["title"] for s in history for f in s["findings"])
    total = len(history)
    levels = (("High Risk", "#FF5C7C"), ("Suspicious", "#F5B544"), ("Low Risk", "#52C99A"))
    if not total:
        posture, pc = "No data", "#A9A3C0"
    elif counts["High Risk"]:
        posture, pc = "Elevated", "#FF5C7C"
    elif counts["Suspicious"]:
        posture, pc = "Watch", "#F5B544"
    else:
        posture, pc = "Healthy", "#52C99A"
    stack = "".join(f'<i style="width:{100*counts[k]/total:.1f}%;background:{c}"></i>' for k, c in levels if counts[k])
    rows = "".join(f'<div class="ov-row"><span class="dot" style="background:{c}"></span><span class="k">{k}</span>'
                   f'<b>{counts[k]}</b><span class="pct">{round(100*counts[k]/total) if total else 0}%</span></div>'
                   for k, c in levels)
    common = indicators.most_common(1)
    top = html.escape(clean(common[0][0], 45)) if common else "No indicators recorded yet"
    st.html(f'<div class="ov-head"><span class="ov-ic">{glyph("shield", "#fff", 20)}</span>'
            f'<div><h4>Threat overview</h4><span class="muted">Based on your scan history</span></div>'
            f'<span class="ov-badge" style="color:{pc};border-color:{pc}55;background:{pc}1a">{posture}</span></div>'
            f'<div class="ov-tiles"><div class="ov-tile"><b>{counts["High Risk"]}</b><span>High risk</span></div>'
            f'<div class="ov-tile"><b>{sum(indicators.values())}</b><span>Indicators found</span></div></div>'
            f'<div class="ov-label">Risk distribution</div>'
            f'<div class="ov-stack">{stack}</div>{rows}'
            f'<div class="ov-foot">Most frequent indicator<b>{top}</b></div>')

def render(history, go, open_scan):
    with st.container(key="hero"):
        st.html(f'<div class="hero"><div><h1>Welcome to <b>ThreatLens <span>AI</span></b></h1>'
                f'<div class="lead">Intelligent threat analysis for links and documents</div>'
                f'<div class="muted">Assess URLs, inspect documents and review browser permissions before you engage.</div></div>'
                f'{img(ART, "art")}</div>')
        st.button("Start a new scan", type="primary", icon=":material/arrow_forward:", on_click=go, args=("URL Scanner",))
    stats(history)

    left, right = st.columns([2.3, 1])
    with left, st.container(key="card_actions"):
        st.html("<h4>Quick actions</h4>")
        actions = (("link", "crimson", "Scan a link", "Assess a URL for risk", "URL Scanner"),
                   ("file", "blue", "Scan a document", "Inspect PDF and Word files", "Document Scanner"),
                   ("shield", "violet", "Audit permissions", "Review site access", "Browser Privacy Auditor"),
                   ("spark", "green", "AI investigation", "Get an analysis of a scan", "AI Investigation"))
        with st.container(key="actions"):
            for col, (ic, tint, title, sub, target) in zip(st.columns(4), actions):
                with col, st.container(key=f"qa_{tint}"):
                    st.html(f'<div class="qa">{icon(ic, tint)}<b>{title}</b><small>{sub}</small></div>')
                    st.button(title, key=f"go_{tint}", on_click=go, args=(target,))
    with right, st.container(key="intel"):
        intelligence(history)

    left, right = st.columns([2.3, 1])
    with left, st.container(key="card_recent"):
        a, b = st.columns([5, 1], vertical_alignment="center")
        a.html("<h4>Recent activity</h4>")
        b.button("View all", on_click=go, args=("Scan History",), use_container_width=True)
        if not history:
            st.caption("No activity yet. Run your first scan to see results here.")
        for s in history[:4]:
            scan_row(s, open_scan, "recent")
    with right, st.container(key="tips"):
        st.html(f'<h4>Security guidance</h4><p>{TIPS[datetime.now().timetuple().tm_yday % len(TIPS)]}</p>')
        with st.popover("Learn more"):
            st.markdown("\n".join(f"- {t}" for t in TIPS))
