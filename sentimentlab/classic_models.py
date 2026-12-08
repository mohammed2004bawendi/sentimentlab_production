"""Original model definitions from 04_Final_Test_Evaluation, cells 3, 5, 7, 9 (zero-based)."""

import torch
from torch import nn


class SimpleRNN(nn.Module):
    def __init__(self, vocab_size, embedding_dim, hidden_dim, num_classes, padding_idx):
        super().__init__()

        self.embedding = nn.Embedding(
            vocab_size,
            embedding_dim,
            padding_idx=padding_idx
        )

        self.rnn = nn.RNN(
            input_size=embedding_dim,
            hidden_size=hidden_dim,
            batch_first=True
        )

        self.dropout = nn.Dropout(0.3)
        self.fc = nn.Linear(hidden_dim, num_classes)

    def forward(self, x):
        lengths = (x != 0).sum(dim=1).cpu()

        embedded = self.embedding(x)

        packed = nn.utils.rnn.pack_padded_sequence(
            embedded,
            lengths,
            batch_first=True,
            enforce_sorted=False
        )

        _, hidden = self.rnn(packed)

        hidden = hidden[-1]
        hidden = self.dropout(hidden)

        return self.fc(hidden)


class LSTMClassifier(nn.Module):
    def __init__(
        self,
        vocab_size,
        embedding_dim,
        hidden_dim,
        num_classes,
        padding_idx
    ):
        super().__init__()

        self.embedding = nn.Embedding(
            vocab_size,
            embedding_dim,
            padding_idx=padding_idx
        )

        self.lstm = nn.LSTM(
            input_size=embedding_dim,
            hidden_size=hidden_dim,
            batch_first=True
        )

        self.dropout = nn.Dropout(0.3)
        self.fc = nn.Linear(hidden_dim, num_classes)

    def forward(self, x):
        lengths = (x != 0).sum(dim=1).cpu()

        embedded = self.embedding(x)

        packed = nn.utils.rnn.pack_padded_sequence(
            embedded,
            lengths,
            batch_first=True,
            enforce_sorted=False
        )

        _, (hidden, cell) = self.lstm(packed)

        hidden = hidden[-1]
        hidden = self.dropout(hidden)

        return self.fc(hidden)


class BiLSTMClassifier(nn.Module):
    def __init__(
        self,
        vocab_size,
        embedding_dim,
        hidden_dim,
        num_classes,
        padding_idx
    ):
        super().__init__()

        self.embedding = nn.Embedding(
            vocab_size,
            embedding_dim,
            padding_idx=padding_idx
        )

        self.bilstm = nn.LSTM(
            input_size=embedding_dim,
            hidden_size=hidden_dim,
            batch_first=True,
            bidirectional=True
        )

        self.dropout = nn.Dropout(0.3)

        self.fc = nn.Linear(
            hidden_dim * 2,
            num_classes
        )

    def forward(self, x):
        lengths = (x != 0).sum(dim=1).cpu()

        embedded = self.embedding(x)

        packed = nn.utils.rnn.pack_padded_sequence(
            embedded,
            lengths,
            batch_first=True,
            enforce_sorted=False
        )

        _, (hidden, cell) = self.bilstm(packed)

        forward_hidden = hidden[-2]
        backward_hidden = hidden[-1]

        hidden_combined = torch.cat(
            (forward_hidden, backward_hidden),
            dim=1
        )

        hidden_combined = self.dropout(hidden_combined)

        output = self.fc(hidden_combined)

        return output


class TextCNNClassifier(nn.Module):
    def __init__(
        self,
        vocab_size,
        embedding_dim,
        num_filters,
        filter_sizes,
        num_classes,
        padding_idx
    ):
        super().__init__()

        self.embedding = nn.Embedding(
            vocab_size,
            embedding_dim,
            padding_idx=padding_idx
        )

        self.convs = nn.ModuleList([
            nn.Conv1d(
                in_channels=embedding_dim,
                out_channels=num_filters,
                kernel_size=filter_size
            )
            for filter_size in filter_sizes
        ])

        self.dropout = nn.Dropout(0.3)

        self.fc = nn.Linear(
            num_filters * len(filter_sizes),
            num_classes
        )

    def forward(self, x):
        embedded = self.embedding(x)

        embedded = embedded.permute(0, 2, 1)

        conv_outputs = []

        for conv in self.convs:
            feature_map = torch.relu(conv(embedded))
            pooled = torch.max(feature_map, dim=2).values
            conv_outputs.append(pooled)

        combined = torch.cat(conv_outputs, dim=1)

        combined = self.dropout(combined)

        output = self.fc(combined)

        return output
