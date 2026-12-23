"""Local inference for the quantized multilingual MiniLM Sentence Transformer."""

import os
from functools import lru_cache
from pathlib import Path

import numpy as np


@lru_cache(maxsize=1)
def _model():
    folder = Path(os.getenv("CAREERMATCH_MODEL", "models/minilm"))
    try:
        import onnxruntime as ort
        from tokenizers import Tokenizer

        tokenizer = Tokenizer.from_file(str(folder / "tokenizer.json"))
        tokenizer.enable_truncation(max_length=128)
        tokenizer.enable_padding(pad_id=tokenizer.token_to_id("<pad>"), pad_token="<pad>")
        options = ort.SessionOptions()
        options.intra_op_num_threads = 1
        options.inter_op_num_threads = 1
        options.enable_cpu_mem_arena = False
        session = ort.InferenceSession(
            str(folder / "model_quint8_avx2.onnx"), options, providers=["CPUExecutionProvider"]
        )
        return tokenizer, session
    except Exception as exc:
        raise RuntimeError(
            "Install the semantic extra and run scripts/download_model.py first."
        ) from exc


def embed(documents: list[list[str]]) -> np.ndarray:
    tokenizer, session = _model()
    result = []
    for doc in documents:
        # One sequence per call bounds activation memory and avoids batch-dependent quantization.
        chunks = [doc[i : i + 12] for i in range(0, len(doc), 12)] or [[]]
        pooled = []
        for chunk in chunks:
            encoded = tokenizer.encode(", ".join(chunk))
            inputs = {
                "input_ids": [encoded.ids],
                "attention_mask": [encoded.attention_mask],
                "token_type_ids": [encoded.type_ids],
            }
            features = {
                item.name: np.asarray(inputs[item.name], dtype=np.int64)
                for item in session.get_inputs()
            }
            tokens = session.run(None, features)[0][0]
            pooled.append(np.average(tokens, axis=0, weights=encoded.attention_mask))
        result.append(np.mean(pooled, axis=0))
    return np.stack(result)
