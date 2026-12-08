# Architecture recovery

The four classic definitions in `sentimentlab/classic_models.py` were extracted from cells 3, 5, 7 and 9 of `04_Final_Test_Evaluation.ipynb` using zero-based indices. The definitions agree with training notebook cells 30, 45, 52 and 59. Only the RNN and LSTM return syntax differs, with the training notebook assigning the classifier result to a local variable before returning it.

| Model | Actual forward path | Input limit | Parameters |
|---|---|---:|---:|
| Simple RNN | 128-dimensional embedding → packed one-layer tanh RNN, hidden 128 → last hidden → dropout 0.3 → linear 128 to 3 | 64 | 3,873,667 |
| LSTM | 128-dimensional embedding → packed one-layer LSTM, hidden 128 → last hidden → dropout 0.3 → linear 128 to 3 | 64 | 3,972,739 |
| BiLSTM | 128-dimensional embedding → packed one-layer bidirectional LSTM, hidden 128 per direction → concatenate final directional states → dropout 0.3 → linear 256 to 3 | 64 | 4,105,219 |
| TextCNN | 128-dimensional embedding → Conv1d widths 3, 4 and 5 with 128 filters each → ReLU → temporal max → concatenate → dropout 0.3 → linear 384 to 3 | 64 | 4,038,403 |
| BERTürk | Cased WordPiece → 12 BERT layers with 12 heads, hidden 768 and intermediate 3,072 → pooled CLS → dropout 0.1 → linear 768 to 3 | 96 | 110,619,651 |
| TAPT-BERTürk | Same classification architecture as BERTürk, with weights adapted by MLM and then fine-tuned | 96 | 110,619,651 |

Classic input is the original Turkish lowercase transformation `I → ı` and `İ → i`, followed by Unicode regex `\w+|[^\w\s]`. The original vocabulary has 30,000 frequency-ranked training tokens, PAD 0 and UNK 1. Input keeps the first 64 tokens and pads on the right. Packed recurrent models count non-PAD positions. TextCNN processes the full padded input. The training notebook used Adam with learning rate 0.001, batch size 64, cross-entropy, and five epochs. Validation macro F1 selected the saved weights.

Transformer inputs preserve the original review and cased WordPiece normalization. Both checkpoints use right truncation at 96 tokens including special tokens, with dynamic padding and attention masks. Baseline labels come from its config and TAPT labels from its own mapping file. The classic evaluation notebook derives labels from the pipeline config for each of the four trained networks. The resulting order is Negative, Neutral, Positive.

BERTürk and TAPT fine-tuning used three epochs, learning rate 0.00002, weight decay 0.01, and train/evaluation batch sizes of 16/32. TAPT fine-tuning used 600 warmup steps and evaluated every 1,000 steps. The TAPT adaptation notebook uses 109,218 unlabeled reviews from the training split with a 95/5 inner MLM split and masking probability 0.15. The live TAPT classifier loads the exported sentiment head from `finetuning/best_model`.
