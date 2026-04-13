"""Document loading utilities for PDF and text files."""

import io
import logging
from typing import str

import PyPDF2
from docx import Document as DocxDocument

logger = logging.getLogger(__name__)

def load_pdf(file_content: bytes) -> str:
    """Extract text from PDF bytes."""
    try:
        pdf_reader = PyPDF2.PdfReader(io.BytesIO(file_content))
        text = ""
        for page in pdf_reader.pages:
            text += page.extract_text() + "\n"
        return text
    except Exception as e:
        logger.error(f"Error loading PDF: {e}")
        raise ValueError(f"Failed to parse PDF: {e}")

def load_docx(file_content: bytes) -> str:
    """Extract text from DOCX bytes."""
    try:
        doc = DocxDocument(io.BytesIO(file_content))
        return "\n".join([para.text for para in doc.paragraphs])
    except Exception as e:
        logger.error(f"Error loading DOCX: {e}")
        raise ValueError(f"Failed to parse DOCX: {e}")

def load_text(file_content: bytes) -> str:
    """Decode text from bytes."""
    try:
        return file_content.decode("utf-8")
    except UnicodeDecodeError:
        return file_content.decode("latin-1")
