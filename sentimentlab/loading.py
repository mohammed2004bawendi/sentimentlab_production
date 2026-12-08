import json
from dataclasses import dataclass
from pathlib import Path

import torch

from .artifacts import require_model_files
from .classic_models import BiLSTMClassifier, LSTMClassifier, SimpleRNN, TextCNNClassifier
from .config import LABEL_MAP, MODEL_ROOT
from .registry import MODELS


@dataclass
class LoadedModel:
    model: torch.nn.Module
    tokenizer: object
    parameter_count: int
    weight_bytes: int


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def load_model(key, root=MODEL_ROOT):
    require_model_files(key, root)
    spec = MODELS[key]
    path = Path(root) / spec.path
    if spec.classic:
        config = read_json(path.parent / "pipeline_config.json")
        vocabulary = read_json(path.parent / "word2idx.json")
        if (config["label_map"] != LABEL_MAP or config["max_len"] != spec.max_length
                or len(vocabulary) != config["vocab_size"] or config["vocab_size"] != 30_002
                or set(vocabulary.values()) != set(range(config["vocab_size"]))
                or vocabulary["<PAD>"] != 0 or vocabulary["<UNK>"] != 1):
            raise ValueError("Klasik model yapılandırması doğrulanamadı.")
        constructors = {"simple_rnn": SimpleRNN, "lstm": LSTMClassifier, "bilstm": BiLSTMClassifier}
        if key == "textcnn":
            model = TextCNNClassifier(config["vocab_size"], 128, 128, [3, 4, 5], 3, 0)
        else:
            model = constructors[key](config["vocab_size"], 128, 128, 3, 0)
        state = torch.load(path, weights_only=True, map_location="cpu")
        model.load_state_dict(state, strict=True)
        tokenizer, weights = vocabulary, path
    else:
        from transformers import AutoModelForSequenceClassification, AutoTokenizer

        config = read_json(path / "config.json")
        mapping = read_json(path / "label_mapping.json") if key == "tapt_berturk" else config["label2id"]
        expected_id2label = {str(index): label for label, index in LABEL_MAP.items()}
        if (mapping != LABEL_MAP or config["architectures"] != ["BertForSequenceClassification"]
                or config["max_position_embeddings"] < spec.max_length
                or (key == "berturk" and config["id2label"] != expected_id2label)):
            raise ValueError("Transformer model yapılandırması doğrulanamadı.")
        tokenizer_config = read_json(path / "tokenizer_config.json")
        tokenizer_json = read_json(path / "tokenizer.json")
        if (tokenizer_config.get("do_lower_case") is not False
                or tokenizer_json["truncation"]["max_length"] != spec.max_length
                or tokenizer_json["truncation"]["direction"] != "Right"):
            raise ValueError("Transformer belirteçleyici ayarları doğrulanamadı.")
        weights = path / "model.safetensors"
        size = weights.stat().st_size
        if size <= 0:
            raise ValueError("Ağırlık dosyası boş.")
        tokenizer = AutoTokenizer.from_pretrained(path, local_files_only=True, trust_remote_code=False)
        model, info = AutoModelForSequenceClassification.from_pretrained(
            path, local_files_only=True, trust_remote_code=False, use_safetensors=True,
            output_loading_info=True,
        )
        if any(info.get(name) for name in ("missing_keys", "unexpected_keys", "mismatched_keys", "error_msgs")):
            raise ValueError(f"Ağırlık anahtarları modelle uyuşmuyor: {info}")
        if (model.classifier.weight.shape != (3, config["hidden_size"])
                or len(tokenizer) != config["vocab_size"] or tokenizer.pad_token_id != 0):
            raise ValueError("Model başlığı veya sözlük yapılandırmayla uyuşmuyor.")
        model.config.label2id = mapping.copy()
        model.config.id2label = {index: label for label, index in mapping.items()}
    model.eval()
    return LoadedModel(model, tokenizer, sum(p.numel() for p in model.parameters()), weights.stat().st_size)
