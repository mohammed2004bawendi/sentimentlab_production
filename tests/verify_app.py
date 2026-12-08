"""Exercise the six pages and live flows using Streamlit AppTest."""
import os

os.environ["HF_HUB_OFFLINE"] = "1"
os.environ["TRANSFORMERS_OFFLINE"] = "1"

from streamlit.testing.v1 import AppTest

from sentimentlab.config import APP_ROOT
from sentimentlab.registry import DEFAULT_MODEL, MODELS
from sentimentlab.ui import PAGES


def clean(app):
    assert len(app.exception) == 0, list(app.exception)
    return app


def click(app, label):
    return next(widget for widget in app.button if widget.label == label).click().run()


def button_key(app, key):
    return clean(app.button(key=key).click().run())


def run():
    app = clean(AppTest.from_file(str(APP_ROOT / "app.py"), default_timeout=90).run())
    assert [b.key for b in app.sidebar.button] == [f"nav_{key}" for key in PAGES]
    for page, (label, _, _) in PAGES.items():
        button_key(app, f"nav_{page}")
        assert app.session_state["navigation"] == page
        assert any(f"<h1>{label}</h1>" in element.proto.body for element in app.get("html"))
    button_key(app, "nav_overview")
    button_key(app, "overview_go_analysis")
    assert app.session_state["analysis_model"] == DEFAULT_MODEL
    assert len([b for b in app.button if b.key and b.key.startswith("pick_analysis_")]) == 6
    clean(click(app, "Analiz Et"))
    assert len(app.error) == 1 and "yorum yazın" in app.error[0].value
    clean(click(app, "Olumlu örnek"))
    assert app.text_area(key="analysis_review").value
    clean(click(app, "Analiz Et"))
    assert len(app.error) == 0
    assert app.session_state["analysis_result"][2].model_name == MODELS[DEFAULT_MODEL].name
    assert sum(element.proto.body.count("<progress") for element in app.get("html")) == 3
    button_key(app, "pick_analysis_simple_rnn")
    assert not any("<progress" in element.proto.body for element in app.get("html"))
    clean(click(app, "Analiz Et"))
    assert app.session_state["analysis_result"][2].model_name == MODELS["simple_rnn"].name
    long_review = "İyi! " * 300
    clean(app.text_area(key="analysis_review").set_value(long_review).run())
    clean(click(app, "Analiz Et"))
    assert len(app.warning) == 1

    button_key(app, "nav_comparison")
    clean(click(app, "Altı modeli seç"))
    assert set(app.session_state["compare_models"]) == set(MODELS)
    clean(click(app, "Nötr örnek"))
    clean(click(app, "Karşılaştır"))
    assert not app.error and len(app.dataframe[0].value) == 6
    clean(app.toggle[0].set_value(True).run())
    assert len(app.get("plotly_chart")) == 2
    button_key(app, "compare_clear")
    button_key(app, "pick_compare_bilstm")
    button_key(app, "pick_compare_textcnn")
    clean(click(app, "Karşılaştır"))
    assert not app.error and len(app.dataframe[0].value) == 2
    button_key(app, "compare_clear")
    clean(click(app, "Karşılaştır"))
    assert len(app.error) == 1

    button_key(app, "nav_performance")
    for key in MODELS:
        clean(app.selectbox(key="performance_model").set_value(key).run())
        assert len(app.dataframe) == 2 and len(app.get("plotly_chart")) == 4
    button_key(app, "nav_architectures")
    for key in MODELS:
        button_key(app, f"pick_architecture_{key}")
        assert app.session_state["architecture_model"] == key
        assert sum(element.proto.body.count('class="sl-stat"') for element in app.get("html")) == 3
    print("PASS: six pages, six-model comparison, subset, model switch, examples, truncation and validation")


if __name__ == "__main__":
    run()
