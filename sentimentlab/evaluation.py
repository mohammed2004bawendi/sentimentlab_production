import pandas as pd

from .config import EVALUATION_ROOT as ROOT, LABELS, LABELS_TR
from .loading import read_json
from .registry import MODELS

TAPT_ROOT = ROOT / "berturk_tapt/finetuning/test_results"
CLASSIC_PREFIX = {"simple_rnn": "simple_rnn", "lstm": "lstm", "bilstm": "bilstm", "textcnn": "textcnn", "berturk": "berturk"}
METRIC_COLUMNS = {
    "Test_Accuracy": "Doğruluk", "Macro_F1": "Makro F1",
    "Macro_Precision": "Makro kesinlik", "Macro_Recall": "Makro duyarlılık",
}


def historical_metrics():
    data = pd.read_csv(ROOT / "final_test_model_comparison.csv")
    tapt_summary = read_json(TAPT_ROOT / "test_summary.json")
    macro = pd.read_csv(TAPT_ROOT / "classification_report.csv", index_col=0).loc["macro avg"]
    tapt = {"Model": MODELS["tapt_berturk"].name, "Test_Accuracy": tapt_summary["accuracy"],
            "Macro_F1": tapt_summary["macro_f1"], "Macro_Precision": macro["precision"],
            "Macro_Recall": macro["recall"]}
    data = data[["Model", *METRIC_COLUMNS]].copy()
    data["Model"] = data["Model"].replace({"BERTurk": MODELS["berturk"].name})
    return pd.concat([pd.DataFrame([tapt]), data], ignore_index=True).rename(columns=METRIC_COLUMNS)


def per_class_and_matrix(key):
    if key == "tapt_berturk":
        report = read_json(TAPT_ROOT / "test_summary.json")["class_metrics"]
        rows = [{"Class": label, "Precision": report[label]["precision"],
                 "Recall": report[label]["recall"], "F1": report[label]["f1"],
                 "Support": report[label]["support"]} for label in LABELS]
        data = pd.DataFrame(rows)
        matrix = pd.read_csv(TAPT_ROOT / "confusion_matrix.csv", index_col=0).to_numpy()
        source = "TAPT test_results raporları"
    else:
        data = pd.read_csv(ROOT / f"{CLASSIC_PREFIX[key]}_test_per_class_results.csv")
        evidence = read_json(ROOT / "notebook_confusion_matrices.json")[key]
        matrix = evidence["matrix"]
        source = evidence["source"] + f' · hücre {evidence["cell_index"]} (0 tabanlı)'
    data["Class"] = data["Class"].map(dict(zip(LABELS, LABELS_TR)))
    return data.rename(columns={"Class": "Sınıf", "Precision": "Kesinlik", "Recall": "Duyarlılık", "Support": "Örnek"}), matrix, source


def learning_curves(key):
    if key == "tapt_berturk":
        history = read_json(ROOT / "tapt_training_history.json")
        return pd.DataFrame(history["log_history"]).rename(columns={
            "step": "Adım", "loss": "Eğitim kaybı", "eval_loss": "Doğrulama kaybı",
            "eval_accuracy": "Doğrulama doğruluğu", "eval_macro_f1": "Doğrulama makro F1",
        }), "Adım", history["source"]
    path = ROOT / ("berturk_training_history.csv" if key == "berturk" else "classic_training_history.csv")
    data = pd.read_csv(path)
    if key != "berturk":
        data = data[data["Model"] == MODELS[key].name]
    return data.rename(columns={
        "Epoch": "Dönem", "Train_Loss": "Eğitim kaybı", "Val_Loss": "Doğrulama kaybı",
        "Training_Loss": "Eğitim kaybı", "Validation_Loss": "Doğrulama kaybı",
        "Val_Accuracy": "Doğrulama doğruluğu", "Val_Macro_F1": "Doğrulama makro F1",
        "Train_Accuracy": "Eğitim doğruluğu", "Train_Macro_F1": "Eğitim makro F1",
    }), "Dönem", path.name


def split_distribution():
    splits = read_json(ROOT / "dataset_splits.json")
    split_names = {"train": "Eğitim", "validation": "Doğrulama", "test": "Test"}
    return pd.DataFrame([
        {"Bölüm": split_names[split], "Sınıf": label_tr, "Yorum": counts[label]}
        for split, counts in splits.items() for label, label_tr in zip(LABELS, LABELS_TR)
    ])
