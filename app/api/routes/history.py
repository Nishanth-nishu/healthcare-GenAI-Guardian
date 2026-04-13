"""Audit and query history routes."""

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.db.database import get_db
from app.db.models import AuditLog

router = APIRouter()

@router.get("/history/audit")
async def get_audit_logs(
    limit: int = 50,
    user_id: str = None,
    db: AsyncSession = Depends(get_db)
):
    """
    Retrieve clinical audit logs (admin only in production).
    All queries and responses returned are PII-masked.
    """
    stmt = select(AuditLog).order_by(AuditLog.timestamp.desc()).limit(limit)
    if user_id:
        stmt = stmt.where(AuditLog.user_id == user_id)
        
    result = await db.execute(stmt)
    logs = result.scalars().all()
    
    return [{
        "id": str(l.id),
        "user_id": l.user_id,
        "action": l.action,
        "query_masked": l.query_masked,
        "response_masked": l.response_masked,
        "latency_ms": l.latency_ms,
        "timestamp": l.timestamp,
        "pii_detected": l.pii_entities_detected
    } for l in logs]
