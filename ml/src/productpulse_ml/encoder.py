"""Offline inference. Network access exists only in the explicit setup command."""

import hashlib
import os
from functools import lru_cache
from pathlib import Path

import numpy as np
from sklearn.feature_extraction.text import HashingVectorizer
from sklearn.preprocessing import normalize

REVISION = "e8f8c211226b894fcb81acc59f3b34ba3efd5f42"
MODEL = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
FILES = {
    "tokenizer.json": "2c3387be76557bd40970cec13153b3bbf80407865484b209e655e5e4729076b8",
    "model_quint8_avx2.onnx": "98a01d88b7de996cdea58c32ca71208c09968d143798814b2ea09d3439dc334f",
}
CACHE = (
    Path(
        os.environ.get("MODEL_CACHE_DIR", Path.home() / ".cache" / "productpulse")
    ).expanduser()
    / REVISION
)


def valid(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest() == FILES[path.name]


@lru_cache(maxsize=1)
def load_encoder():
    import onnxruntime as ort
    from tokenizers import Tokenizer

    for file in FILES:
        if not valid(CACHE / file):
            raise ValueError("Model checksum mismatch")
    tokenizer = Tokenizer.from_file(str(CACHE / "tokenizer.json"))
    tokenizer.enable_truncation(max_length=128, stride=16)
    tokenizer.enable_padding(pad_id=tokenizer.token_to_id("<pad>"), pad_token="<pad>")
    options = ort.SessionOptions()
    options.intra_op_num_threads = 2
    session = ort.InferenceSession(
        str(CACHE / "model_quint8_avx2.onnx"),
        sess_options=options,
        providers=["CPUExecutionProvider"],
    )
    return tokenizer, session


def lexical_counts(texts):
    return HashingVectorizer(
        n_features=384,
        analyzer="char_wb",
        ngram_range=(3, 5),
        norm=None,
        alternate_sign=False,
        dtype=np.float32,
    ).transform(texts)


def encode(texts, mode):
    if mode == "lexical":
        with np.load(
            Path(__file__).with_name("baseline.npz"), allow_pickle=False
        ) as weights:
            return normalize(
                lexical_counts(texts).multiply(weights["lexical_idf"])
            ).toarray()
    if mode != "minilm":
        raise ValueError("Invalid embedding mode")
    tokenizer, session = load_encoder()
    result = []
    for start in range(0, len(texts), 16):
        records = tokenizer.encode_batch(texts[start : start + 16])
        chunks = [part for record in records for part in [record, *record.overflowing]]
        pooled = []
        for offset in range(0, len(chunks), 16):
            batch = chunks[offset : offset + 16]
            arrays = {
                name: np.array([getattr(c, attr) for c in batch], dtype=np.int64)
                for name, attr in [
                    ("input_ids", "ids"),
                    ("attention_mask", "attention_mask"),
                    ("token_type_ids", "type_ids"),
                ]
            }
            hidden = session.run(
                None, {item.name: arrays[item.name] for item in session.get_inputs()}
            )[0]
            mask = arrays["attention_mask"][:, :, None]
            pooled.extend((hidden * mask).sum(1) / mask.sum(1))
        cursor = 0
        for record in records:
            end = cursor + 1 + len(record.overflowing)
            result.append(np.mean(pooled[cursor:end], axis=0))
            cursor = end
    matrix = np.asarray(result, dtype=np.float32)
    if matrix.shape != (len(texts), 384) or not np.isfinite(matrix).all():
        raise ValueError("Unexpected embedding output")
    return normalize(matrix)
