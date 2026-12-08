from html import escape

import streamlit as st

from .charts import CONFIG
from .artifacts import model_available
from .config import LABELS_TR
from .design import SENTIMENT_COLORS, SENTIMENT_SURFACES, icon
from .registry import DEFAULT_MODEL, MODELS

FAMILY = {
    "tapt_berturk": "Transformer · TAPT", "berturk": "Transformer",
    "simple_rnn": "Döngülü ağ", "lstm": "Kapılı döngülü ağ",
    "bilstm": "Çift yönlü döngülü ağ", "textcnn": "Evrişimli ağ",
}


def title(name, description, category):
    st.html(f'<header class="sl-heading"><div class="sl-kicker">{escape(category)}</div>'
            f'<h1>{escape(name)}</h1><p>{escape(description)}</p></header>')


def section(name, description="", glyph=None):
    st.html(f'<div class="sl-section">{icon(glyph) if glyph else ""}<div><h2>{escape(name)}</h2>'
            + (f"<p>{escape(description)}</p>" if description else "") + "</div></div>")


def panel(key):
    return st.container(border=True, key=f"panel_{key}", gap="small")


def stat(label, value, detail, glyph):
    st.html(f'<div class="sl-stat"><span class="sl-icon-badge">{icon(glyph)}</span>'
            f'<div class="sl-stat-label">{escape(label)}</div><div class="sl-stat-value">{escape(str(value))}</div>'
            f'<div class="sl-stat-detail">{escape(detail)}</div></div>')


def stat_grid(items, min_width=150):
    with st.grid(len(items), min_column_width=min_width, gap="small"):
        for item in items:
            stat(*item)


def chart(figure, key):
    st.plotly_chart(figure, width="stretch", theme=None, config=CONFIG, key=key)


def flow(steps):
    nodes = [
        f'<li><span class="sl-node">{escape(step)}</span>{icon("arrow") if index < len(steps)-1 else ""}</li>'
        for index, step in enumerate(steps)
    ]
    st.html('<ol class="sl-flow" aria-label="İşlem sırası">' + "".join(nodes) + "</ol>")


def percentage(value):
    return f"%{value * 100:.2f}".replace(".", ",")


def integer(value):
    return f"{value:,}".replace(",", ".")


def callout(message, glyph="info"):
    st.html(f'<div class="sl-callout">{icon(glyph)}<span>{escape(message)}</span></div>')


def empty_state(headline, message):
    st.html(f'<div class="sl-empty"><div><span class="sl-icon-badge">{icon("analysis")}</span>'
            f'<strong>{escape(headline)}</strong><p>{escape(message)}</p></div></div>')


def model_picker(group, metrics, *, multiple=False):
    state_key = f"{group}_models" if multiple else f"{group}_model"
    st.session_state.setdefault(state_key, [DEFAULT_MODEL, "berturk"] if multiple else DEFAULT_MODEL)
    selected = st.session_state[state_key]
    active = set(selected) if multiple else {selected}
    accuracy = metrics.set_index("Model")["Doğruluk"]

    def pick(key):
        if multiple:
            keys = set(st.session_state[state_key])
            keys.symmetric_difference_update({key})
            st.session_state[state_key] = [name for name in MODELS if name in keys]
        else:
            st.session_state[state_key] = key

    with st.grid(3, min_column_width=154, gap="xsmall"):
        for key, spec in MODELS.items():
            ready = model_available(key)
            with st.container(border=True, key=f"modelcard_{group}_{key}", gap="xxsmall"):
                st.button(spec.name, key=f"pick_{group}_{key}", on_click=pick, args=(key,),
                          type="primary" if key in active else "secondary", width="stretch",
                          help=f"{FAMILY[key]} · Test doğruluğu {percentage(accuracy.loc[spec.name])}. "
                               + ("Model seçili." if key in active else "Modeli seçin."))
                selected_text = " · Seçili" if key in active else ""
                available_text = "Yerelde hazır" if ready else "Dosya eksik"
                style = "" if ready else " is-missing"
                st.html(f'<div class="sl-model-meta"><span>{escape(FAMILY[key])}</span>'
                        f'<strong title="Tarihsel test doğruluğu">{percentage(accuracy.loc[spec.name])} doğruluk</strong></div>'
                        f'<div class="sl-model-state{style}"><i class="sl-dot{style}" aria-hidden="true"></i>'
                        f'{available_text}{selected_text}</div>')
    return selected


def sentiment_style(label):
    return f'--sl-tone:{SENTIMENT_COLORS[label]};--sl-tone-bg:{SENTIMENT_SURFACES[label]}'


def sentiment_pill(label):
    return f'<span class="sl-pill" style="{sentiment_style(label)}">{escape(label)}</span>'


def probabilities(values):
    rows = []
    for label, value in zip(LABELS_TR, values):
        rows.append(f'<div class="sl-prob" style="{sentiment_style(label)}"><span>{label}</span>'
                    f'<strong>{percentage(value)}</strong><progress max="1" value="{value:.8f}" '
                    f'aria-label="{label} olasılığı"></progress></div>')
    st.html("".join(rows))
