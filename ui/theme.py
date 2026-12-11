"""Design tokens, global CSS and inline icons."""
import base64
import streamlit as st

CRIMSON, INK, MUTED = "#A30F37", "#17132B", "#656779"
LEVELS = {"Low Risk": "#157F5B", "Suspicious": "#B45309", "High Risk": "#BE123C"}
TINTS = {"crimson": ("#A30F37", "#FFF0F3"), "blue": ("#2457C5", "#EFF4FF"),
         "violet": ("#6D3FC4", "#F5F1FF"), "green": ("#157F5B", "#EDF9F4")}
ICONS = {
    "link": '<path d="M10 13a5 5 0 007.5.5l3-3a5 5 0 00-7-7l-1.7 1.7M14 11a5 5 0 00-7.500-.5l-3 3a5 5 0 007 7l1.700-1.700"/>',
    "file": '<path d="M14 3H6a2 2 0 00-2 2v14a2 2 0 002 2h12a2 2 0 002-2V9zM14 3v6h6M8 13h8M8 17h6"/>',
    "shield": '<path d="M12 3l8 3v6c0 5-4 8-8 9-4-1-8-4-8-9V6zM8.500 12l2.500 2.500 4.500-5"/>',
    "spark": '<path d="M11 3l2 6 6 2-6 2-2 6-2-6-6-2 6-2zM19 16v5M16.500 18.500h5"/>',
    "scan": '<path d="M4 8V5a1 1 0 011-1h3M16 4h3a1 1 0 011 1v3M20 16v3a1 1 0 01-1 1h-3M8 20H5a1 1 0 01-1-1v-3"/><circle cx="12" cy="12" r="3"/>',
    "alert": '<path d="M12 4l9 16H3zM12 10v4M12 17.500v.1"/>',
}

def svg(name, color, size=22):
    return (f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="{color}" '
            f'stroke-width="1.800" stroke-linecap="round" stroke-linejoin="round">{ICONS[name]}</svg>')

def img(markup, cls="", alt=""):
    data = base64.b64encode(markup.encode()).decode()
    return f'<img class="{cls}" alt="{alt}" src="data:image/svg+xml;base64,{data}">'

def _mark(name, color, size=22):
    return svg(name, color, size).replace("<svg ", '<svg xmlns="http://www.w3.org/2000/svg" ', 1)

def icon(name, tint):
    """Icon tile. Two glyphs are stacked: tinted (rest) and white (hover). On hover the tile fills with its dark colour."""
    color, bg = TINTS[tint]
    return (f'<span class="ic" style="background:{bg};--dark:{color}">'
            f'{img(_mark(name, color), "ic-a")}{img(_mark(name, "#fff"), "ic-b")}</span>')

def glyph(name, color="#fff", size=20):
    return img(_mark(name, color, size))

CSS = """
@import url('https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700;800&display=swap');
.stApp{background:#fff;color:#17132B}
.stApp,.stApp p,.stApp button,.stApp input,.stApp h1,.stApp h2,.stApp h3,.stApp h4{font-family:Manrope,system-ui,sans-serif}
[data-testid="stHeader"]{background:transparent}
.block-container{padding:2.5rem 2rem 3rem;max-width:1280px}
.stApp h1{font-size:1.8rem;letter-spacing:-.02em;padding:.2rem 0}.stApp h4{font-size:1.02rem;padding:0;margin:0}
.stApp button{border-radius:10px;transition:background .15s,border-color .15s}
.stApp button:focus-visible{outline:2px solid #A30F37;outline-offset:2px}
[data-testid="stSidebar"]{background:#fff;border-right:1px solid #EDEDF2}
[data-testid="stSidebar"] button{border:0;background:transparent;justify-content:flex-start;min-height:42px}
[data-testid="stSidebar"] button>div{justify-content:flex-start;width:100%}
[data-testid="stSidebar"] button:hover{background:#FAF7F8}
[data-testid="stSidebar"] button[kind="primary"]{background:#FFF0F3;color:#A30F37;box-shadow:inset 3px 0 #A30F37}
[data-testid="stSidebar"] button[kind="primary"] p{font-weight:700}
.brand{display:flex;gap:10px;align-items:center;margin-bottom:8px}.brand b{display:block;font-size:1.15rem;font-weight:800}
.brand b span{color:#A30F37}.brand small,.muted{color:#656779;font-size:.78rem}
.me{display:flex;align-items:center;justify-content:flex-end;gap:10px;font-weight:600;font-size:.85rem}
.me i{font-style:normal;background:#17132B;color:#fff;border-radius:50%;width:36px;height:36px;display:grid;place-items:center;flex:none}
.st-key-hero{background:linear-gradient(105deg,#fff 35%,#FFF0F3);border-radius:20px;padding:28px}
.hero{display:flex;align-items:center;justify-content:space-between;gap:20px}.hero .art{width:46%;max-width:430px}
.hero h1{font-size:2.5rem!important;font-weight:500;line-height:1.12}.hero h1 b{display:block;font-weight:800}
.hero h1 b span{color:#A30F37}.hero .lead{font-weight:700;font-size:1.05rem;margin:12px 0 4px}.hero .muted{font-size:.9rem;max-width:380px}
@media(max-width:900px){.hero .art{display:none}.hero h1{font-size:2rem!important}}
.ic{width:42px;height:42px;border-radius:12px;display:grid;place-items:center;flex:none}
.stat{display:flex;gap:12px;align-items:center;border:1px solid #EDEDF2;border-radius:16px;padding:14px;min-height:98px}
.stat div{flex:1}.stat small{display:block;color:#656779;font-size:.74rem}.stat b{font-size:1.55rem;line-height:1.25}
.stat .spark{width:64px}
.st-key-stats [data-testid="stHorizontalBlock"],.st-key-actions [data-testid="stHorizontalBlock"]{flex-wrap:wrap}
.st-key-stats [data-testid="stColumn"]{min-width:200px}.st-key-actions [data-testid="stColumn"]{min-width:150px}
[class*="st-key-card_"],.st-key-intel,.st-key-tips{border:1px solid #EDEDF2;border-radius:16px;padding:20px}
/* Whole quick-action card is the click target */
[class*="st-key-qa_"]{position:relative;border-radius:14px;padding:18px 10px;text-align:center;border:1px solid transparent}
[class*="st-key-qa_"]:hover{border-color:currentColor}[class*="st-key-qa_"]:focus-within{outline:2px solid #A30F37}
.st-key-qa_crimson{background:#FFF0F3;color:#A30F37}.st-key-qa_blue{background:#EFF4FF;color:#2457C5}
.st-key-qa_violet{background:#F5F1FF;color:#6D3FC4}.st-key-qa_green{background:#EDF9F4;color:#157F5B}
.qa .ic{background:#fff!important}
/* Icon tiles: on hover (icon, card or quick action) fill with the full dark colour and flip the glyph to white */
.ic{transition:background .2s ease,box-shadow .2s ease,transform .2s ease}
.ic img{grid-area:1/1;transition:opacity .2s ease}.ic .ic-b{opacity:0}
.ic:hover,.stat:hover .ic,[class*="st-key-qa_"]:hover .qa .ic{background:var(--dark)!important;box-shadow:0 8px 14px -6px var(--dark)}
.ic:hover .ic-a,.stat:hover .ic .ic-a,[class*="st-key-qa_"]:hover .qa .ic .ic-a{opacity:0}
.ic:hover .ic-b,.stat:hover .ic .ic-b,[class*="st-key-qa_"]:hover .qa .ic .ic-b{opacity:1}
.qa{display:flex;flex-direction:column;align-items:center;gap:6px;min-height:140px;color:#17132B}.qa small{color:#656779;font-size:.76rem}
[class*="st-key-qa_"] [data-testid="stElementContainer"]:has(button){position:absolute;inset:0;width:100%;height:100%;opacity:0}
[class*="st-key-qa_"] .stButton,[class*="st-key-qa_"] .stButton button{width:100%;height:100%}
.st-key-intel{background:radial-gradient(120% 90% at 100% 0%,#3A1F4F 0%,#1B1530 55%,#120E22 100%);border:1px solid #2E2747;color:#fff;padding:22px}
.st-key-intel h4{color:#fff}.st-key-intel .muted{color:#A9A3C0}
.ov-head .muted{display:block;margin-top:2px}.ov-head{display:flex;align-items:center;gap:12px}.ov-head>div{flex:1;min-width:0}.ov-head small{display:block;margin-top:2px}
.ov-ic{width:38px;height:38px;border-radius:11px;display:grid;place-items:center;flex:none;background:#ffffff14;border:1px solid #ffffff22}
.ov-badge{font-size:.68rem;font-weight:700;letter-spacing:.04em;text-transform:uppercase;padding:4px 10px;border-radius:20px;border:1px solid;white-space:nowrap}
.ov-tiles{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin:18px 0 20px}
.ov-tile{background:#ffffff0d;border:1px solid #ffffff1a;border-radius:12px;padding:12px 14px}
.ov-tile b{display:block;font-size:1.7rem;line-height:1.1;font-weight:800;font-variant-numeric:tabular-nums}
.ov-tile span{font-size:.72rem;color:#A9A3C0}
.ov-label{font-size:.68rem;font-weight:700;letter-spacing:.08em;text-transform:uppercase;color:#8F89A8;margin-bottom:10px}
.ov-stack{display:flex;gap:3px;height:8px;border-radius:8px;overflow:hidden;background:#ffffff14;margin-bottom:14px}
.ov-stack i{display:block;height:100%;min-width:0}
.ov-row{display:flex;align-items:center;gap:10px;font-size:.8rem;padding:7px 0;border-bottom:1px solid #ffffff12}
.ov-row:last-of-type{border-bottom:0}
.ov-row .dot{width:9px;height:9px;border-radius:50%;flex:none}.ov-row .k{flex:1}
.ov-row b{font-variant-numeric:tabular-nums;font-weight:700}.ov-row .pct{width:40px;text-align:right;color:#8F89A8;font-size:.74rem}
.ov-foot{margin-top:14px;padding-top:14px;border-top:1px solid #ffffff1a;font-size:.74rem;color:#A9A3C0}
.ov-foot b{display:block;margin-top:6px;color:#fff;font-weight:600;font-size:.8rem;background:#ffffff0f;border:1px solid #ffffff1a;border-radius:9px;padding:7px 10px;overflow-wrap:anywhere}
.st-key-tips{background:#FFF0F3;border:0}
.row{display:flex;align-items:center;gap:12px;min-width:0}.row .name{flex:1;overflow-wrap:anywhere;font-size:.86rem}
.row em{font-style:normal;font-size:.74rem;font-weight:700;padding:3px 10px;border-radius:20px;white-space:nowrap}
.row small{color:#656779;white-space:nowrap}
.verdict{border:1px solid #EDEDF2;border-left:5px solid;border-radius:14px;padding:16px 20px;display:flex;gap:20px;align-items:center}
.verdict strong{font-size:2rem}.verdict span{overflow-wrap:anywhere}
/* 3D depth and movement */
.stat,[class*="st-key-qa_"],[class*="st-key-card_"],.st-key-intel,.st-key-tips,.st-key-hero{
 box-shadow:0 1px 0 #fff inset,0 2px 3px #17132B0d,0 10px 22px -10px #17132B33;
 transition:transform .25s ease,box-shadow .25s ease}
.stat{background:linear-gradient(160deg,#fff,#FBFAFC);border-bottom:3px solid #E4E2EC}
[class*="st-key-qa_"]{border-bottom:4px solid #17132B1f}
.stat:hover{transform:perspective(700px) rotateX(6deg) rotateY(-6deg) translateY(-6px);box-shadow:0 22px 30px -16px #17132B55}
[class*="st-key-qa_"]:hover{transform:perspective(700px) rotateX(8deg) translateY(-8px) scale(1.02);box-shadow:0 24px 28px -16px #17132B55}
[class*="st-key-qa_"]:active{transform:translateY(-1px)}
[class*="st-key-card_"]:hover,.st-key-intel:hover,.st-key-tips:hover{transform:translateY(-4px);box-shadow:0 22px 34px -18px #17132B55}
.ic{box-shadow:0 6px 10px -5px #17132B55}
.hero .art{filter:drop-shadow(0 18px 18px #A30F3733);animation:float 6s ease-in-out infinite}
@keyframes float{50%{transform:translateY(-10px)}}
@media(prefers-reduced-motion:reduce){.stApp *{transition:none!important;animation:none!important}.stat:hover,[class*="st-key-"]:hover{transform:none!important}}
"""

def style():
    st.markdown(f"<style>{CSS}</style>", unsafe_allow_html=True)
