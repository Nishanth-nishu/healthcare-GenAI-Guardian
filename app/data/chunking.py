"""Text chunking strategies for RAG."""

from typing import List
from langchain_text_splitters import RecursiveCharacterTextSplitter
from app.config import get_settings

settings = get_settings()

def get_text_chunks(text: str) -> List[str]:
    """
    Split text into chunks using RecursiveCharacterTextSplitter.
    Optimized for medical documents to keep related context together.
    """
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=settings.chunk_size,
        chunk_overlap=settings.chunk_overlap,
        length_function=len,
        separators=["\n\n", "\n", ".", " ", ""]
    )
    return text_splitter.split_text(text)
