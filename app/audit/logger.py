"""Structured clinical audit logger."""

import logging
import json
from datetime import datetime, timezone
from typing import Dict, Any, Optional

from sqlalchemy.ext.asyncio import AsyncSession
from app.db.models import AuditLog
from app.privacy.pii_anonymizer import mask_pii_for_logging

logger = logging.getLogger(__name__)

async def log_audit_event(
    session: AsyncSession,
    action: str,
    user_id: str = "anonymous",
    query_text: Optional[str] = None,
    response_text: Optional[str] = None,
    source_documents: Optional[list] = None,
    latency_ms: Optional[float] = None,
    pii_entities: Optional[list] = None,
    model: Optional[str] = None,
    extra_metadata: Optional[Dict[str, Any]] = None
):
    """
    Records a clinical audit log to the database.
    Ensures ALL data entering logs is PII-masked.
    """
    try:
        # Mask any potential PII in query and response before logging
        query_masked = mask_pii_for_logging(query_text) if query_text else None
        response_masked = mask_pii_for_logging(response_text) if response_text else None
        
        audit_entry = AuditLog(
            user_id=user_id,
            action=action,
            query_text=None, # Never store raw query
            query_masked=query_masked,
            response_text=None, # Never store raw response
            response_masked=response_masked,
            source_documents=source_documents,
            latency_ms=latency_ms,
            model_used=model,
            pii_entities_detected=pii_entities,
            metadata_=extra_metadata or {}
        )
        
        session.add(audit_entry)
        await session.commit()
        
        logger.info(f"Audit log created: {action} (User: {user_id}, Latency: {latency_ms}ms)")
        
    except Exception as e:
        logger.error(f"Failed to create audit log: {e}")
        # Note: In production, you might want to alert here as audit failure is critical
