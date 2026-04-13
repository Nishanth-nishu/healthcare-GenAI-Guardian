"""Health check endpoint."""

from fastapi import APIRouter
from app.config import get_settings

router = APIRouter()
settings = get_settings()

@router.get("/health")
async def health_check():
    """Service health check."""
    return {
        "status": "online",
        "service": "healthcare-genai-rag",
        "llm_provider": settings.llm_provider,
        "embedding_provider": settings.embedding_provider
    }
