"""Explicitly fetch the CPU export of a pinned Sentence Transformers checkpoint."""

import hashlib
from pathlib import Path

import requests

REPO = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
REVISION = "e8f8c211226b894fcb81acc59f3b34ba3efd5f42"
FILES = ("onnx/model_quint8_avx2.onnx", "tokenizer.json")


def download() -> None:
    directory = Path("models/minilm")
    directory.mkdir(parents=True, exist_ok=True)
    meta = requests.get(
        f"https://huggingface.co/api/models/{REPO}/revision/{REVISION}?blobs=true", timeout=30
    )
    meta.raise_for_status()
    info = {item["rfilename"]: item for item in meta.json()["siblings"]}
    for name in FILES:
        target = directory / Path(name).name
        spec = info[name]
        print(f"Downloading {name} ({spec['size']:,} bytes)", flush=True)
        digest = hashlib.sha256()
        partial = target.with_suffix(".part")
        with requests.get(
            f"https://huggingface.co/{REPO}/resolve/{REVISION}/{name}", stream=True, timeout=120
        ) as response:
            response.raise_for_status()
            with partial.open("wb") as output:
                for chunk in response.iter_content(1024**2):
                    output.write(chunk)
                    digest.update(chunk)
        if partial.stat().st_size != spec["size"] or (
            "lfs" in spec and digest.hexdigest() != spec["lfs"]["sha256"]
        ):
            raise ValueError("Invalid model download")
        partial.replace(target)


if __name__ == "__main__":
    download()
