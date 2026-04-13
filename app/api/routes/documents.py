"""Document management routes (upload, list)."""

import hashlib
import uuid
from typing import List

from fastapi import APIRouter, UploadFile, File, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.db.database import get_db
from app.db.models import Document, DocumentChunk
from app.data.document_loader import load_pdf, load_docx, load_text
from app.data.chunking import get_text_chunks
from app.core.embeddings import embed_documents
from app.core.vector_store import add_chunks_to_vector_store
from app.privacy.pii_anonymizer import anonymize_text

router = APIRouter()

@router.post("/documents/upload")
async def upload_document(
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db)
):
    """
    Upload a healthcare document, chunk it, embed it, and store it.
    Supports PDF, DOCX, and TXT.
    """
    content = await file.read()
    content_hash = hashlib.sha256(content).hexdigest()
    
    # Check if document already exists
    existing = await db.execute(select(Document).where(Document.content_hash == content_hash))
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Document with this content already exists.")

    # Parse based on extension
    filename = file.filename
    if filename.lower().endswith(".pdf"):
        text_content = load_pdf(content)
    elif filename.lower().endswith(".docx"):
        text_content = load_docx(content)
    else:
        text_content = load_text(content)

    if not text_content.strip():
        raise HTTPException(status_code=400, detail="Document contains no readable text.")

    # Create document entry
    doc_id = uuid.uuid4()
    db_doc = Document(
        id=doc_id,
        filename=filename,
        content_hash=content_hash,
        file_size_bytes=len(content),
        mime_type=file.content_type
    )
    db.add(db_doc)
    
    # Chunking
    chunks = get_text_chunks(text_content)
    db_doc.total_chunks = len(chunks)
    
    # Embedding (Bulk)
    embeddings = await embed_documents(chunks)
    
    # PII Masking (optional storage of masked version)
    masked_chunks = [anonymize_text(c)["anonymized_text"] for c in chunks]
    
    # Store chunks in vector db
    await add_chunks_to_vector_store(db, doc_id, chunks, embeddings, masked_chunks)
    
    return {
        "id": str(doc_id),
        "filename": filename,
        "chunks": len(chunks),
        "message": "Document processed and indexed successfully."
    }

@router.get("/documents")
async def list_documents(db: AsyncSession = Depends(get_db)):
    """List all indexed documents."""
    result = await db.execute(select(Document).order_by(Document.uploaded_at.desc()))
    docs = result.scalars().all()
    return [{
        "id": str(d.id),
        "filename": d.filename,
        "uploaded_at": d.uploaded_at,
        "size": d.file_size_bytes,
        "chunks": d.total_chunks
    } for d in docs]
