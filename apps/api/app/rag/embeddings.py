import hashlib
import math
import re

import httpx
import numpy as np

from app.ai.language import expand_cross_lingual_query
from app.core.config import get_settings


def _local_multilingual_embed(text: str, dim: int = 384) -> list[float]:
    """
    Deterministic cross-lingual 384-dim unit embedding combining:
    - Cross-lingual concept expansion (Marathi/Hindi/transliterated -> English anchors)
    - Signed feature hashing over word unigrams, word bigrams, and character 3-4-grams.
    Produces zero-dependency L2-normalized vectors compatible with pgvector cosine similarity.
    """
    expanded = expand_cross_lingual_query(text).lower()
    vec = np.zeros(dim, dtype=np.float32)

    words = re.findall(r"[\w\u0900-\u097f]+", expanded)
    features: list[tuple[str, float]] = []

    for w in words:
        features.append((f"w:{w}", 1.5))
        if len(w) >= 3:
            padded = f"#{w}#"
            for i in range(len(padded) - 2):
                features.append((f"c3:{padded[i:i+3]}", 0.6))
    for i in range(len(words) - 1):
        features.append((f"bg:{words[i]}_{words[i+1]}", 1.2))

    for feat, weight in features:
        digest = hashlib.blake2b(feat.encode("utf-8"), digest_size=8).digest()
        val = int.from_bytes(digest, "little")
        bucket = val % dim
        sign = 1.0 if ((val >> 8) & 1) == 0 else -1.0
        vec[bucket] += sign * weight

    norm = float(np.linalg.norm(vec))
    if norm > 1e-9:
        vec /= norm
    else:
        vec[0] = 1.0
    return [round(float(x), 6) for x in vec.tolist()]


def _openai_embed(texts: list[str], dim: int) -> list[list[float]]:
    settings = get_settings()
    with httpx.Client(timeout=20.0) as client:
        resp = client.post(
            "https://api.openai.com/v1/embeddings",
            headers={"Authorization": f"Bearer {settings.openai_api_key}"},
            json={
                "model": settings.openai_embedding_model,
                "input": texts,
                "dimensions": dim,
            },
        )
        resp.raise_for_status()
        data = resp.json()["data"]
        return [item["embedding"] for item in sorted(data, key=lambda x: x["index"])]


def _gemini_embed(texts: list[str], dim: int) -> list[list[float]]:
    settings = get_settings()
    model_name = settings.gemini_embedding_model
    vectors: list[list[float]] = []
    with httpx.Client(timeout=25.0) as client:
        for i in range(0, len(texts), 50):
            batch = texts[i : i + 50]
            resp = client.post(
                f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:batchEmbedContents",
                headers={"x-goog-api-key": settings.gemini_api_key},
                json={
                    "requests": [
                        {
                            "model": f"models/{model_name}",
                            "content": {"parts": [{"text": t}]},
                            "outputDimensionality": dim,
                        }
                        for t in batch
                    ]
                },
            )
            resp.raise_for_status()
            for item in resp.json()["embeddings"]:
                vectors.append(item["values"])
    return vectors


def generate_embeddings(
    texts: list[str],
    *,
    provider_override: str | None = None,
) -> list[list[float]]:
    if not texts:
        return []
    settings = get_settings()
    dim = settings.embedding_dim
    provider = (provider_override or settings.ai_provider).lower()

    if provider == "gemini" or (provider == "auto" and settings.gemini_api_key):
        if settings.gemini_api_key:
            try:
                return _gemini_embed(texts, dim)
            except Exception:
                pass
    if provider == "openai" or (provider == "auto" and settings.openai_api_key):
        if settings.openai_api_key:
            try:
                return _openai_embed(texts, dim)
            except Exception:
                pass

    return [_local_multilingual_embed(t, dim) for t in texts]


def cosine_similarity(a: list[float], b: list[float]) -> float:
    if not a or not b or len(a) != len(b):
        return 0.0
    dot = sum(x * y for x, y in zip(a, b))
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(y * y for y in b))
    if na <= 1e-9 or nb <= 1e-9:
        return 0.0
    return float(dot / (na * nb))
