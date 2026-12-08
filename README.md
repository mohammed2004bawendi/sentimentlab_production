# SentimentLab Research Edition

Türkçe e-ticaret duygu analizi ve derin öğrenme model karşılaştırma platformu. This standalone Streamlit repository contains the six original classifiers and the aggregate evaluation reports used by the research dashboard. TAPT-BERTürk is the default.

The package is prepared for local review. Public redistribution requires the clearances in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) and explicit approval. The release route is [GitHub, Git LFS, and Streamlit Community Cloud](STREAMLIT_DEPLOYMENT.md).

## Local validation on Linux

Use Linux x86-64 with glibc 2.31 or later and CPython 3.13. If you cloned an approved remote and received pointers, run `git lfs pull` first. The prepared local candidate already contains the hydrated files. From the repository root:

```sh
git lfs install --local
git lfs fsck
python3.13 -m venv .venv
. .venv/bin/activate
python -m pip install --require-hashes --only-binary=:all: -r requirements.txt
python -m pip check
python -m tests.verify_git_release
python -m tests.verify_inference
python -m tests.verify_app
python -m streamlit run app.py --server.address 127.0.0.1
```

The full notebook-parity suite remains in the private workspace and uses the private test split. This repository has standalone regression tests with authored example reviews. Optional browser tests use Playwright and a running localhost app. Phase 03 layout evidence lives in the original workspace.

## Repository map

| Path | Contents |
|---|---|
| `app.py`, `.streamlit/` | Entry point, runtime setup, and visual theme |
| `sentimentlab/` | Local model loaders, inference, and six Turkish research pages |
| `models/` | Six LFS weights, original tokenizer and vocabulary files, model configurations, and label mapping |
| `artifact_manifest.json` | Verified SHA-256 and byte counts for all 15 model artifacts |
| `evaluation/` | Frozen aggregate evaluation and model metadata |
| `requirements.in`, `requirements.txt` | Reviewed dependencies and hash-pinned Linux wheel resolution |
| `tests/` | Artifact, Git LFS, offline inference, UI, and optional browser checks |
| `docs/`, `licenses/` | Architectures, design system, validation record, and upstream notices |

See the [local validation record](docs/VALIDATION.md) and the [dataset and BERTürk notices](THIRD_PARTY_NOTICES.md).
