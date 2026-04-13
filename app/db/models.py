"""Database models for documents and audit logs."""

import uuid
from datetime import datetime, timezone

from sqlalchemy import Column, String, Text, DateTime, Integer, Float, JSON, Boolean
from sqlalchemy.dialects.postgresql import UUID
from pgvector.sqlalchemy import Vector

from app.db.database import Base


class Document(Base):
    """Uploaded document metadata and content."""

    __tablename__ = "documents"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    filename = Column(String(500), nullable=False)
    content_hash = Column(String(64), nullable=False, unique=True)
    total_chunks = Column(Integer, default=0)
    file_size_bytes = Column(Integer, default=0)
    mime_type = Column(String(100), default="application/pdf")
    uploaded_at = Column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )
    is_active = Column(Boolean, default=True)
    metadata_ = Column("metadata", JSON, default=dict)

    def __repr__(self):
        return f"<Document(id={self.id}, filename='{self.filename}')>"


class DocumentChunk(Base):
    """Individual text chunks with embeddings for vector search."""

    __tablename__ = "document_chunks"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    document_id = Column(UUID(as_uuid=True), nullable=False, index=True)
    chunk_index = Column(Integer, nullable=False)
    content = Column(Text, nullable=False)
    content_masked = Column(Text, nullable=True)  # PII-masked version
    embedding = Column(Vector(1536))  # OpenAI text-embedding-3-small dimension
    token_count = Column(Integer, default=0)
    created_at = Column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )

    def __repr__(self):
        return f"<DocumentChunk(id={self.id}, doc={self.document_id}, idx={self.chunk_index})>"


class AuditLog(Base):
    """Comprehensive audit trail for all queries and responses."""

    __tablename__ = "audit_logs"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(String(100), nullable=False, default="anonymous")
    action = Column(String(50), nullable=False)  # query, upload, delete
    query_text = Column(Text, nullable=True)
    query_masked = Column(Text, nullable=True)  # PII-masked query
    response_text = Column(Text, nullable=True)
    response_masked = Column(Text, nullable=True)  # PII-masked response
    source_documents = Column(JSON, nullable=True)  # Retrieved doc references
    retrieval_scores = Column(JSON, nullable=True)  # Similarity scores
    latency_ms = Column(Float, nullable=True)
    model_used = Column(String(100), nullable=True)
    pii_entities_detected = Column(JSON, nullable=True)  # What PII was found
    ip_address = Column(String(45), nullable=True)
    timestamp = Column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )
    metadata_ = Column("metadata", JSON, default=dict)

    def __repr__(self):
        return f"<AuditLog(id={self.id}, action='{self.action}', user='{self.user_id}')>"


class QueryHistory(Base):
    """User query history for conversation context."""

    __tablename__ = "query_history"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(String(100), nullable=False, default="anonymous")
    session_id = Column(String(100), nullable=True)
    query_text = Column(Text, nullable=False)
    response_text = Column(Text, nullable=False)
    sources = Column(JSON, nullable=True)
    feedback_score = Column(Integer, nullable=True)  # 1-5 rating
    timestamp = Column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )

    def __repr__(self):
        return f"<QueryHistory(id={self.id}, user='{self.user_id}')>"
