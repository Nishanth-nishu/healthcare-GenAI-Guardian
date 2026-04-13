# Healthcare GenAI Assistant (RAG + PII Compliance)

🎯 **Target Role**: Optum AI/ML Engineer (GenAI focus)

## Overview
A production-grade healthcare RAG (Retrieval-Augmented Generation) assistant built with FastAPI and pgvector. It features a robust PII/PHI masking engine using Microsoft Presidio and a structured clinical audit logging system to ensure data privacy and compliance readiness (HIPAA/GDPR).

## Key Features
- **RAG Architecture**: Context-aware Q&A over medical documents using LangChain and pgvector.
- **Privacy First**: NER-based PII/PHI masking (Presidio) for names, phone numbers, SSNs, and healthcare-specific entities (MRN, Insurance IDs).
- **Clinical Audit Logging**: Every query and response is logged with PII masked, ensuring a complete audit trail without compromising patient privacy.
- **Hybrid Search**: Semantic search via pgvector for high-precision retrieval.
- **Microservices Ready**: Containerized with Docker and ready for deployment on AWS/Azure.

## Tech Stack
- **Backend**: FastAPI (Python 3.11)
- **AI/LLM**: LangChain, OpenAI (GPT-4o-mini) or Ollama (Llama 3)
- **Vector DB**: PostgreSQL + pgvector
- **Privacy**: Microsoft Presidio + SpaCy
- **Infrastructure**: Docker, Docker Compose, Redis

## Project Structure
```text
healthcare-genai-rag/
├── app/
│   ├── api/          # FastAPI routes & middleware
│   ├── core/         # RAG pipeline & LLM logic
│   ├── privacy/      # PII/PHI masking engine
│   ├── data/         # Document loading & chunking
│   ├── db/           # SQLAlchemy models & database
│   └── audit/        # Clinical audit logging
├── Dockerfile        # Containerization
└── docker-compose.yml # Orchestration
```

## Getting Started
1. **Clone the repository** (or build in this directory).
2. **Setup environment**:
   ```bash
   cp .env.example .env
   # Add your OPENAI_API_KEY
   ```
3. **Run with Docker Composite**:
   ```bash
   docker-compose up --build
   ```
4. **Access the API**:
   - Swagger UI: `http://localhost:8000/docs`
   - Health Check: `http://localhost:8000/health`

## Resume Bullet Point
- Built a healthcare-style GenAI assistant using RAG architecture with FastAPI and pgvector, enabling context-aware query answering over medical documents.
- Implemented PII/PHI masking and audit logging pipelines using Microsoft Presidio to ensure data privacy and HIPAA compliance readiness.
- Optimized retrieval quality using embedding tuning and evaluated system performance using precision@k and latency benchmarks.
- Deployed containerized application with scalable API endpoints handling concurrent user queries.
