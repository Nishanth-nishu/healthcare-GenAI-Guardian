"""FastAPI application entry point."""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.db.database import init_db, close_db
from app.api.routes import documents, query, history, health
from app.api.middleware.rate_limiter import limiter

settings = get_settings()

# Configure structured logging
logging.basicConfig(
    level=getattr(logging, settings.log_level.upper()),
    format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifecycle: startup and shutdown."""
    logger.info("Starting Healthcare GenAI RAG Assistant...")
    await init_db()
    logger.info("Database initialized successfully")
    yield
    logger.info("Shutting down...")
    await close_db()


app = FastAPI(
    title="Healthcare GenAI RAG Assistant",
    description=(
        "AI-powered healthcare document Q&A system with RAG architecture, "
        "PII/PHI compliance, and comprehensive audit logging."
    ),
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Rate limiting
app.state.limiter = limiter

# Register routes
app.include_router(health.router, tags=["Health"])
app.include_router(documents.router, prefix="/api/v1", tags=["Documents"])
app.include_router(query.router, prefix="/api/v1", tags=["Query"])
app.include_router(history.router, prefix="/api/v1", tags=["History"])


@app.get("/", include_in_schema=False)
async def root():
    return {
        "service": "Healthcare GenAI RAG Assistant",
        "version": "1.0.0",
        "docs": "/docs",
    }
