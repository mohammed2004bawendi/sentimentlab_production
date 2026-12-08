"""Check the files required to hydrate each Git LFS-backed model."""
import json
from functools import lru_cache
from pathlib import Path

from .config import APP_ROOT, MODEL_ROOT
from .registry import MODELS

LFS_POINTER = b"version https://git-lfs.github.com/spec/v1"


class UnhydratedArtifactError(RuntimeError):
    pass


@lru_cache(maxsize=1)
def artifact_manifest():
    return json.loads((APP_ROOT / "artifact_manifest.json").read_text(encoding="utf-8"))


def weights_for(key):
    spec = MODELS[key]
    path = spec.path if spec.classic else f"{spec.path}/model.safetensors"
    return f"models/{path}"


def require_model_files(key, root=MODEL_ROOT):
    root = Path(root)
    relative_weight = weights_for(key)
    model_dir = Path(relative_weight).parent.as_posix() + "/"
    for name, metadata in artifact_manifest().items():
        if not name.startswith(model_dir) or (name.endswith(".pt") and name != relative_weight):
            continue
        path = root / Path(name).relative_to("models")
        size = path.stat().st_size
        if size == metadata["bytes"]:
            continue
        if name == relative_weight and size < 1024 and path.read_bytes().startswith(LFS_POINTER):
            raise UnhydratedArtifactError(f"Git LFS pointer without model data: {name}")
        raise ValueError(f"Artifact size does not match the release manifest: {name}")


def model_available(key):
    try:
        require_model_files(key)
    except (OSError, ValueError, UnhydratedArtifactError):
        return False
    return True
