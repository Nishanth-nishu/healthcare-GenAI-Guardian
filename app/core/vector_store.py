"""Vector store operations using pgvector."""

import logging
import uuid
from typing import List, Dict, Optional, Any

from sqlalchemy import select, text
from sqlalchemy.ext.asyncio import AsyncSession
from pgvector.sqlalchemy import Vector

from app.db.models import DocumentChunk
from app.core.embeddings import get_embeddings
from app.config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()

async def add_chunks_to_vector_store(
    session: AsyncSession,
    document_id: uuid.UUID,
    chunks: List[str],
    embeddings: List[List[float]],
    masked_chunks: Optional[List[str]] = None
):
    """Add document chunks and their embeddings to the database."""
    for i, (content, embedding) in enumerate(zip(chunks, embeddings)):
        masked_content = masked_chunks[i] if masked_chunks else None
        
        db_chunk = DocumentChunk(
            document_id=document_id,
            chunk_index=i,
            content=content,
            content_masked=masked_content,
            embedding=embedding
        )
        session.add(db_chunk)
    
    await session.commit()
    logger.info(f"Added {len(chunks)} chunks for document {document_id} to vector store")

async def similarity_search(
    session: AsyncSession,
    query_embedding: List[float],
    k: int = 5,
    threshold: float = 0.5
) -> List[Dict[str, Any]]:
    """Perform similarity search using pgvector."""
    # Using L2 distance or Cosine distance
    # <-> is L2 distance, <=> is Cosine distance in pgvector
    
    # We'll use Cosine similarity (1 - cosine distance)
    stmt = (
        select(DocumentChunk, (1 - DocumentChunk.embedding.cosine_distance(query_embedding)).label("score"))
        .order_by(DocumentChunk.embedding.cosine_distance(query_embedding))
        .limit(k)
    )
    
    result = await session.execute(stmt)
    hits = []
    
    for chunk, score in result:
        if score >= threshold:
            hits.append({
                "document_id": chunk.document_id,
                "content": chunk.content,
                "score": score,
                "metadata": {
                    "chunk_index": chunk.chunk_index
                }
            })
            
    return hits
