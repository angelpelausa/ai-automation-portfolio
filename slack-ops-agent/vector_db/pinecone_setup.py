"""
vector_db/pinecone_setup.py — Initialize and manage the Pinecone vector index.
"""

from __future__ import annotations

from typing import Optional

from pinecone import Pinecone, ServerlessSpec

from config import settings
from utils.logger import get_logger

logger = get_logger(__name__)

DIMENSION = 1536       # text-embedding-3-small output dimension
METRIC = "cosine"
CLOUD = "aws"
REGION = "us-east-1"


def get_pinecone_client() -> Pinecone:
    return Pinecone(api_key=settings.pinecone_api_key)


def ensure_index_exists() -> None:
    """Create the Pinecone index if it doesn't already exist."""
    pc = get_pinecone_client()
    existing = [idx.name for idx in pc.list_indexes()]

    if settings.pinecone_index_name not in existing:
        logger.info(
            "Creating Pinecone index",
            index_name=settings.pinecone_index_name,
        )
        pc.create_index(
            name=settings.pinecone_index_name,
            dimension=DIMENSION,
            metric=METRIC,
            spec=ServerlessSpec(cloud=CLOUD, region=REGION),
        )
        logger.info("Pinecone index created", index_name=settings.pinecone_index_name)
    else:
        logger.info("Pinecone index already exists", index_name=settings.pinecone_index_name)


def get_index():
    """Return a handle to the Pinecone index."""
    pc = get_pinecone_client()
    return pc.Index(settings.pinecone_index_name)


def delete_index() -> None:
    """Delete the index (use with caution — irreversible)."""
    pc = get_pinecone_client()
    pc.delete_index(settings.pinecone_index_name)
    logger.warning("Pinecone index deleted", index_name=settings.pinecone_index_name)


def get_index_stats() -> dict:
    """Return index statistics for health checks."""
    index = get_index()
    return index.describe_index_stats()
