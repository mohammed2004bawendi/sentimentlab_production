from dataclasses import dataclass


@dataclass(frozen=True)
class ModelSpec:
    name: str
    path: str
    max_length: int

    @property
    def classic(self):
        return self.path.endswith(".pt")


MODELS = {
    "tapt_berturk": ModelSpec("TAPT-BERTürk", "berturk_tapt/finetuning/best_model", 96),
    "berturk": ModelSpec("BERTürk", "best_berturk", 96),
    "simple_rnn": ModelSpec("Simple RNN", "classic/best_simple_rnn.pt", 64),
    "lstm": ModelSpec("LSTM", "classic/best_lstm.pt", 64),
    "bilstm": ModelSpec("BiLSTM", "classic/best_bilstm.pt", 64),
    "textcnn": ModelSpec("TextCNN", "classic/best_textcnn.pt", 64),
}
DEFAULT_MODEL = "tapt_berturk"
