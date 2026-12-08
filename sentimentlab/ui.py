import streamlit as st

from .components import model_available
from .design import apply_design, icon
from .live_pages import analysis, comparison
from .research_pages import architectures, methodology, overview, performance
from .registry import MODELS

PAGES = {
    "overview": ("Genel Bakış", "overview", overview),
    "analysis": ("Canlı Duygu Analizi", "analysis", analysis),
    "comparison": ("Canlı Model Karşılaştırması", "compare", comparison),
    "performance": ("Model Performansı", "chart", performance),
    "architectures": ("Model Mimarileri", "layers", architectures),
    "methodology": ("Veri Seti ve Metodoloji", "data", methodology),
}


def run():
    st.set_page_config(page_title="SentimentLab · Türkçe Duygu Analizi", layout="wide", initial_sidebar_state="auto")
    active = st.session_state.setdefault("navigation", "overview")
    apply_design(active, {slug: glyph for slug, (_, glyph, _) in PAGES.items()})
    with st.sidebar:
        st.html(f'<div class="sl-wordmark"><span class="sl-logo">{icon("logo")}</span>'
                '<div><strong>SentimentLab</strong><small>Research Edition</small></div></div>'
                '<div class="sl-nav-label">Çalışma alanı</div>')
        for slug, (label, _, _) in PAGES.items():
            st.button(label, key=f"nav_{slug}", type="tertiary", width="stretch",
                      on_click=st.session_state.update, kwargs={"navigation": slug})
        available = sum(map(model_available, MODELS))
        status = "" if available == len(MODELS) else " is-missing"
        st.html(f'<div class="sl-sidebar-status"><strong><i class="sl-dot{status}" aria-hidden="true"></i>'
                f'{available}/{len(MODELS)} model yerelde hazır</strong>'
                '<small>Çıkarım · CPU</small></div>')
    PAGES[active][2]()
