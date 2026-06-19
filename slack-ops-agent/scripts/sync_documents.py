"""
scripts/sync_documents.py — Sync all company documentation into Pinecone.

Run manually:
  python scripts/sync_documents.py

Or via the scheduler (see main.py APScheduler setup).

What it does:
  1. Loads docs from all enabled sources (Notion, Confluence, Google Drive)
  2. Chunks each document
  3. Embeds chunks using OpenAI embeddings
  4. Upserts into Pinecone with metadata
  5. Reports sync statistics
"""

from __future__ import annotations

import asyncio
import sys
import time
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from utils.logger import configure_logging, get_logger
from vector_db.document_loader import load_all_documents, chunks_from_document
from vector_db.embeddings import embed_texts
from vector_db.pinecone_setup import ensure_index_exists, get_index, get_index_stats

configure_logging()
logger = get_logger(__name__)

BATCH_SIZE = 100   # Upsert batch size for Pinecone


async def sync_all() -> None:
    """Main sync function."""
    start = time.time()
    logger.info("Starting document sync")

    # Ensure index exists
    ensure_index_exists()
    index = get_index()

    # Load all documents
    documents = await load_all_documents()
    if not documents:
        logger.warning("No documents loaded — check your source configurations")
        return

    logger.info("Documents loaded", count=len(documents))

    # Chunk all documents
    all_chunks = []
    for doc in documents:
        chunks = chunks_from_document(doc, chunk_size=800)
        all_chunks.extend(chunks)

    logger.info("Chunks created", total_chunks=len(all_chunks))

    # Embed and upsert in batches
    total_upserted = 0
    total_batches = (len(all_chunks) + BATCH_SIZE - 1) // BATCH_SIZE

    for batch_num in range(total_batches):
        batch = all_chunks[batch_num * BATCH_SIZE : (batch_num + 1) * BATCH_SIZE]
        texts = [chunk.text for chunk in batch]

        try:
            embeddings = await embed_texts(texts)

            vectors = [
                {
                    "id": chunk.vector_id,
                    "values": embedding,
                    "metadata": {
                        "text": chunk.text[:1000],  # Pinecone metadata limit
                        "title": chunk.title,
                        "source": chunk.source,
                        "url": chunk.url,
                        "doc_id": chunk.doc_id,
                        "chunk_index": chunk.chunk_index,
                        **{k: str(v) for k, v in chunk.metadata.items()},
                    },
                }
                for chunk, embedding in zip(batch, embeddings)
            ]

            index.upsert(vectors=vectors)
            total_upserted += len(vectors)

            logger.info(
                "Batch upserted",
                batch=batch_num + 1,
                total_batches=total_batches,
                upserted_so_far=total_upserted,
            )

        except Exception as e:
            logger.error("Batch upsert failed", batch=batch_num, error=str(e))
            # Continue with next batch

    elapsed = time.time() - start
    stats = get_index_stats()

    logger.info(
        "Document sync complete",
        documents_processed=len(documents),
        chunks_created=len(all_chunks),
        vectors_upserted=total_upserted,
        elapsed_seconds=round(elapsed, 1),
        index_total_vectors=stats.get("total_vector_count", "unknown"),
    )


if __name__ == "__main__":
    asyncio.run(sync_all())
