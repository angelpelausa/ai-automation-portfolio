"""
agents/rag_agent.py — Retrieval-Augmented Generation pipeline.

Flow:
  1. Embed the user query
  2. Search Pinecone for relevant chunks
  3. Pass retrieved context + query to Claude
  4. Return response with source citations
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import List, Optional

import anthropic

from config import settings
from prompts.system_prompts import RAG_SYSTEM_PROMPT
from utils.error_handler import with_retry
from utils.logger import get_logger
from vector_db.embeddings import embed_query
from vector_db.pinecone_setup import get_index

logger = get_logger(__name__)


@dataclass
class RetrievedChunk:
    text: str
    title: str
    source: str
    url: str
    score: float


@dataclass
class RAGResponse:
    answer: str
    sources: List[RetrievedChunk]
    has_knowledge: bool


class RAGAgent:
    """
    Retrieves relevant documentation and uses Claude to synthesize an answer.
    """

    def __init__(self) -> None:
        self._client = anthropic.AsyncAnthropic(api_key=settings.anthropic_api_key)
        self._index = None

    def _get_index(self):
        if self._index is None:
            self._index = get_index()
        return self._index

    @with_retry(max_attempts=2)
    async def _search_pinecone(
        self, query_embedding: List[float], top_k: int = 8
    ) -> List[RetrievedChunk]:
        """Query Pinecone for most relevant chunks."""
        index = self._get_index()
        results = index.query(
            vector=query_embedding,
            top_k=top_k,
            include_metadata=True,
        )

        chunks = []
        for match in results.get("matches", []):
            meta = match.get("metadata", {})
            chunks.append(
                RetrievedChunk(
                    text=meta.get("text", ""),
                    title=meta.get("title", "Unknown"),
                    source=meta.get("source", "unknown"),
                    url=meta.get("url", ""),
                    score=float(match.get("score", 0.0)),
                )
            )
        return chunks

    def _build_context(self, chunks: List[RetrievedChunk]) -> str:
        """Format retrieved chunks as context for the LLM."""
        parts = []
        for i, chunk in enumerate(chunks, 1):
            parts.append(f"--- Document: {chunk.title} (section {i}) ---\n{chunk.text}")
        return "\n\n".join(parts)

    @with_retry(max_attempts=2)
    async def answer(
        self,
        question: str,
        top_k: int = 8,
        min_score: float = 0.55,
    ) -> RAGResponse:
        """
        Main entry point. Embeds query, retrieves docs, generates answer.

        Args:
            question: The user's question
            top_k: Number of document chunks to retrieve
            min_score: Minimum similarity score (0-1) to include a chunk

        Returns:
            RAGResponse with answer text and source citations
        """
        logger.debug("RAG query", question=question[:100])

        # 1. Embed query
        query_vector = await embed_query(question)

        # 2. Retrieve from Pinecone
        chunks = await self._search_pinecone(query_vector, top_k=top_k)

        # Filter by relevance score
        relevant_chunks = [c for c in chunks if c.score >= min_score]

        if not relevant_chunks:
            logger.info("No relevant docs found for query", question=question[:100])
            return RAGResponse(
                answer=(
                    "I don't have documentation on this specific topic in our knowledge base. "
                    "Would you like me to escalate this to the IT team?"
                ),
                sources=[],
                has_knowledge=False,
            )

        # 3. Build context and ask Claude
        context = self._build_context(relevant_chunks)
        prompt = RAG_SYSTEM_PROMPT.format(context=context, question=question)

        response = await self._client.messages.create(
            model=settings.anthropic_model,
            max_tokens=2000,
            messages=[{"role": "user", "content": prompt}],
        )

        answer_text = response.content[0].text

        logger.info(
            "RAG answer generated",
            sources_used=len(relevant_chunks),
            top_score=relevant_chunks[0].score if relevant_chunks else 0,
        )

        return RAGResponse(
            answer=answer_text,
            sources=relevant_chunks,
            has_knowledge=True,
        )

    def format_sources_for_slack(self, sources: List[RetrievedChunk]) -> str:
        """Format source citations for display in Slack."""
        if not sources:
            return ""
        lines = ["\nSources:"]
        seen_titles = set()
        for chunk in sources:
            if chunk.title not in seen_titles:
                seen_titles.add(chunk.title)
                lines.append(f"- {chunk.title}")
        return "\n".join(lines)