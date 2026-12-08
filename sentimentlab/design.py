"""Presentation tokens and local, decorative outline icons."""
from urllib.parse import quote

import streamlit as st

from .config import LABELS_TR

INK = "#182239"
MUTED = "#53617a"
INDIGO = "#4b38bc"
INDIGO_SOFT = "#a69aeb"
BACKGROUND = "#f6f7fb"
SURFACE = "#ffffff"
BORDER = "#dce1ee"
SENTIMENT_COLORS = dict(zip(LABELS_TR, ("#a63851", "#88601a", "#11735e")))
SENTIMENT_SURFACES = dict(zip(LABELS_TR, ("#fbeef1", "#fcf4e3", "#e7f5f0")))
FONT = "Inter, Segoe UI, system-ui, sans-serif"

ICONS = {
    "logo": '<path d="M3 12h4l3-7 4 14 3-7h4"/>',
    "overview": '<rect x="3" y="3" width="7" height="9" rx="1"/><rect x="14" y="3" width="7" height="5" rx="1"/><rect x="3" y="16" width="7" height="5" rx="1"/><rect x="14" y="12" width="7" height="9" rx="1"/>',
    "analysis": '<path d="M21 15a3 3 0 0 1-3 3H8l-5 3V6a3 3 0 0 1 3-3h12a3 3 0 0 1 3 3z"/><path d="M8 9h8M8 13h5"/>',
    "compare": '<path d="M4 7h15m-4-4 4 4-4 4M20 17H5m4-4-4 4 4 4"/>',
    "chart": '<path d="M3 3v18h18M8 16v-4m5 4V8m5 8V5"/>',
    "layers": '<path d="m12 3 9 5-9 5-9-5 9-5ZM3 12l9 5 9-5M3 16l9 5 9-5"/>',
    "data": '<ellipse cx="12" cy="5" rx="8" ry="3"/><path d="M4 5v14c0 4 16 4 16 0V5M4 12c0 4 16 4 16 0"/>',
    "target": '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1"/>',
    "trophy": '<path d="M8 21h8m-4-5v5M7 4h10v6a5 5 0 0 1-10 0zM7 6H4v2a4 4 0 0 0 4 4m9-6h3v2a4 4 0 0 1-4 4"/>',
    "bolt": '<path d="m13 2-9 12h7l-1 8 10-12h-7l1-8Z"/>',
    "check": '<path d="m5 12 4 4L19 6"/>',
    "clock": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
    "hash": '<path d="M4 9h16M4 15h16M10 3 8 21M16 3l-2 18"/>',
    "arrow": '<path d="M5 12h14m-6-6 6 6-6 6"/>',
    "info": '<circle cx="12" cy="12" r="9"/><path d="M12 11v5m0-8h.01"/>',
    "network": '<rect x="9" y="2" width="6" height="6" rx="1"/><path d="M12 8v4m-7 4v-4h14v4"/><rect x="2" y="16" width="6" height="6" rx="1"/><rect x="16" y="16" width="6" height="6" rx="1"/>',
}


def _svg_uri(name):
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" '
            'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
            f'{ICONS[name]}</svg>')
    return f'url("data:image/svg+xml,{quote(svg)}")'


def icon(name):
    return f'<span class="sl-icon sl-icon-{name}" aria-hidden="true"></span>'


def apply_design(active, navigation):
    tokens = {
        "ink": INK, "muted": MUTED, "accent": INDIGO, "canvas": BACKGROUND, "surface": SURFACE,
        "line": BORDER, "font": FONT, "accent-bg": "#efedff", "sidebar": "#f9f9fd",
        "shadow": "0 1px 2px #1822390a", "radius": "12px", "unit": "4px",
    }
    variables = ";".join(f"--sl-{name}:{value}" for name, value in tokens.items())
    masks = [f'.sl-icon-{name}{{mask-image:{_svg_uri(name)}}}' for name in ICONS]
    for slug, glyph in navigation.items():
        masks.append(f'.st-key-nav_{slug} button::before{{mask-image:{_svg_uri(glyph)}}}')
    css = FONTS_AND_LAYOUT + COMPONENTS + RESPONSIVE
    st.html(f"<style>:root{{{variables}}}{css}{''.join(masks)}"
            f".st-key-nav_{active} button{{background:var(--sl-accent-bg);color:#3c299c;font-weight:650;"
            "border-color:#ded8fb}}</style>")


FONTS_AND_LAYOUT = """
.stApp { color:var(--sl-ink); background:var(--sl-canvas); }
.stApp, button, input, textarea { font-family:var(--sl-font); }
.stMainBlockContainer { max-width:1380px; padding:3.4rem clamp(1.1rem,3vw,3rem) 3rem; }
[data-testid="stHeader"] { background:var(--sl-canvas); }
[data-testid="stSidebar"] { background:var(--sl-sidebar); border-right:1px solid var(--sl-line); }
[data-testid="stSidebarContent"] { padding-inline:0.15rem; }
[data-testid="stSidebar"] [data-testid="stVerticalBlock"] { gap:.25rem; }
.sl-wordmark { display:flex; align-items:center; gap:.75rem; margin:1.05rem 0 1.6rem; }
.sl-logo { display:grid; place-items:center; flex:0 0 39px; height:39px; background:var(--sl-accent);
 color:#fff; border-radius:11px; box-shadow:0 3px 8px #3c299c29; }
.sl-icon { display:inline-block; width:17px; height:17px; flex-shrink:0; background:currentColor;
 mask-size:contain; mask-position:center; mask-repeat:no-repeat; }
.sl-logo .sl-icon { width:23px; height:23px; }
.sl-wordmark strong { display:block; font-weight:740; font-size:1.08rem; line-height:1.2; letter-spacing:-.035em; }
.sl-wordmark small { color:var(--sl-muted); font-size:.76rem; }
.sl-nav-label { padding:.35rem .6rem .25rem; }
.sl-kicker, .sl-nav-label { text-transform:uppercase; letter-spacing:.085em; color:var(--sl-muted);
 font-size:.69rem; font-weight:690; line-height:1.55; }
[class*="st-key-nav_"] button { display:grid; grid-template-columns:18px minmax(0,1fr); align-items:center;
 justify-items:start; gap:.67rem; min-height:43px;
 text-align:left; border:1px solid transparent; padding:.42rem .64rem; border-radius:10px; color:#394760; }
[class*="st-key-nav_"] button::before { content:""; display:block; width:18px; height:18px;
 background:currentColor; mask-size:contain; mask-position:center; mask-repeat:no-repeat; }
[class*="st-key-nav_"] button:hover { background:#eeedf7; color:#3c299c; }
[class*="st-key-nav_"] button p { text-align:left; }
.sl-sidebar-status { border:1px solid var(--sl-line); border-radius:var(--sl-radius); padding:.77rem;
 background:#fff; margin:1.2rem 0 .4rem; }
.sl-sidebar-status strong { display:block; font-size:.85rem; }
.sl-sidebar-status small { color:var(--sl-muted); font-size:.74rem; }
.sl-dot { width:8px; height:8px; border-radius:50%; display:inline-block; background:#168069; margin-right:.35rem; }
.sl-dot.is-missing { background:#9b621b; }
.sl-heading { margin-bottom:.28rem; max-width:68rem; }
.sl-heading h1 { font-size:clamp(1.8rem,3.1vw,2.55rem); line-height:1.12; letter-spacing:-.045em;
 margin:.3rem 0 .42rem; padding:0; font-weight:740; color:var(--sl-ink); overflow-wrap:anywhere; }
.sl-heading p { color:var(--sl-muted); font-size:.96rem; line-height:1.55; margin:0; max-width:70ch; }
"""

COMPONENTS = """
.sl-stat, .sl-mini-result, .sl-empty, .sl-spotlight { min-width:0; border:1px solid var(--sl-line);
 border-radius:var(--sl-radius); background:var(--sl-surface); padding:1rem; box-shadow:var(--sl-shadow); }
.sl-stat { display:grid; grid-template-columns:30px minmax(0,1fr); align-content:start; align-items:start;
 gap:.18rem .58rem; min-height:100%; }
.sl-stat > .sl-icon-badge { grid-column:1; grid-row:1 / span 3; width:30px; height:30px; }
.sl-stat-label, .sl-stat-value, .sl-stat-detail { grid-column:2; }
.sl-icon-badge { display:inline-grid; place-items:center; width:32px; height:32px; border-radius:9px;
 background:var(--sl-accent-bg); color:var(--sl-accent); }
.sl-stat-label { color:var(--sl-muted); font-size:.8rem; font-weight:600; line-height:1.3; }
.sl-stat-value { font-size:clamp(1.25rem,2vw,1.75rem); font-weight:735; letter-spacing:-.043em;
 line-height:1.15; color:var(--sl-ink); overflow-wrap:anywhere; font-variant-numeric:tabular-nums; }
.sl-stat-detail { color:var(--sl-muted); font-size:.77rem; line-height:1.4; }
.sl-section { display:flex; align-items:flex-start; gap:.6rem; }
.sl-section h2, .sl-spotlight h2 { font-size:1.08rem; font-weight:720; margin:0; padding:0; line-height:1.3; letter-spacing:-.025em; }
.sl-section .sl-icon { color:var(--sl-accent); margin-top:.12rem; }
.sl-section p { margin:.24rem 0 0; color:var(--sl-muted); font-size:.81rem; line-height:1.46; }
[class*="st-key-panel_"], [class*="st-key-modelcard_"] { background:var(--sl-surface); min-width:0;
 border-radius:var(--sl-radius); box-shadow:var(--sl-shadow); }
[class*="st-key-modelcard_"]:has(button[data-testid="stBaseButton-primary"]) {
 background:#f8f6ff; border-color:#8270da; box-shadow:inset 0 0 0 1px #8270da; }
[class*="st-key-modelcard_"] button { min-height:42px; font-weight:650; }
.st-key-panel_analysis_result .sl-stat { padding:.56rem .5rem; grid-template-columns:minmax(0,1fr); }
.st-key-panel_analysis_result .sl-stat > .sl-icon-badge { display:none; }
.st-key-panel_analysis_result .sl-stat > :is(.sl-stat-label,.sl-stat-value,.sl-stat-detail) { grid-column:1; }
.st-key-panel_analysis_result .sl-stat-value { font-size:1.15rem; }
[class*="st-key-panel_"] [data-testid="stPlotlyChart"] { min-width:0; }
[class*="st-key-panel_"] [data-testid="stDataFrame"] { max-width:100%; }
.sl-model-meta { display:flex; flex-wrap:wrap; gap:.35rem .55rem; justify-content:space-between;
 font-size:.75rem; color:var(--sl-muted); line-height:1.4; }
.sl-model-meta strong { color:var(--sl-ink); }
.sl-model-state { font-size:.71rem; color:#226653; margin-top:.4rem; }
.sl-model-state.is-missing { color:#8c5514; }
.sl-empty { min-height:168px; display:grid; place-items:center; text-align:center; background:#fafaff;
 border:1px dashed #cfd2e6; padding:1.2rem; }
.sl-empty strong { display:block; margin:.6rem 0 .2rem; }
.sl-empty p, .sl-spotlight p, .sl-note { color:var(--sl-muted); font-size:.84rem; margin:.3rem 0 0; line-height:1.5; }
.sl-spotlight { background:#f0edff; border-color:#dcd5fc; }
.sl-spotlight h2 { font-size:1.26rem; margin:.5rem 0 .2rem; }
.sl-spotlight .sl-spotlight-score { color:#432bae; font-size:1.45rem; font-weight:735; letter-spacing:-.035em; }
.stApp .sl-flow { margin:.2rem 0; padding:0; list-style:none; display:flex; flex-wrap:wrap; align-items:stretch; gap:.5rem; }
.sl-flow li { display:flex; align-items:center; gap:.45rem; }
.sl-node { padding:.55rem .7rem; border:1px solid #dedaf5; background:#f6f4ff; color:#3d3478;
 border-radius:9px; font-weight:620; font-size:.82rem; line-height:1.35; }
.sl-flow .sl-icon { width:15px; height:15px; color:#776baa; }
.sl-result { background:var(--sl-tone-bg); border-radius:var(--sl-radius); padding:.87rem 1rem; color:var(--sl-tone); }
.sl-result strong { font-size:1.48rem; letter-spacing:-.035em; display:block; line-height:1.3; }
.sl-result span { font-size:.78rem; font-weight:630; }
.sl-prob { display:grid; grid-template-columns:minmax(0,1fr) auto; gap:.32rem .65rem; align-items:center;
 margin:.5rem 0; font-size:.82rem; font-variant-numeric:tabular-nums; }
.sl-prob progress { grid-column:1/-1; cursor:default; appearance:none; width:100%; height:7px; border:0;
 border-radius:5px; background:#eceef6; overflow:hidden; }
.sl-prob progress::-webkit-progress-bar { background:#eceef6; border-radius:5px; }
.sl-prob progress::-webkit-progress-value { background:var(--sl-tone); border-radius:5px; }
.sl-prob progress::-moz-progress-bar { background:var(--sl-tone); border-radius:5px; }
.sl-mini-result { padding:.74rem; }
.sl-mini-result strong { font-size:.91rem; }
.sl-mini-result p { font-size:.78rem; margin:.35rem 0 0; color:var(--sl-muted); }
.sl-pill { display:inline-block; padding:.15rem .45rem; border-radius:7px; font-size:.75rem;
 font-weight:650; color:var(--sl-tone); background:var(--sl-tone-bg); }
.sl-callout { display:flex; gap:.55rem; align-items:flex-start; background:#f1eeff; border:1px solid #e0d9fc;
 border-radius:10px; color:#433583; padding:.65rem .75rem; font-size:.85rem; line-height:1.45; }
.stApp button:focus-visible, .stApp a:focus-visible, .stApp textarea:focus-visible,
.stApp input:focus-visible, .stApp [role="tab"]:focus-visible { outline:2px solid #5a42da; outline-offset:2px; }
[data-testid="stTextArea"] textarea { font-size:.95rem; line-height:1.55; }
"""

RESPONSIVE = """
@media (max-width:760px) {
 .stMainBlockContainer { padding:3.35rem 1rem 1.8rem; }
 .sl-stat { padding:.78rem; }
 .sl-heading h1 { letter-spacing:-.035em; }
}
@media (prefers-reduced-motion:reduce) {
 .stApp *, .stApp *::before, .stApp *::after { animation-duration:.01ms !important; transition-duration:.01ms !important; }
}
"""
