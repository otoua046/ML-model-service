from __future__ import annotations

import os
from typing import List, Any, Dict

import numpy as np
from flask import Flask, request, jsonify
from sentence_transformers import SentenceTransformer

APP_PORT = int(os.getenv("PORT", "5000"))
MODEL_NAME = os.getenv("MODEL_NAME", "sentence-transformers/all-MiniLM-L6-v2")

app = Flask(__name__)

# Load once at startup
model = SentenceTransformer(MODEL_NAME)
EMBED_DIM = int(model.get_sentence_embedding_dimension())


def _bad_request(msg: str):
    return jsonify(error=msg), 400


def _encode(texts: List[str]) -> np.ndarray:
    # normalize_embeddings=True gives unit vectors (cosine similarity becomes dot product)
    return model.encode(
        texts,
        convert_to_numpy=True,
        normalize_embeddings=True,
        show_progress_bar=False,
    )


@app.get("/health")
def health():
    return jsonify(status="ok", model=MODEL_NAME, embedding_dimension=EMBED_DIM)


@app.post("/embed")
def embed():
    data: Dict[str, Any] = request.get_json(silent=True) or {}
    texts = data.get("texts")

    if not isinstance(texts, list) or len(texts) == 0:
        return _bad_request("Request JSON must include a non-empty 'texts' array of strings.")

    if not all(isinstance(t, str) and t.strip() for t in texts):
        return _bad_request("All items in 'texts' must be non-empty strings.")

    vectors = _encode(texts)  # shape: (n, d)
    return jsonify(
        model=MODEL_NAME,
        dimension=EMBED_DIM,
        embeddings=vectors.tolist(),
    )


@app.post("/similarity")
def similarity():
    data: Dict[str, Any] = request.get_json(silent=True) or {}

    text_a = data.get("text_a")
    text_b = data.get("text_b")

    if not (isinstance(text_a, str) and text_a.strip()):
        return _bad_request("Request JSON must include a non-empty 'text_a' string.")
    if not (isinstance(text_b, str) and text_b.strip()):
        return _bad_request("Request JSON must include a non-empty 'text_b' string.")

    vecs = _encode([text_a, text_b])  # normalized unit vectors
    score = float(np.dot(vecs[0], vecs[1]))  # cosine similarity in [-1, 1]

    return jsonify(
        model=MODEL_NAME,
        dimension=EMBED_DIM,
        similarity=score,
        text_a=text_a,
        text_b=text_b,
    )


if __name__ == "__main__":
    # Docker needs 0.0.0.0
    app.run(host="0.0.0.0", port=APP_PORT, debug=True)