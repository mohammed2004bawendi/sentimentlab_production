"""Review tracked blobs, LFS pointers, and local artifact contents without network access."""
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import subprocess

ROOT = Path(__file__).resolve().parents[1]
MAX_GITHUB_BLOB = 100 * 2**20
DENIED_NAMES = {
    "train.csv", "validation.csv", "test.csv", "test_predictions.csv", "training_args.bin",
    "optimizer.pt", "scheduler.pt", "scaler.pt", "rng_state.pth", "trainer_state.json",
    "secrets.toml", "dockerfile",
}
DENIED_PARTS = {"checkpoints", "berturk_checkpoints", "best_mlm_model", "__pycache__", ".venv", "audit"}
SECRET = re.compile(
    rb"-----BEGIN (?:[A-Z]+ )*PRIVATE KEY-----|gh[pousr]_[a-zA-Z0-9]{25,}|"
    rb"github_pat_[A-Za-z0-9_]{25,}|hf_[A-Za-z0-9]{30,}|(?:AKIA|ASIA)[A-Z0-9]{16}|"
    rb"(?:api[_-]?key|password|secret[_-]?key|access[_-]?token)\s*[:=]\s*['\"][^'\"\r\n]{12,}['\"]",
    re.IGNORECASE,
)
LOCAL_PATH = re.compile(rb"(?:[a-z]:[\\/](?:Users|Program Files)|/(?:home/[^/\s]+|content/drive/))", re.IGNORECASE)


def git(*args, input=None):
    return subprocess.check_output(["git", *args], cwd=ROOT, input=input)


def run():
    manifest = json.loads((ROOT / "artifact_manifest.json").read_text(encoding="utf-8"))
    index = {}
    for row in git("ls-files", "--stage", "-z").split(b"\0"):
        if row:
            meta, name = row.split(b"\t", 1)
            mode, oid, stage = meta.decode().split()
            assert mode in {"100644", "100755"} and stage == "0", name
            index[name.decode("utf-8")] = oid
    assert set(manifest) <= set(index)

    tracked_weights = {name for name in manifest if name.endswith((".pt", ".safetensors"))}
    assert len(tracked_weights) == 6
    lfs_bytes, total, largest_blob = 0, 0, 0
    for name, oid in index.items():
        path = PurePosixPath(name)
        assert path.name.lower() not in DENIED_NAMES and not (set(path.parts) & DENIED_PARTS), name
        assert path.suffix.lower() not in {".zip", ".ipynb", ".pyc", ".pem", ".key", ".pfx", ".p12"}, name
        assert not path.name.startswith(".env"), name
        blob_size = int(git("cat-file", "-s", oid))
        assert blob_size < MAX_GITHUB_BLOB, name
        largest_blob = max(largest_blob, blob_size)
        data = git("cat-file", "-p", oid)
        if name in tracked_weights:
            entry = manifest[name]
            assert data == (
                f'version https://git-lfs.github.com/spec/v1\n'
                f'oid sha256:{entry["sha256"]}\nsize {entry["bytes"]}\n'
            ).encode(), name
            assert git("check-attr", "filter", "--", name).decode().strip().endswith(": filter: lfs")
            lfs_bytes += entry["bytes"]
            total += entry["bytes"]
        else:
            assert not data.startswith(b"version https://git-lfs.github.com/spec/v1"), name
            assert not SECRET.search(data) and not LOCAL_PATH.search(data), f"Review potential secret or local path in {name}"
            total += len(data)

    for name, entry in manifest.items():
        path = ROOT / name
        with path.open("rb") as stream:
            assert path.stat().st_size == entry["bytes"], name
            assert hashlib.file_digest(stream, "sha256").hexdigest() == entry["sha256"], name

    history_ids = [line.split(b" ", 1)[0] for line in git("rev-list", "--objects", "--all").splitlines()]
    if history_ids:
        history = git("cat-file", "--batch-check=%(objecttype) %(objectsize)", input=b"\n".join(history_ids) + b"\n")
        for line in history.splitlines():
            kind, length = line.split()
            if kind == b"blob":
                assert int(length) < MAX_GITHUB_BLOB
    print(json.dumps({
        "tracked_files": len(index), "verified_models": len(tracked_weights),
        "hydrated_bytes": total, "lfs_bytes": lfs_bytes, "largest_regular_blob": largest_blob,
        "ordinary_git_and_lfs_scan": "passed",
    }))


if __name__ == "__main__":
    run()
