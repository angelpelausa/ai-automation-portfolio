"""
tools/search_tools.py — Knowledge base search tool.
This wraps the RAGAgent for use in Claude's tool-calling loop.
"""

from __future__ import annotations

from typing import Dict

from utils.logger import get_logger

logger = get_logger(__name__)

# Injected at startup
_rag_agent = None


def set_rag_agent(agent) -> None:
    global _rag_agent
    _rag_agent = agent


async def search_knowledge_base(query: str, top_k: int = 5) -> Dict:
    """
    Search the company knowledge base for relevant documentation.
    Returns matching chunks with source citations.
    """
    if _rag_agent is None:
        return {"error": "Knowledge base is not initialized."}

    try:
        response = await _rag_agent.answer(question=query, top_k=top_k)

        if not response.has_knowledge:
            return {
                "found": False,
                "answer": response.answer,
                "sources": [],
            }

        return {
            "found": True,
            "answer": response.answer,
            "sources": [
                {
                    "title": s.title,
                    "url": s.url,
                    "source": s.source,
                    "relevance_score": round(s.score, 3),
                }
                for s in response.sources
            ],
        }
    except Exception as e:
        logger.error("Search tool failed", error=str(e))
        return {"error": f"Search failed: {str(e)}"}
