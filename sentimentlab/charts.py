import plotly.express as px
import plotly.graph_objects as go
import pandas as pd

from .config import LABELS_TR
from .design import BORDER, FONT, INDIGO, INDIGO_SOFT, INK, MUTED, SENTIMENT_COLORS

CONFIG = {"displayModeBar": False, "scrollZoom": False, "responsive": True}


def finish(figure, height=320):
    figure.update_layout(
        height=height, margin=dict(l=8, r=10, t=40, b=14), font=dict(color=INK, family=FONT, size=12),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        legend=dict(orientation="h", x=0, y=1.02, yanchor="bottom", title_text="", font=dict(size=11)),
        hoverlabel=dict(bgcolor="#ffffff", font=dict(color=INK, family=FONT), bordercolor=BORDER),
    )
    figure.update_xaxes(color=MUTED, gridcolor=BORDER, zerolinecolor=BORDER, automargin=True, fixedrange=True)
    figure.update_yaxes(color=MUTED, gridcolor=BORDER, zerolinecolor=BORDER, automargin=True, fixedrange=True)
    return figure


def historical_bars(data):
    figure = px.bar(data, y="Model", x=["Doğruluk", "Makro F1"], barmode="group",
                    orientation="h", color_discrete_sequence=[INDIGO, INDIGO_SOFT],
                    labels={"value": "Test skoru"})
    figure.update_traces(hovertemplate="%{y}<br>%{x:.4%}")
    figure.update_yaxes(autorange="reversed", title=None)
    figure.update_xaxes(tickformat=".0%", range=[0, 1])
    return finish(figure, 325)


def probability_bars(predictions):
    records = [{"Model": p.model_name, "Duygu": label, "Olasılık": probability}
               for p in predictions for label, probability in zip(LABELS_TR, p.probabilities)]
    figure = px.bar(pd.DataFrame(records), y="Model", x="Olasılık", color="Duygu",
                    orientation="h", barmode="stack", color_discrete_map=SENTIMENT_COLORS,
                    hover_data={"Olasılık": ":.2%"})
    figure.update_yaxes(autorange="reversed", title=None)
    figure.update_xaxes(tickformat=".0%", range=[0, 1])
    return finish(figure, max(185, 52 * len(predictions) + 90))


def latency_chart(data, logarithmic=False):
    if logarithmic:
        # Position on a log axis is meaningful. Bar lengths from an arbitrary log baseline are not.
        figure = px.scatter(data, y="Model", x="Çıkarım (ms)", log_x=True,
                            color_discrete_sequence=[INDIGO])
        figure.update_traces(marker=dict(size=12))
    else:
        figure = px.bar(data, y="Model", x="Çıkarım (ms)", orientation="h",
                        color_discrete_sequence=[INDIGO])
        figure.update_xaxes(rangemode="tozero")
    figure.update_traces(hovertemplate="%{y}<br>%{x:.2f} ms<extra></extra>")
    figure.update_yaxes(autorange="reversed", title=None)
    figure.update_xaxes(title="Çıkarım (ms) · log ölçek" if logarithmic else "Çıkarım (ms)")
    return finish(figure, max(200, 35 * len(data) + 90))


def confusion_heatmap(matrix):
    matrix = [list(row) for row in matrix]
    maximum = max(max(row) for row in matrix)
    figure = go.Figure(go.Heatmap(z=matrix, x=LABELS_TR, y=LABELS_TR, showscale=False,
                                  colorscale=[[0, "#f1edff"], [.55, "#afa0ee"], [1, INDIGO]],
                                  hovertemplate="Gerçek %{y}<br>Tahmin %{x}<br>%{z} yorum<extra></extra>"))
    for y, row in enumerate(matrix):
        for x, value in enumerate(row):
            figure.add_annotation(x=LABELS_TR[x], y=LABELS_TR[y], text=f"{value:,}".replace(",", "."),
                                  showarrow=False, font=dict(color="#ffffff" if value > .72 * maximum else INK))
    figure.update_xaxes(title="Tahmin edilen sınıf", side="bottom")
    figure.update_yaxes(title="Gerçek sınıf", autorange="reversed")
    return finish(figure, 272)


def curves(data, step, columns, unit):
    figure = go.Figure()
    for index, column in enumerate(columns):
        if column in data:
            subset = data[[step, column]].dropna()
            figure.add_scatter(x=subset[step], y=subset[column], name=column,
                               mode="lines+markers", line=dict(color=[INDIGO, "#8873d3", "#11735e", "#88601a"][index]),
                               hovertemplate=f"%{{x}} · %{{y:{'.3%' if unit == 'Skor' else '.4f'}}}")
    figure.update_xaxes(title=step)
    figure.update_yaxes(title=unit, tickformat=".0%" if unit == "Skor" else None)
    return finish(figure, 270)


def split_bars(data):
    figure = px.bar(data, x="Yorum", y="Bölüm", color="Sınıf", barmode="stack",
                    orientation="h", color_discrete_map=SENTIMENT_COLORS)
    figure.update_yaxes(autorange="reversed", title=None)
    figure.update_traces(hovertemplate="%{y}<br>%{x:,} yorum")
    return finish(figure, 235)


def class_bars(data):
    counts = data.groupby("Sınıf", sort=False, as_index=False)["Yorum"].sum()
    figure = px.bar(counts, x="Sınıf", y="Yorum", color="Sınıf", color_discrete_map=SENTIMENT_COLORS)
    figure.update_layout(showlegend=False)
    figure.update_xaxes(title=None)
    figure.update_traces(hovertemplate="%{x}<br>%{y:,} yorum<extra></extra>")
    return finish(figure, 235)
