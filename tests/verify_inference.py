"""Offline smoke checks for the standalone bundle, using authored reviews."""
from concurrent.futures import ThreadPoolExecutor
import hashlib
from math import isclose, isfinite
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory

from sentimentlab.runtime import configure_runtime

configure_runtime()

import torch
from sentimentlab.artifacts import LFS_POINTER, artifact_manifest, require_model_files, weights_for
from sentimentlab.config import APP_ROOT, LABELS, LABELS_TR, MODEL_ROOT
from sentimentlab.evaluation import historical_metrics, per_class_and_matrix
from sentimentlab.inference import InferenceEngine, InferenceError
from sentimentlab.registry import DEFAULT_MODEL, MODELS

REVIEWS = (
    "Ürün çok güzel, paketleme özenliydi. Tekrar alırım!",
    "Ürün kırık geldi ve hiç çalışmıyor. Çok kötü.",
    "Paket dün geldi, kutuda bir kablo vardı.",
    "I İ ı i Ç Ş Ğ Ü Ö 😊",
    "İyi ürün, paketleme güzeldi. " * 130,
)


def verify_model_hashes():
    for name, metadata in artifact_manifest().items():
        path = APP_ROOT / name
        assert path.stat().st_size == metadata["bytes"], f"Wrong file size or LFS pointer: {name}"
        with path.open("rb") as stream:
            assert hashlib.file_digest(stream, "sha256").hexdigest() == metadata["sha256"], name


def verify_prediction(prediction):
    assert LABELS[prediction.class_id] == prediction.predicted_class
    assert len(prediction.probabilities) == len(LABELS_TR) == 3
    assert all(isfinite(p) and 0 <= p <= 1 for p in prediction.probabilities)
    assert isclose(sum(prediction.probabilities), 1, abs_tol=1e-6)
    assert prediction.confidence == max(prediction.probabilities)
    assert prediction.latency_ms > 0


def run():
    verify_model_hashes()
    assert torch.get_num_threads() in (1, 2)
    engine = InferenceEngine()
    assert engine.cached_key is None
    for value in ("", " \t\n", "x" * 20_001, None):
        try:
            engine.predict(DEFAULT_MODEL, value)
        except ValueError:
            continue
        raise AssertionError("Invalid input accepted")
    for key, spec in MODELS.items():
        require_model_files(key)
        first = engine.predict(key, REVIEWS[0])
        warm = [engine.predict(key, text) for text in REVIEWS]
        assert first.loading_ms > 0 and all(row.loading_ms == 0 for row in warm)
        for row in [first, *warm]:
            verify_prediction(row)
        assert warm[-1].truncated and warm[-1].used_token_count == spec.max_length
        assert warm[-1].input_token_count > warm[-1].used_token_count
        assert engine.cached_key == key
    predictions, failures = engine.compare(MODELS, REVIEWS[0])
    assert not failures and list(predictions) == list(MODELS)

    # Simulate requests from two sessions sharing the same bounded engine.
    with ThreadPoolExecutor(max_workers=2) as pool:
        calls = {key: pool.submit(engine.predict, key, REVIEWS[1]) for key in ("simple_rnn", "lstm")}
        for key, future in calls.items():
            prediction = future.result()
            assert prediction.model_name == MODELS[key].name
            verify_prediction(prediction)
    assert engine.cached_key in calls

    with TemporaryDirectory() as temp:
        path = Path(temp) / "best_berturk"
        path.mkdir()
        original = MODEL_ROOT / "best_berturk"
        for config in original.glob("*.json"):
            shutil.copyfile(config, path / config.name)
        artifact = artifact_manifest()[weights_for("berturk")]
        (path / "model.safetensors").write_bytes(
            LFS_POINTER + f'\noid sha256:{artifact["sha256"]}\nsize {artifact["bytes"]}\n'.encode()
        )
        try:
            InferenceEngine(Path(temp)).predict("berturk", REVIEWS[0])
        except InferenceError as exc:
            assert "git lfs pull" in str(exc)
        else:
            raise AssertionError("LFS pointer was treated as weights")

    historical = historical_metrics().set_index("Model")
    assert set(historical.index) == {spec.name for spec in MODELS.values()}
    for key, spec in MODELS.items():
        _, matrix, _ = per_class_and_matrix(key)
        totals = [sum(row) for row in matrix]
        assert totals == [4605, 3963, 5085]
        accuracy = sum(matrix[i][i] for i in range(3)) / sum(totals)
        macro_f1 = sum(2 * matrix[i][i] / (totals[i] + sum(row[i] for row in matrix)) for i in range(3)) / 3
        assert isclose(accuracy, historical.loc[spec.name, "Doğruluk"], abs_tol=1e-12)
        assert isclose(macro_f1, historical.loc[spec.name, "Makro F1"], abs_tol=1e-12)
    print("PASS: 15 artifact digests, six models, switching, concurrency, truncation, LFS errors and historical metrics")


if __name__ == "__main__":
    run()
