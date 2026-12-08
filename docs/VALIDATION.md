# Local release validation

The candidate was checked in a fresh local clone on Windows using CPython 3.13.2. Git LFS smudging was skipped initially. All six files appeared as pointers, then a local `git lfs pull` hydrated them and `git lfs fsck` passed. This exercised checkout and hydration from a local repository. GitHub LFS permissions and Community Cloud checkout still need verification on the approved remote.

| Check | Evidence |
|---|---|
| Artifact integrity | SHA-256 and byte sizes matched the original manifest for all 15 model files. All six staged weight pointers declared the correct SHA-256 and size. |
| Repository scope | Tracked blobs passed the ordinary Git size limit, local path, excluded-file, and common credential-pattern checks. The largest ordinary blob is the 754,623-byte tokenizer JSON. |
| Original scientific regression | Four classic confusion matrices reproduced over 13,653 test reviews. Both transformers passed 37-sample parity, and TAPT matched 37/37 saved labels. The original data and test outputs stayed in the private workspace. |
| Portable regression | All six models loaded locally and returned valid three-class probabilities. Switching, concurrent requests through the shared engine, invalid input, long input, and unhydrated Git LFS handling passed. All historical confusion matrices reproduced the stored accuracy and macro F1 by calculation from counts. |
| Startup and dependencies | Streamlit started in the hydrated clone. Its local health endpoint returned HTTP 200 and `pip check` passed in the Windows environment. |
| UI and browser regression | AppTest passed all six pages. Headless Chrome passed the six pages at 1440, 1024, and 390 px, including genuine single-model and all-six comparisons. |
| Linux dependency resolution | uv resolved 70 hash-pinned packages for CPython 3.13 on x86-64 with Debian 11 compatible wheel tags using binary-only, hash-checking mode. The lock selects the official CPU-only PyTorch 2.11.0 wheel. |

The evaluation reports preserve the original scientific values. The production validation summary replaces an obsolete Colab path with its checkpoint name. Runtime model metadata retains measured parameter counts and weight sizes. Sample IDs and detailed local profiling data remain in the development workspace.

The Windows server recorded a 744.8 MiB peak process working set during the browser run. This measurement covers the local test and does not establish the Cloud memory budget.

Community Cloud and the Linux interpreter/runtime were not exercised. The existing WSL installation had no general-purpose Linux distribution available for this check. The hosted LFS checkout, installed Linux dependency behavior, RAM headroom, and concurrent-user throughput are launch acceptance items.
