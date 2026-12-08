import re

from .config import MAX_CHARACTERS


def validate_review(text):
    if not isinstance(text, str) or not text.strip():
        raise ValueError("Analiz için bir yorum yazın.")
    if len(text) > MAX_CHARACTERS:
        raise ValueError(f"Yorum en fazla {MAX_CHARACTERS:,} karakter olabilir.")
    return text


def turkish_lower(text):
    return str(text).replace("I", "ı").replace("İ", "i").lower()


def tokenize(text):
    return re.findall(r"\w+|[^\w\s]", turkish_lower(text), flags=re.UNICODE)


def encode_text(text, word2idx):
    tokens = tokenize(text)
    return tokens, [word2idx.get(token, word2idx["<UNK>"]) for token in tokens]


def pad_truncate_sequence(token_ids, max_len, pad_id):
    return token_ids[:max_len] + [pad_id] * max(0, max_len - len(token_ids))


def encode_transformer(tokenizer, text, max_length):
    # Count special tokens exactly as the BERTürk length analysis notebook does.
    original_ids = tokenizer(text, truncation=False, padding=False, verbose=False)["input_ids"]
    model_inputs = tokenizer(text, truncation=True, max_length=max_length, padding=True, return_tensors="pt")
    return model_inputs, len(original_ids)
