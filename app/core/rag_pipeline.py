"""Core RAG pipeline orchestration."""

import logging
from datetime import datetime
from typing import List, Dict, Any, Optional

from langchain_core.messages import HumanMessage, SystemMessage, AIMessage
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.embeddings import embed_text
from app.core.vector_store import similarity_search
from app.core.llm_client import get_llm
from app.core.prompt_templates import get_rag_prompt
from app.privacy.pii_anonymizer import anonymize_text, mask_pii_for_logging

logger = logging.getLogger(__name__)

class RAGPipeline:
    """Orchestrates the Retrieval-Augmented Generation process."""

    def __init__(self, session: AsyncSession):
        self.session = session
        self.llm = get_llm()
        self.prompt_template = get_rag_prompt()

    async def query(
        self, 
        question: str, 
        history: List[Dict[str, str]] = None,
        k: int = 5
    ) -> Dict[str, Any]:
        """
        Run the full RAG pipeline for a given question.
        
        Steps:
        1. Anonymize/Mask the input question (PII check)
        2. Embed the question
        3. Retrieve relevant chunks from pgvector
        4. Construct the prompt with context
        5. Generate response using LLM
        6. Return response and source info
        """
        start_time = datetime.now()
        
        # 1. Privacy Check / Anonymization
        privacy_result = anonymize_text(question)
        masked_question = privacy_result["anonymized_text"]
        pii_detected = privacy_result["entities_detected"]
        
        # 2. Embedding
        # We use the original question for search to get better semantic matches, 
        # but the masked version for logging/audit.
        question_embedding = await embed_text(question)
        
        # 3. Retrieval
        hits = await similarity_search(self.session, question_embedding, k=k)
        
        # 4. Context Preparation
        context_parts = []
        source_docs = []
        for hit in hits:
            context_parts.append(hit["content"])
            source_docs.append({
                "document_id": str(hit["document_id"]),
                "score": float(hit["score"]),
                "chunk_index": hit["metadata"]["chunk_index"]
            })
        
        context_text = "\n\n---\n\n".join(context_parts)
        
        # 5. LLM Call
        # Convert history dicts to LangChain messages
        chat_history = []
        if history:
            for msg in history:
                if msg["role"] == "user":
                    chat_history.append(HumanMessage(content=msg["content"]))
                elif msg["role"] == "assistant":
                    chat_history.append(AIMessage(content=msg["content"]))
        
        # Format prompt
        chain = self.prompt_template | self.llm
        
        response = await chain.ainvoke({
            "context": context_text,
            "question": question,
            "history": chat_history,
            "current_date": datetime.now().strftime("%Y-%m-%d")
        })
        
        response_text = response.content
        latency = (datetime.now() - start_time).total_seconds() * 1000
        
        # 6. Final Anonymization check on response
        response_privacy = anonymize_text(response_text)
        masked_response = response_privacy["anonymized_text"]

        return {
            "answer": response_text,
            "answer_masked": masked_response,
            "question_masked": masked_question,
            "sources": source_docs,
            "latency_ms": latency,
            "pii_detected": pii_detected,
            "model": self.llm.model_name if hasattr(self.llm, "model_name") else "unknown"
        }
