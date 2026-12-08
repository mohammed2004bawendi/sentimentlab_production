import pandas as pd
import streamlit as st

from .charts import latency_chart, probability_bars
from .components import (
    callout, chart, empty_state, integer, model_picker, panel, percentage, probabilities,
    section, sentiment_pill, sentiment_style, stat_grid, title,
)
from .config import LABELS_TR, MAX_CHARACTERS
from .evaluation import historical_metrics
from .inference import InferenceEngine, InferenceError
from .registry import MODELS

EXAMPLES = {
    "Olumlu örnek": "Ürün beklediğimden kaliteli çıktı. Paketleme özenliydi, çok memnun kaldım!",
    "Nötr örnek": "Ürün iki gün sonra geldi. Kutuda bir adaptör ve kullanım kılavuzu vardı.",
    "Olumsuz örnek": "Ürün kırık geldi, üstelik ilanda gösterilen parçalar kutuda yoktu.",
}


@st.cache_resource(max_entries=1)
def get_engine():
    return InferenceEngine()


def review_input(key):
    text = st.text_area("Ürün yorumu", key=key, height=150, max_chars=MAX_CHARACTERS,
                        placeholder="Örneğin: Ürün zamanında geldi, ancak paket ezilmişti.")
    st.caption(f"{integer(len(text))} / {integer(MAX_CHARACTERS)} karakter")
    with st.container(horizontal=True, gap="xsmall"):
        for label, example in EXAMPLES.items():
            st.button(label, key=f"{key}_{label}", on_click=st.session_state.update, kwargs={key: example})
    return text


def analysis():
    title("Canlı Duygu Analizi", "Bir ürün yorumu için üç duygu sınıfının olasılığını inceleyin.", "Canlı deney")
    section("Model seçin", "Kartlardaki doğruluk değerleri ayrılmış test kümesine aittir.", "layers")
    key = model_picker("analysis", historical_metrics())
    workspace = st.grid(2, min_column_width=345, vertical_alignment="top", gap="small")
    with workspace, panel("analysis_editor"):
        section("Yorum editörü", "Kendi yorumunuzu yazın veya bir örnek seçin.", "analysis")
        text = review_input("analysis_review")
        if st.button("Analiz Et", type="primary", width="stretch"):
            st.session_state.pop("analysis_result", None)
            try:
                with st.spinner(f"{MODELS[key].name} yorumunuzu analiz ediyor…", show_time=True):
                    st.session_state.analysis_result = (key, text, get_engine().predict(key, text))
            except (ValueError, InferenceError) as exc:
                st.error(str(exc))
    with workspace, panel("analysis_result"):
        section("Tahmin sonucu", MODELS[key].name, "target")
        result = st.session_state.get("analysis_result")
        if not result or result[:2] != (key, text):
            empty_state("Analize hazır", "Yorumu gönderdiğinizde tahmin ve sınıf olasılıkları burada görünür.")
            return
        prediction = result[2]
        label = LABELS_TR[prediction.class_id]
        st.html(f'<div class="sl-result" role="status" style="{sentiment_style(label)}"><span>Tahmin edilen duygu</span>'
                f'<strong>{label}</strong></div>')
        stat_grid([
            ("Model güveni", percentage(prediction.confidence), "En yüksek olasılık", "target"),
            ("Çıkarım (ms)", f"{prediction.latency_ms:.1f}".replace(".", ","), "Yükleme hariç", "clock"),
            ("Belirteç", f"{prediction.used_token_count}/{prediction.input_token_count}", "Kullanılan / toplam", "hash"),
        ], min_width=140)
        section("Sınıf olasılıkları")
        probabilities(prediction.probabilities)
        if prediction.truncated:
            st.warning(f"Yorum kısaltıldı. Model ilk {prediction.used_token_count} belirteci kullandı.")
        st.caption("Güven, en yüksek softmax olasılığıdır ve tahminin doğru olacağını garanti etmez.")
        with st.expander("Çıkarım ayrıntıları"):
            source = "Önbellek" if prediction.loading_ms == 0 else f"{prediction.loading_ms:.1f} ms"
            st.write(f"**Model yükleme:** {source}")
            st.write(f"**Kısaltma:** {'Uygulandı' if prediction.truncated else 'Gerekmedi'}")


def comparison():
    title("Canlı Model Karşılaştırması", "Aynı yorumu seçtiğiniz modellerde çalıştırın ve kararlarını karşılaştırın.", "Canlı deney")
    section("Deneye katılacak modeller", "Model kartına basarak seçimi değiştirin.", "compare")
    with st.container(horizontal=True, gap="xsmall"):
        st.button("Altı modeli seç", key="compare_all", on_click=st.session_state.update,
                  kwargs={"compare_models": list(MODELS)})
        st.button("Seçimi temizle", key="compare_clear", on_click=st.session_state.update,
                  kwargs={"compare_models": []})
    keys = model_picker("compare", historical_metrics(), multiple=True)
    st.caption(f"{len(keys)} / {len(MODELS)} model seçili")
    with panel("comparison_editor"):
        section("Ortak yorum", "Her seçili model bu metni kendi belirteçleyicisiyle işler.", "analysis")
        text = review_input("compare_review")
        if st.button("Karşılaştır", type="primary"):
            st.session_state.pop("comparison_result", None)
            try:
                with st.spinner("Seçili modeller sırayla çalışıyor…", show_time=True):
                    predictions, failures = get_engine().compare(keys, text)
                st.session_state.comparison_result = (tuple(keys), text, predictions, failures)
            except ValueError as exc:
                st.error(str(exc))
    result = st.session_state.get("comparison_result")
    if not result or result[:2] != (tuple(keys), text):
        empty_state("Karşılaştırmaya hazır", "Yorumu çalıştırdığınızda modellerin tahminleri ve süreleri burada karşılaştırılır.")
        return
    predictions, failures = result[2:]
    for key, message in failures.items():
        st.error(f"{MODELS[key].name} · {message}")
    values = list(predictions.values())
    if not values:
        return

    classes = {p.class_id for p in values}
    if len(values) > 1:
        agreement = "aynı sınıfı seçti" if len(classes) == 1 else f"{len(classes)} farklı sınıf seçti"
        callout(f"Başarılı {len(values)} model {agreement}.", "check")
    metrics = historical_metrics().set_index("Model")["Doğruluk"]
    fastest = min(values, key=lambda p: p.latency_ms)
    strongest = max(values, key=lambda p: metrics.loc[p.model_name])
    stat_grid([
        ("Başarılı tahmin", f"{len(values)}/{len(keys)}", "Seçili modeller", "check"),
        ("Bu deneyde en hızlı", fastest.model_name, f"{fastest.latency_ms:.2f} ms çıkarım", "bolt"),
        ("En yüksek test doğruluğu", strongest.model_name, percentage(metrics.loc[strongest.model_name]), "target"),
    ], min_width=190)

    with st.grid(3, min_column_width=185, gap="xsmall"):
        for p in values:
            st.html(f'<div class="sl-mini-result"><strong>{p.model_name}</strong> '
                    f'{sentiment_pill(LABELS_TR[p.class_id])}<p>{percentage(p.confidence)} güven · {p.latency_ms:.2f} ms</p></div>')

    records = [{
        "Model": p.model_name, "Tahmin": LABELS_TR[p.class_id],
        **{label: prob * 100 for label, prob in zip(LABELS_TR, p.probabilities)},
        "Güven": p.confidence * 100, "Çıkarım (ms)": p.latency_ms,
        "Yükleme (ms)": p.loading_ms, "Belirteç": f"{p.used_token_count}/{p.input_token_count}",
        "Kısaltıldı": "Evet" if p.truncated else "Hayır",
    } for p in values]
    data = pd.DataFrame(records)
    with panel("compare_table"):
        section("Sonuç tablosu", "Sıralamak için sütun başlıklarını kullanın.", "overview")
        formats = {label: st.column_config.NumberColumn(format="%.2f%%") for label in (*LABELS_TR, "Güven")}
        formats.update({column: st.column_config.NumberColumn(format="%.2f") for column in ("Çıkarım (ms)", "Yükleme (ms)")})
        st.dataframe(data, hide_index=True, width="stretch", column_config=formats,
                     alt="Modellerin tahmin, olasılık, süre ve belirteç sonuçları")
    graphs = st.grid(2, min_column_width=360, gap="small")
    with graphs, panel("compare_probabilities"):
        section("Sınıf olasılıkları", "Her satırın toplamı %100.", "chart")
        chart(probability_bars(values), "compare_probabilities")
    with graphs, panel("compare_latency"):
        section("Çıkarım süresi", "Model yükleme süresi tabloda ayrı gösterilir.", "clock")
        logarithmic = st.toggle("Logaritmik ölçek", help="Çok farklı süreleri aynı eksende karşılaştırır.")
        chart(latency_chart(data, logarithmic), "compare_latency")
