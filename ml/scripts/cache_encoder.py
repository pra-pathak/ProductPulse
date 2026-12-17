"""Explicit, hash-checked download of public model files only."""

import hashlib
import urllib.request

from productpulse_ml.encoder import CACHE, FILES, MODEL, REVISION, valid

CACHE.mkdir(parents=True, exist_ok=True)
for name, expected in FILES.items():
    target = CACHE / name
    if target.exists() and valid(target):
        continue
    remote = ("onnx/" if name.endswith(".onnx") else "") + name
    url = f"https://huggingface.co/{MODEL}/resolve/{REVISION}/{remote}"
    with urllib.request.urlopen(url, timeout=120) as response:
        data = response.read(130_000_000)
    if hashlib.sha256(data).hexdigest() != expected:
        raise ValueError("Model file checksum mismatch")
    temp = target.with_suffix(".part")
    temp.write_bytes(data)
    temp.replace(target)
print("Verified", MODEL, REVISION)
