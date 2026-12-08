from html import escape

import streamlit as st

from .charts import class_bars, confusion_heatmap, curves, historical_bars, split_bars
from .components import (
    FAMILY, callout, chart, flow, integer, model_available, model_picker, panel, percentage,
    section, stat_grid, title,
)
from .config import DATASET_URL, EVALUATION_ROOT
from .design import icon
from .evaluation import historical_metrics, learning_curves, per_class_and_matrix, split_distribution
from .loading import read_json
from .registry import DEFAULT_MODEL, MODELS

STRUCTURES = {
    "simple_rnn": (
        ("64 belirteç", "Embedding · 128", "Paketli RNN · 128", "Son gizli durum", "Dropout · %30", "Doğrusal · 3"),
        "Tanh kullanan tek katmanlı, tek yönlü RNN. Kısa diziler için yalın bir başlangıç noktasıdır. "
        "Uzun bağımlılıkları taşımakta zorlanabilir.",
    ),
    "lstm": (
        ("64 belirteç", "Embedding · 128", "Paketli LSTM · 128", "Son gizli durum", "Dropout · %30", "Doğrusal · 3"),
        "Tek yönlü, tek katmanlı LSTM. Giriş, unutma ve çıkış kapıları hücre durumunu yönetir. "
        "Dizi sırasıyla işlendiği için paralelleştirme sınırlıdır.",
    ),
    "bilstm": (
        ("64 belirteç", "Embedding · 128", "İleri ve geri LSTM · 128 + 128",
         "Son durumları birleştir · 256", "Dropout · %30", "Doğrusal · 3"),
        "İki yöndeki son gizli durumlar birleştirilir. Model tüm yorumu iki yönde işler ve tek yönlü LSTM’ye "
        "göre daha fazla özyinelemeli parametre kullanır.",
    ),
    "textcnn": (
        ("64 belirteç", "Embedding · 128", "Conv1d · 3 / 4 / 5 · 128’er filtre",
         "ReLU + global maksimum", "Birleştir · 384", "Dropout · %30", "Doğrusal · 3"),
        "Üç paralel evrişim farklı uzunluklardaki yerel kalıpları yakalar. Global maksimum havuzlama "
        "belirgin özellikleri korur ancak konum bilgisini azaltır.",
    ),
    "berturk": (
        ("WordPiece · 96", "Embedding · 768", "12 BERT katmanı · 12 baş", "[CLS] havuzlama", "Dropout · %10", "Doğrusal · 3"),
        "Büyük/küçük harf ayrımını koruyan Türkçe BERT. Kendine dikkat uzak bağlamı birleştirir. "
        "Klasik ağlardan daha fazla bellek ve işlem gerektirir.",
    ),
    "tapt_berturk": (
        ("WordPiece · 96", "Embedding · 768", "12 BERT katmanı · 12 baş", "[CLS] havuzlama", "Dropout · %10", "Doğrusal · 3"),
        "BERTürk ile aynı sınıflandırma mimarisi. Ağırlıklar önce etiketsiz e-ticaret yorumlarında "
        "maskeli dil modellemesiyle uyarlandı, ardından duygu etiketleriyle ince ayarlandı.",
    ),
}


def overview():
    title("Genel Bakış", "Türkçe e-ticaret yorumlarında duygu analizi. Altı eğitimli modeli canlı deneyin ve "
          "ortak test kümesindeki sonuçlarını karşılaştırın.", "SentimentLab / Araştırma")
    with st.container(horizontal=True, gap="xsmall"):
        st.button("Canlı analize git", type="primary", key="overview_go_analysis",
                  on_click=st.session_state.update, kwargs={"navigation": "analysis"})
        st.button("Modelleri karşılaştır", key="overview_go_comparison",
                  on_click=st.session_state.update, kwargs={"navigation": "comparison"})
    metrics = historical_metrics()
    best = metrics.sort_values(["Makro F1", "Doğruluk"], ascending=False).iloc[0]
    splits = split_distribution()
    ready = sum(map(model_available, MODELS))
    test_count = splits.loc[splits["Bölüm"] == "Test", "Yorum"].sum()
    stat_grid([
        ("Yerelde hazır model", f"{ready}/{len(MODELS)}", "4 klasik ağ · 2 Transformer", "layers"),
        ("Yerel veri kümesi", integer(splits["Yorum"].sum()), f"{integer(test_count)} test yorumu", "data"),
        ("En iyi test doğruluğu", percentage(best["Doğruluk"]), best["Model"], "target"),
        ("En iyi test makro F1", percentage(best["Makro F1"]), "Üç sınıf eşit ağırlıklı", "chart"),
    ])
    grid = st.grid(3, min_column_width=270, gap="small")
    with grid.cell(column_span=2), panel("overview_chart"):
        section("Tarihsel model performansı", "Ayrılmış test kümesinde doğruluk ve makro F1.", "chart")
        chart(historical_bars(metrics), "overview_metrics")
    with grid.cell(), panel("overview_insights"):
        st.html(f'<div class="sl-spotlight"><span class="sl-icon-badge">{icon("trophy")}</span>'
                '<div class="sl-kicker">En yüksek test skoru</div>'
                f'<h2>{escape(best["Model"])}</h2><div class="sl-spotlight-score">{percentage(best["Makro F1"])}</div>'
                '<p>Makro F1 · Test kümesi</p></div>')
        per_class, _, _ = per_class_and_matrix(DEFAULT_MODEL)
        neutral = float(per_class.loc[per_class["Sınıf"] == "Nötr", "F1"].iloc[0])
        section("Deney bulgusu", f"Nötr sınıfın TAPT F1 skoru {percentage(neutral)}. "
                "Üç duygu sınıfı içinde en düşük F1 bu sınıfta.", "info")
    with panel("overview_pipeline"):
        section("TRSAv1 ve araştırma akışı", "Türkçe ürün yorumları, üç duygu sınıfı ve katmanlı veri ayrımı.", "data")
        flow(["TRSAv1 yorumları", "Eğitim / doğrulama / test", "Model eğitimi", "Ayrı test kümesi", "Canlı çıkarım"])
        st.button("Veri ve yöntemi incele", key="overview_go_method",
                  on_click=st.session_state.update, kwargs={"navigation": "methodology"})


def performance():
    title("Model Performansı", "Ayrılmış test kümesindeki tarihsel sonuçlar ve kaydedilmiş eğitim eğrileri.", "Analitik")
    data = historical_metrics()
    by_model = data.set_index("Model")
    best = by_model.loc[MODELS[DEFAULT_MODEL].name]
    delta = (best - by_model.loc["BERTürk"]) * 100
    stat_grid([
        ("TAPT test doğruluğu", percentage(best["Doğruluk"]), "13.653 yorum", "target"),
        ("TAPT test makro F1", percentage(best["Makro F1"]), "Üç sınıf", "chart"),
        ("Doğruluk farkı", f"+{delta['Doğruluk']:.3f}".replace(".", ","), "BERTürk’e göre yüzde puan", "compare"),
        ("Makro F1 farkı", f"+{delta['Makro F1']:.3f}".replace(".", ","), "BERTürk’e göre yüzde puan", "compare"),
    ])
    with panel("test_overview"):
        section("Modellerin test sonuçları", "Grafikler sıfırdan başlar. Makro ortalamada sınıfların ağırlıkları eşittir.", "chart")
        chart(historical_bars(data), "performance_metrics")
        formats = {col: st.column_config.NumberColumn(format="percent") for col in data.columns if col != "Model"}
        st.dataframe(data, hide_index=True, width="stretch", column_config=formats, alt="Altı modelin tarihsel test ölçümleri")
    key = st.selectbox("Ayrıntıları gösterilecek model", list(MODELS),
                       format_func=lambda value: MODELS[value].name, key="performance_model")
    per_class, matrix, source = per_class_and_matrix(key)
    details = st.grid(2, min_column_width=345)
    with details, panel("per_class"):
        section("Sınıf bazında test", "Kesinlik, duyarlılık, F1 ve örnek sayısı.", "target")
        formats = {col: st.column_config.NumberColumn(format="percent") for col in ("Kesinlik", "Duyarlılık", "F1")}
        st.dataframe(per_class, hide_index=True, width="stretch", column_config=formats,
                     alt="Sınıf bazında kesinlik, duyarlılık, F1 ve örnek sayısı")
    with details, panel("confusion"):
        section("Karışıklık matrisi", "Satırlar gerçek etiketi, sütunlar model tahminini gösterir.", "overview")
        chart(confusion_heatmap(matrix), "test_matrix")
        st.caption(f"Kaynak · {source}")
    history, step, history_source = learning_curves(key)
    training = st.grid(2, min_column_width=345)
    with training, panel("loss"):
        section("Eğitim ve doğrulama kaybı", f"Kaydedilmiş noktalar · {step.lower()} bazında", "chart")
        chart(curves(history, step, ["Eğitim kaybı", "Doğrulama kaybı"], "Kayıp"), "loss_history")
    with training, panel("scores"):
        section("Eğitim ve doğrulama skorları", "Arşivdeki doğruluk ve makro F1 ölçümleri.", "chart")
        chart(curves(history, step, ["Eğitim doğruluğu", "Eğitim makro F1",
                                     "Doğrulama doğruluğu", "Doğrulama makro F1"], "Skor"), "score_history")
    st.caption(f"Eğri kaynağı · {history_source}")
    callout("Bu sayfadaki ölçümler tarihsel deneylerden gelir. Canlı tahmindeki güven tek bir yorumla ilgilidir.")


def architectures():
    title("Model Mimarileri", "Altı sınıflandırıcının girişten çıkışa katmanlarını ve eğitim ayarlarını inceleyin.", "Araştırma")
    key = model_picker("architecture", historical_metrics())
    metadata = EVALUATION_ROOT / "live_verification.json"
    measured = read_json(metadata)["models"] if metadata.is_file() else {}
    spec = MODELS[key]
    steps, description = STRUCTURES[key]
    with panel("architecture_diagram"):
        section(spec.name, FAMILY[key], "network")
        flow(steps)
        st.write(description)
    stat_grid([
        ("Dizi sınırı", spec.max_length, "Belirteç", "hash"),
        ("Embedding", 128 if spec.classic else 768, "Vektör boyutu", "layers"),
        ("Parametre", integer(measured[key]["parameter_count"]) if key in measured else "Ölçüm yok",
         "Yüklenen modelden hesaplandı", "network"),
    ])
    with panel("architecture_training"):
        section("Doğrulanmış eğitim ayarları", "Kaynak · özgün eğitim ve değerlendirme defterleri.", "chart")
        if spec.classic:
            st.markdown("**Optimizasyon.** Adam, öğrenme hızı 0,001, çapraz entropi, 64 örneklik mini grup, 5 dönem.")
            st.write("Ağırlık seçiminde doğrulama makro F1 kullanıldı. Döngülü modeller dolgu belirteçlerini "
                     "paketleme sırasında dışarıda bırakır. TextCNN 64 konumu evrişim ve havuzlamadan geçirir.")
        else:
            st.markdown("**Kodlayıcı.** 12 katman, 12 dikkat başı, 768 gizli boyut, 3072 ara boyut, GELU.")
            st.markdown("**İnce ayar.** 3 dönem, 0,00002 öğrenme hızı, 0,01 ağırlık çürümesi. "
                        "Eğitim mini grubu 16, değerlendirme mini grubu 32. "
                        + ("TAPT ince ayarında 600 ısınma adımı kullanıldı." if key == DEFAULT_MODEL
                           else "BERTürk her dönem sonunda değerlendirildi."))
            callout("BERTürk ve TAPT-BERTürk aynı katman yapısına sahiptir. TAPT, ince ayar öncesi alan uyarlaması ekler.")


def methodology():
    title("Veri Seti ve Metodoloji", "Veri bölümleri, model hazırlığı ve deneyin sınırları.", "Araştırma")
    st.link_button("Hugging Face üzerinde TRSAv1", DATASET_URL)
    data = split_distribution()
    totals = data.groupby("Bölüm")["Yorum"].sum()
    stat_grid([
        ("Yerel yorum", integer(totals.sum()), "Üç duygu sınıfı", "data"),
        ("Eğitim", integer(totals["Eğitim"]), "Yaklaşık %80", "layers"),
        ("Doğrulama", integer(totals["Doğrulama"]), "Yaklaşık %10", "target"),
        ("Test", integer(totals["Test"]), "Yaklaşık %10", "chart"),
    ])
    charts = st.grid(2, min_column_width=340)
    with charts, panel("class_distribution"):
        section("Duygu dağılımı", "Yerel bölümlerin toplamı.", "chart")
        chart(class_bars(data), "dataset_classes")
    with charts, panel("split_distribution"):
        section("Veri bölümleri", "Her bölümde sınıf bazında yorum sayısı.", "data")
        chart(split_bars(data), "dataset_splits")
    with panel("dataset_preparation"):
        section("Veri hazırlama", "Keşif, katmanlı ayrım ve modele özgü belirteçleme.", "layers")
        flow(["Hazır temiz CSV", "EDA ve etiket örneklemesi", "Katmanlı veri ayrımı", "Modele özgü belirteçleme"])
        st.write("EDA defteri eksik değerleri, tekrarları, uzunlukları ve harf içermeyen örnekleri inceler. "
                 "Sınıf başına en fazla 100 kayıt manuel etiket incelemesi için örneklenmiştir. "
                 "Katmanlı ayrımın tohumu 42’dir. Yerel bölümler arasında aynı yorum metni veya kimlik bulunmadı.")
        st.markdown("**Klasik ağlar.** En sık 30.000 eğitim belirteci ve iki özel simge kullanılır. Türkçe I/İ dönüşümü ve "
                    "Unicode düzenli ifadesi sözcükleri ve noktalama işaretlerini ayırır. Bilinmeyen belirteç 1, dolgu 0 "
                    "kimliğini alır. Dizi sağdan kesilir veya doldurulur ve 64 konum içerir.")
        st.markdown("**Transformer modelleri.** Büyük/küçük harfi koruyan 32.000 girdili WordPiece. Özel belirteçler "
                    "dahil sınır 96’dır. Mini gruplarda dinamik sağ dolgu uygulanır.")
    with panel("dataset_tapt"):
        section("TAPT ve sınıflandırma", "Etiketsiz görev uyarlaması ardından etiketli ince ayar.", "network")
        flow(["Etiketsiz eğitim yorumları", "%15 maskeleme olasılığı", "MLM görev uyarlaması", "Üç sınıflı ince ayar"])
        st.write("TAPT yalnızca eğitim bölümündeki 109.218 yorumu kullanır. 103.757 yorum MLM uyarlamasına, "
                 "5.461 yorum MLM değerlendirmesine ayrılır. Etiketli ince ayarın en iyi ağırlıkları "
                 "doğrulama makro F1 ile seçilir.")
    with panel("dataset_evaluation"):
        section("Eğitimden teste", "Model seçimi ve değerlendirme farklı veri bölümlerinde yapılır.", "target")
        flow(["Ağırlıkları eğit", "Doğrulamada model seç", "Ayrılmış testte ölç", "Yeni yorumda çıkarım"])
        st.write("Testte doğruluk, makro kesinlik, makro duyarlılık, makro F1 ve sınıf bazlı sonuçlar hesaplanır. "
                 "Canlı uygulama kaydedilen ağırlıkları yükler ve üç sınıf olasılığı üretir.")
        callout("Kaynak defterleri hazırlanmış temiz CSV dosyalarını okur. Ham veriye uygulanan tüm filtreler, "
                "etiket düzeltmeleri ve kaynak veri revizyonu belgelenmemiştir.")
