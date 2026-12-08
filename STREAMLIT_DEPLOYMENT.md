# Streamlit Community Cloud deployment

**Publication gate.** Complete the [redistribution review](THIRD_PARTY_NOTICES.md) and obtain explicit approval before any push, even to a private remote, or any Community Cloud deployment. The local repository can be tested before publication.

## Review the candidate locally

Run from the standalone repository root:

```sh
git status --short
git lfs version
git lfs install --local
git lfs ls-files -l
git lfs fsck
python -m tests.verify_git_release
```

Six weight files use Git LFS, including both `model.safetensors` files and four classic `.pt` files. `git lfs ls-files` shows an asterisk for hydrated worktree files. A pointer-only checkout needs `git lfs pull` after the remote exists. The manifest carries the original SHA-256 digest and size for each model artifact. GitHub blocks ordinary Git files larger than 100 MiB. [GitHub large-file limits](https://docs.github.com/en/repositories/working-with-files/managing-large-files/about-large-files-on-github)

## Configure a free GitHub account

GitHub Free includes 10 GiB of LFS storage and 10 GiB of monthly LFS bandwidth. This bundle uses about **0.884 GiB** in LFS storage and per complete uncached weight download. Ten GiB covers **11 complete downloads** in isolation. Cached fetches may transfer less. Public clones and uncached cloud checkouts count against the repository owner’s quota, and changed weight revisions can add new stored objects. In **Settings → Billing and licensing → Budgets and alerts**, confirm the Git LFS overage budget is **$0** with usage stopped at the limit if the account has a payment method. Without one, GitHub blocks over-quota usage. Check shared account usage and quota alerts before a demo. [Git LFS billing](https://docs.github.com/en/billing/concepts/product-billing/git-lfs) · [Budget settings](https://docs.github.com/en/billing/how-tos/set-up-budgets)

## Create the GitHub repository after clearance

1. In GitHub, create an empty repository named `sentimentlab-research-edition` under the approved account. Select **Public** for the planned public source release. Leave GitHub’s README, .gitignore, and license initialization unchecked because local history already exists and license notices are tracked separately.
2. Sign in through your existing Git credential provider. Use the HTTPS or SSH URL shown by GitHub.
3. In the local candidate, confirm the prepared commit. If you edited it after review, stage and commit only reviewed changes, then rerun both artifact and LFS checks.

```sh
git switch main
git status --short
# Run these two commands only if there are approved local changes to commit.
git add -- .gitattributes .gitignore app.py .streamlit sentimentlab models evaluation artifact_manifest.json requirements.in requirements.txt tests docs licenses README.md THIRD_PARTY_NOTICES.md STREAMLIT_DEPLOYMENT.md
git commit -m "Prepare reviewed SentimentLab release"
# Verify before attaching or writing to a remote.
git lfs fsck
python -m tests.verify_git_release
git remote add origin https://github.com/YOUR-ACCOUNT/sentimentlab-research-edition.git
git push -u origin main
```

Git LFS’s pre-push hook transfers the six objects. Keep the hook enabled. On GitHub, verify `main` exists and the two large files are reported as LFS objects. Run a clean clone and `git lfs pull` if you need to verify remote availability. Budget for that transfer. [GitHub Git LFS setup](https://docs.github.com/en/repositories/working-with-files/managing-large-files/configuring-git-large-file-storage)

## Deploy using Community Cloud

1. Sign in to [Streamlit Community Cloud](https://share.streamlit.io/) with GitHub and grant access to the approved repository.
2. Choose **Create app → Yup, I have an app**. Select repository **YOUR-ACCOUNT/sentimentlab-research-edition**, branch **main**, and main file **app.py**.
3. Open **Advanced settings** and select **Python 3.13**. Leave secrets blank. The application sets offline mode itself and needs no tokens to read the hydrated repository. Choose a free `streamlit.app` subdomain and deploy.
4. Inspect platform logs for a successful build, the expected Python version, and CPU-only PyTorch. The hash-pinned `requirements.txt` targets CPython 3.13 on Debian-compatible Linux x86-64. It selects the official CPU-only PyTorch 2.11.0 wheel through a direct artifact URL.

Community Cloud documents Git LFS checkout support and supports Python versions still receiving security updates, including 3.13. Local verification used Windows. The Linux wheel lock passed targeted dependency resolution, while Linux execution and the hosted checkout and runtime remain to be verified during the authorized launch. [Deploy an app](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy) · [LFS and file layout](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/file-organization) · [Linux environment](https://docs.streamlit.io/deploy/streamlit-community-cloud/status)

## Verify the launch

- Open **Genel Bakış** and confirm **6/6 model yerelde hazır**. A pointer-only weight fails the availability check and produces an explicit Git LFS error if selected.
- In **Canlı Duygu Analizi**, enter `Ürün güzel, hızlı geldi.` and run TAPT-BERTürk. Switch to a classic model and run it again. Check the three labeled probabilities. Check whitespace validation and submit a long review to confirm truncation.
- In **Canlı Model Karşılaştırması**, select all six, run the same review and confirm six rows. Check model-specific errors and the logarithmic latency control.
- Open historical performance and compare against the frozen test reports. Expected TAPT test accuracy is 88.0026% and macro F1 is 87.5017%.
- Verify a second session works while inference is running in the first. Expected behavior is queued CPU access with independent session results.

## Resources, updates, and recovery

- The previous Windows benchmark peaked at about 920 MiB process working set. Both transformer files are about 422 MiB each. The production app keeps one model per process, discards its reference before loading another, and serializes prediction calls across sessions. Models load only on first use or switching. CPU intra-op threads default to 1 and are capped at 2. A process may retain allocator or library memory after a switch. Hosted RAM, cold-start latency, and concurrency limits still need measurement.
- Community Cloud lists approximate resources, including up to 2 CPU cores and 2.7 GB RAM, with lower allocations possible. If the app exceeds limits, inspect logs, verify that no second worker or model cache is active, and retry a single-session demo. Educational resource increases may be available on a case-by-case basis. [App limits and management](https://docs.streamlit.io/deploy/streamlit-community-cloud/manage-your-app) · [Resource troubleshooting](https://docs.streamlit.io/knowledge-base/deploy/resource-limits)
- For missing weights, check the remote branch and LFS quota first. Confirm `git lfs ls-files -l`, `git lfs fsck`, and `python -m tests.verify_git_release` on a hydrated local clone. If Community Cloud fetched pointers, check its logs and retry after fixing LFS access. Runtime downloads of replacement models are outside this deployment.
- Push approved updates to `main` after rerunning local checks. Community Cloud tracks the branch and rebuilds when dependencies change. For a stuck or sleeping app, use the app’s **Manage app → Reboot app** control or its workspace management menu and retest the six-model flow.
- An installed Python version change requires deleting and recreating the Cloud app. Record the URL and configuration first and obtain approval before deleting any existing app. [Python version changes](https://docs.streamlit.io/deploy/streamlit-community-cloud/manage-your-app/upgrade-python)

## Refresh the Linux lock deliberately

```sh
uv pip compile requirements.in --python-version 3.13 --python-platform x86_64-manylinux_2_31 --only-binary :all: --generate-hashes --no-header --no-annotate --output-file requirements.txt
uv pip install --dry-run --require-hashes --only-binary :all: --python-version 3.13 --python-platform x86_64-manylinux_2_31 --target /tmp/sentimentlab-wheel-check -r requirements.txt
```

Review the lock diff and run inference and UI regressions before pushing dependency changes.
