"""
vector_db/embeddings.py — Generate embeddings using OpenAI text-embedding-3-small.
(Can be swapped for any other embedding provider.)
"""

from __future__ import annotations

from typing import List

import openai

from config import settings
from utils.logger import get_logger

logger = get_logger(__name__)

_client: openai.AsyncOpenAI | None = None


def _get_client() -> openai.AsyncOpenAI:
    global _client
    if _client is None:
        _client = openai.AsyncOpenAI(api_key=settings.openai_api_key)
    return _client


async def embed_texts(texts: List[str]) -> List[List[float]]:
    """
    Embed a list of texts. Returns a list of float vectors.
    Handles batching automatically (OpenAI limit: 2048 inputs per call).
    """
    if not texts:
        return []

    client = _get_client()
    all_embeddings: List[List[float]] = []
    batch_size = 100  # Stay well within limits

    for i in range(0, len(texts), batch_size):
        batch = texts[i : i + batch_size]
        # Replace newlines — OpenAI recommends this
        cleaned = [t.replace("\n", " ") for t in batch]

        response = await client.embeddings.create(
            model=settings.embedding_model,
            input=cleaned,
        )
        all_embeddings.extend([item.embedding for item in response.data])

    logger.debug("Embedded texts", count=len(texts))
    return all_embeddings


async def embed_query(query: str) -> List[float]:
    """Embed a single query string."""
    results = await embed_texts([query])
    return results[0]
