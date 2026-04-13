"""Query and RAG orchestration routes."""

import uuid
from typing import List, Optional

from fastapi import APIRouter, Depends, Request
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.database import get_db
from app.core.rag_pipeline import RAGPipeline
from app.audit.logger import log_audit_event

router = APIRouter()

class QueryRequest(BaseModel):
    question: str
    user_id: str = "anonymous"
    session_id: Optional[str] = None
    k: int = 5

class SourceDoc(BaseModel):
    document_id: str
    score: float
    chunk_index: int

class QueryResponse(BaseModel):
    answer: str
    sources: List[SourceDoc]
    latency_ms: float

@router.post("/query", response_model=QueryResponse)
async def query_assistant(
    request: QueryRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Submit a medical question to the RAG assistant.
    Returns the answer with source citations and triggers audit logging.
    """
    pipeline = RAGPipeline(db)
    
    # Execute RAG pipeline
    result = await pipeline.query(
        question=request.question,
        k=request.k
    )
    
    # Log clinical audit event
    await log_audit_event(
        session=db,
        action="query",
        user_id=request.user_id,
        query_text=request.question,
        response_text=result["answer"],
        source_documents=result["sources"],
        latency_ms=result["latency_ms"],
        pii_entities=result["pii_detected"],
        model=result["model"],
        extra_metadata={"session_id": request.session_id}
    )
    
    return QueryResponse(
        answer=result["answer"],
        sources=result["sources"],
        latency_ms=result["latency_ms"]
    )
