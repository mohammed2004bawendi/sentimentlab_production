from pathlib import Path

APP_ROOT = Path(__file__).resolve().parents[1]
MODEL_ROOT = APP_ROOT / "models"
EVALUATION_ROOT = APP_ROOT / "evaluation"
MAX_CHARACTERS = 20_000
LABELS = ("Negative", "Neutral", "Positive")
LABEL_MAP = {label: index for index, label in enumerate(LABELS)}
LABELS_TR = ("Olumsuz", "Nötr", "Olumlu")
DATASET_URL = "https://huggingface.co/datasets/maydogan/Turkish_SentimentAnalysis_TRSAv1"
