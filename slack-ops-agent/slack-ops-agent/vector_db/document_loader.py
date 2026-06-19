"""
vector_db/document_loader.py — Load and chunk documents from local knowledge base.

Supported sources:
  - Local files (MD, TXT)

Each document is chunked and stored in Pinecone with metadata for citation.
"""

from __future__ import annotations

import hashlib
import re
import uuid
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional

from config import settings
from utils.logger import get_logger

logger = get_logger(__name__)


@dataclass
class Document:
    """Normalized document representation across all sources."""
    content: str
    title: str
    source: str          # "local"
    url: str = ""
    doc_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    metadata: Dict[str, Any] = field(default_factory=dict)

    def content_hash(self) -> str:
        return hashlib.md5(self.content.encode()).hexdigest()


@dataclass
class DocumentChunk:
    """A chunk of a document ready for embedding."""
    text: str
    doc_id: str
    chunk_index: int
    title: str
    source: str
    url: str
    metadata: Dict[str, Any] = field(default_factory=dict)

    @property
    def vector_id(self) -> str:
        return f"{self.doc_id}-chunk-{self.chunk_index}"


def _chunk_text(text: str, chunk_size: int = 1500, overlap: int = 200) -> List[str]:
    """
    Split text into overlapping chunks for embedding.
    Preserves markdown headers and structure by splitting on section boundaries.
    """
    if len(text) <= chunk_size:
        return [text]

    chunks: List[str] = []
    
    # Split by markdown headers (## or ###) to keep sections together
    sections = re.split(r'(?=^#{1,3}\s)', text, flags=re.MULTILINE)
    
    current_chunk = ""
    
    for section in sections:
        section = section.strip()
        if not section:
            continue
            
        # If section is small enough to add to current chunk
        if len(current_chunk) + len(section) + 2 <= chunk_size:
            current_chunk = current_chunk + "\n\n" + section if current_chunk else section
        else:
            # Save current chunk if it exists
            if current_chunk:
                chunks.append(current_chunk.strip())
            
            # If the section itself is too big, split it by paragraphs
            if len(section) > chunk_size:
                paragraphs = section.split("\n\n")
                current_chunk = ""
                
                for para in paragraphs:
                    para = para.strip()
                    if not para:
                        continue
                        
                    if len(current_chunk) + len(para) + 2 <= chunk_size:
                        current_chunk = current_chunk + "\n\n" + para if current_chunk else para
                    else:
                        if current_chunk:
                            chunks.append(current_chunk.strip())
                        current_chunk = para
            else:
                # Start new chunk with this section
                current_chunk = section

    if current_chunk and current_chunk.strip():
        chunks.append(current_chunk.strip())

    # Add overlap between chunks for continuity
    if overlap > 0 and len(chunks) > 1:
        overlapped = [chunks[0]]
        for i in range(1, len(chunks)):
            prev = chunks[i - 1]
            curr = chunks[i]
            prev_words = prev.split()
            overlap_text = " ".join(prev_words[-15:]) if len(prev_words) > 15 else prev
            if not curr.startswith(overlap_text[:50]):
                overlapped.append(overlap_text + "\n\n" + curr)
            else:
                overlapped.append(curr)
        return overlapped

    return chunks


def chunks_from_document(doc: Document, chunk_size: int = 1500) -> List[DocumentChunk]:
    """Convert a Document into a list of DocumentChunks."""
    texts = _chunk_text(doc.content, chunk_size=chunk_size)
    return [
        DocumentChunk(
            text=text,
            doc_id=doc.doc_id,
            chunk_index=i,
            title=doc.title,
            source=doc.source,
            url=doc.url,
            metadata={**doc.metadata, "content_hash": doc.content_hash()},
        )
        for i, text in enumerate(texts)
    ]


# ---------------------------------------------------------------------------
# Local File Loader
# ---------------------------------------------------------------------------

async def load_local_documents(docs_path: str = None) -> List[Document]:
    """Load markdown and text files from local folder."""
    if docs_path is None:
        docs_path = getattr(settings, 'local_knowledge_base_path', 'knowledge_base')
    
    from pathlib import Path
    docs = []
    
    knowledge_base_path = Path(docs_path)
    
    if not knowledge_base_path.exists():
        logger.warning(f"Knowledge base directory not found: {docs_path}")
        return docs
    
    supported_extensions = ['*.md', '*.txt']
    files_to_load = []
    
    for ext in supported_extensions:
        files_to_load.extend(knowledge_base_path.glob(ext))
    
    if not files_to_load:
        logger.warning(f"No .md or .txt files found in {docs_path}")
        return docs
    
    for file_path in files_to_load:
        try:
            try:
                with open(file_path, "r", encoding="utf-8") as f:
                    content = f.read()
            except UnicodeDecodeError:
                try:
                    with open(file_path, "r", encoding="cp1252", errors="replace") as f:
                        content = f.read()
                    logger.warning(f"File {file_path} had encoding issues, some characters may be replaced")
                except Exception as e:
                    logger.error(f"Failed to read {file_path}: {str(e)}")
                    continue
            
            if content.strip():
                stem = file_path.stem
                clean_title = re.sub(r'^\d+[-_]', '', stem)
                clean_title = clean_title.replace("-", " ").replace("_", " ").title()
                
                docs.append(Document(
                    content=content,
                    title=clean_title,
                    source="local",
                    url=str(file_path.absolute()),
                    doc_id=file_path.stem,
                ))
                logger.info(f"Loaded local document: {file_path.name} -> {clean_title}")
            else:
                logger.warning(f"Skipping empty file: {file_path.name}")
                
        except Exception as e:
            logger.error(f"Failed to load {file_path}: {str(e)}")
            continue
    
    logger.info(f"Loaded {len(docs)} local documents from {docs_path}")
    return docs


# ---------------------------------------------------------------------------
# Combined Loader (Local Only)
# ---------------------------------------------------------------------------

async def load_all_documents() -> List[Document]:
    """Load documents from local knowledge base only."""
    
    all_docs: List[Document] = []
    
    try:
        local_docs = await load_local_documents()
        all_docs.extend(local_docs)
    except Exception as e:
        logger.error("Failed to load local documents", error=str(e))
    
    logger.info("Total documents loaded", count=len(all_docs))
    return all_docs