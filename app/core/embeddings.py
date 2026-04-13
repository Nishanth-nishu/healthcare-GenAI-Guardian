"""Embedding model management."""

import logging
from typing import List, Optional

from langchain_openai import OpenAIEmbeddings
from langchain_community.embeddings import HuggingFaceEmbeddings

from app.config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()

_embeddings = None


def get_embeddings():
    """Get or create the embedding model instance."""
    global _embeddings
    if _embeddings is None:
        provider = settings.embedding_provider.lower()
        model_name = settings.embedding_model

        if provider == "openai":
            logger.info(f"Initializing OpenAI embeddings: {model_name}")
            _embeddings = OpenAIEmbeddings(
                api_key=settings.openai_api_key,
                model=model_name
            )
        else:
            logger.info(f"Initializing HuggingFace embeddings: {model_name}")
            _embeddings = HuggingFaceEmbeddings(
                model_name=model_name,
                model_kwargs={'device': 'cpu'}
            )

    return _embeddings


async def embed_text(text: str) -> List[float]:
    """Embed a single string."""
    embeddings = get_embeddings()
    return await embeddings.aembed_query(text)


async def embed_documents(texts: List[str]) -> List[List[float]]:
    """Embed a list of strings."""
    embeddings = get_embeddings()
    return await embeddings.aembed_documents(texts)
