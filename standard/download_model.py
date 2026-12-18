"""Fetch the two matching, pinned WD EVA02 Large v3 files without a HF account."""
from pathlib import Path
import hashlib
import sys
import urllib.request

ROOT = Path(__file__).resolve().parent
MODEL = ROOT / "model" / "wd-eva02-large-v3"
BASE = "https://huggingface.co/SmilingWolf/wd-eva02-large-tagger-v3/resolve/b25b82a03f7282e41aa2f257a52c7583b710bd1c/"
HASHES = {
    "model.onnx": "9e768793060c7939b277ccb382783e8670e8a042d29d77aa736be0c8cc898bfc",
    "selected_tags.csv": "298633d94d0031d2081c0893f29c82eab7f0df00b08483ba8f29d1e979441217",
}


def valid(path, name):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest() == HASHES[name]


def prepare():
    MODEL.mkdir(parents=True, exist_ok=True)
    for name in HASHES:
        dest = MODEL / name
        if dest.is_file():
            if not valid(dest, name):
                raise ValueError(f"{name} 校验失败，请移走该文件后重新启动。")
            continue
        part = dest.with_suffix(dest.suffix + ".part")
        print(f"下载 {name} 到 {MODEL}", flush=True)
        with urllib.request.urlopen(BASE + name, timeout=90) as r, part.open("wb") as f:
            size = 0
            while block := r.read(1024 * 1024):
                f.write(block)
                size += len(block)
                print(f"\r已下载 {size / 1048576:.1f} MiB", end="", flush=True)
        print()
        if not valid(part, name):
            raise ValueError(f"{name} 下载不完整，未安装。")
        part.replace(dest)


if __name__ == "__main__":
    try:
        prepare()
        print("模型校验通过")
    except (OSError, ValueError) as err:
        print("模型准备失败：", err, "\n可手动下载到", MODEL)
        sys.exit(1)
