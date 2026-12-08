"""Set serving limits before loading the user interface or an inference model."""
from functools import lru_cache
import os


@lru_cache(maxsize=1)
def configure_runtime():
    try:
        threads = max(1, min(2, int(os.environ.get("SENTIMENTLAB_CPU_THREADS", "1"))))
    except ValueError:
        threads = 1

    for name in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
        os.environ[name] = str(threads)
    os.environ["HF_HUB_OFFLINE"] = "1"
    os.environ["TRANSFORMERS_OFFLINE"] = "1"
    os.environ["HF_HUB_DISABLE_TELEMETRY"] = "1"
    os.environ["TOKENIZERS_PARALLELISM"] = "false"

    import torch

    torch.set_num_threads(threads)
    if torch.get_num_interop_threads() != 1:
        try:
            torch.set_num_interop_threads(1)
        except RuntimeError:
            # PyTorch can freeze this process-wide setting after other work starts.
            pass
