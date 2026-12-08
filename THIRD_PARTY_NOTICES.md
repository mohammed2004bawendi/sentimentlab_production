# Attribution and redistribution review

**Public release is on hold.** The local layout includes the original model exports so their integrity and operation can be reviewed. Keep the repository off GitHub until the project contributors and applicable rightsholders have cleared the planned distribution and the user approves publication.

## TRSAv1

Murat Aydoğan and Veysel Kocaman, *TRSAv1: A new benchmark dataset for classifying user reviews on Turkish e-commerce websites*, Journal of Information Science. DOI [10.1177/01655515221074328](https://doi.org/10.1177/01655515221074328).

The [dataset card](https://huggingface.co/datasets/maydogan/Turkish_SentimentAnalysis_TRSAv1/raw/main/README.md) describes use in text classification and sentiment analysis studies with citation. It provides no explicit license identifier or clear public redistribution terms for the raw text, derived vocabulary, or model exports. The [dataset file listing](https://huggingface.co/datasets/maydogan/Turkish_SentimentAnalysis_TRSAv1/tree/main) has no separate license file. This is an unresolved permission question rather than a finding that public redistribution is prohibited.

The planned release excludes raw reviews, splits and per-review predictions. It contains the classic vocabulary derived from training reviews, the six models trained on TRSAv1, and aggregate metrics and curves. Before release, ask the dataset rightsholder to clarify public GitHub redistribution and public demo use of those particular outputs, including any underlying review-source terms. Keep the citation even if clearance is granted. Confirm permission from the project contributors for the app, model exports, vocabulary and aggregate evaluation artifacts. No blanket project license has been assigned.

## BERTürk

Baseline BERTürk and TAPT-BERTürk were adapted from the MDZ Digital Library team’s Turkish cased BERT at the Bavarian State Library. Its [model card](https://huggingface.co/dbmdz/bert-base-turkish-cased) lists MIT. The original [dbmdz upstream MIT notice](https://github.com/dbmdz/berts/blob/main/LICENSE), which names Open Source at the Bayerische Staatsbibliothek, is included unchanged in [licenses/BERTurk-MIT.txt](licenses/BERTurk-MIT.txt). Retain the notice with the redistributed tokenizer and models. The upstream MIT grant addresses BERTürk and its covered material. Any permissions implicated by the subsequent use of TRSAv1 and the project’s own contributions remain separate.

Hugging Face links here are attribution and documentation references. The app loads weights and tokenizers from the repository.
