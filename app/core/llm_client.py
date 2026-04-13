"""LLM client abstraction."""

import logging
from typing import List, Optional, Any

from langchain_openai import ChatOpenAI
from langchain_community.chat_models import ChatOllama
from langchain_core.messages import BaseMessage, HumanMessage, SystemMessage

from app.config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()

def get_llm():
    """Get the configured LLM instance."""
    provider = settings.llm_provider.lower()
    
    if provider == "openai":
        logger.info(f"Initializing OpenAI LLM: {settings.openai_model}")
        return ChatOpenAI(
            api_key=settings.openai_api_key,
            model=settings.openai_model,
            temperature=0,
            streaming=True
        )
    elif provider == "ollama":
        logger.info(f"Initializing Ollama LLM: {settings.ollama_model} at {settings.ollama_base_url}")
        return ChatOllama(
            base_url=settings.ollama_base_url,
            model=settings.ollama_model,
            temperature=0
        )
    else:
        raise ValueError(f"Unsupported LLM provider: {provider}")


async def generate_response(
    messages: List[BaseMessage],
    callbacks: Optional[List[Any]] = None
) -> BaseMessage:
    """Generate a response from the LLM."""
    llm = get_llm()
    return await llm.ainvoke(messages, callbacks=callbacks)
