from dataclasses import dataclass
import logging
from threading import Lock
from time import perf_counter

import torch

from .artifacts import UnhydratedArtifactError
from .config import LABELS, MODEL_ROOT
from .loading import load_model
from .preprocessing import encode_text, encode_transformer, pad_truncate_sequence, validate_review
from .registry import MODELS

logger = logging.getLogger(__name__)


class InferenceError(RuntimeError):
    pass


@dataclass(frozen=True)
class Prediction:
    model_name: str
    class_id: int
    predicted_class: str
    probabilities: tuple[float, float, float]
    confidence: float
    latency_ms: float
    loading_ms: float
    input_token_count: int
    used_token_count: int
    truncated: bool


class InferenceEngine:
    """One shared CPU model slot. Serialize access to bound memory across sessions."""

    def __init__(self, root=MODEL_ROOT):
        self.root = root
        self._lock = Lock()
        self._key = None
        self._loaded = None

    @property
    def cached_key(self):
        with self._lock:
            return self._key

    def clear(self):
        with self._lock:
            self._loaded = None
            self._key = None

    def _load(self, key):
        if key == self._key:
            return 0.0
        self._loaded = None
        self._key = None
        start = perf_counter()
        self._loaded = load_model(key, self.root)
        self._key = key
        return (perf_counter() - start) * 1000

    def predict(self, key, text):
        text = validate_review(text)
        if key not in MODELS:
            raise ValueError("Geçerli bir model seçin.")
        spec = MODELS[key]
        with self._lock:
            try:
                loading_ms = self._load(key)
            except UnhydratedArtifactError as exc:
                logger.error("%s", exc)
                raise InferenceError("Model ağırlıkları Git LFS üzerinden alınmamış. Kurulumda git lfs pull çalıştırın.") from exc
            except FileNotFoundError as exc:
                logger.exception("Missing artifacts for %s", key)
                raise InferenceError("Model dosyaları eksik. Kurulumdaki model klasörünü kontrol edin.") from exc
            except Exception as exc:
                logger.exception("Model load failed for %s", key)
                raise InferenceError("Model yüklenemedi. Dosyaları ve çalışma ortamını kontrol edin.") from exc
            try:
                return self._predict(spec, text, loading_ms)
            except Exception as exc:
                logger.exception("Inference failed for %s", key)
                raise InferenceError("Yorum işlenirken model hatası oluştu.") from exc

    def _predict(self, spec, text, loading_ms):
        loaded = self._loaded
        start = perf_counter()
        with torch.inference_mode():
            if spec.classic:
                _, ids = encode_text(text, loaded.tokenizer)
                token_count = len(ids)
                padded = pad_truncate_sequence(ids, spec.max_length, loaded.tokenizer["<PAD>"])
                logits = loaded.model(torch.tensor([padded], dtype=torch.long))
            else:
                inputs, token_count = encode_transformer(loaded.tokenizer, text, spec.max_length)
                logits = loaded.model(**inputs).logits
            if logits.shape != (1, len(LABELS)) or not torch.isfinite(logits).all():
                raise RuntimeError("Invalid logits")
            probabilities = tuple(torch.softmax(logits, dim=-1)[0].tolist())
        index = max(range(len(LABELS)), key=probabilities.__getitem__)
        return Prediction(
            spec.name, index, LABELS[index], probabilities, probabilities[index],
            (perf_counter() - start) * 1000, loading_ms, token_count,
            min(token_count, spec.max_length), token_count > spec.max_length,
        )

    def compare(self, keys, text):
        text = validate_review(text)
        keys = list(dict.fromkeys(keys))
        if not keys or any(key not in MODELS for key in keys):
            raise ValueError("En az bir geçerli model seçin.")
        predictions, failures = {}, {}
        for key in keys:
            try:
                predictions[key] = self.predict(key, text)
            except InferenceError as exc:
                failures[key] = str(exc)
        return predictions, failures
