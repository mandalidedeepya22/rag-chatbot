"""Main FastAPI application for RAG Chatbot."""
import logging
import os
from pathlib import Path
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from slowapi import Limiter
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
from logger_util import setup_logger
from config import (
    RATE_LIMIT_REQUESTS,
    RATE_LIMIT_PERIOD,
    DOCUMENTS_DIR,
    PROCESSED_DIR,
    VECTOR_STORE_DIR,
    LOGS_DIR,
    GROQ_API_KEY,
)
from api.routes import router

logger = setup_logger(__name__)

# Create FastAPI app
app = FastAPI(
    title="Hybrid RAG Chatbot",
    description="Production-ready Retrieval-Augmented Generation chatbot",
    version="1.0.0",
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Rate limiting
limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter


@app.exception_handler(RateLimitExceeded)
async def rate_limit_handler(request: Request, exc: RateLimitExceeded):
    """Handle rate limit exceeded."""
    logger.warning(f"Rate limit exceeded for {get_remote_address(request)}")
    return JSONResponse(
        status_code=429,
        content={"detail": "Rate limit exceeded. Maximum 10 requests per minute."},
    )


# Include routes
app.include_router(router)


@app.on_event("startup")
async def startup_event():
    """Run on application startup."""
    for path in [DOCUMENTS_DIR, PROCESSED_DIR, VECTOR_STORE_DIR, LOGS_DIR]:
        Path(path).mkdir(parents=True, exist_ok=True)
        if not Path(path).exists():
            logger.warning(f"Unable to create required directory: {path}")
    logger.info("RAG Chatbot API starting...")
    logger.info(f"GROQ_API_KEY loaded: {'yes' if GROQ_API_KEY else 'no'}")
    for path in [DOCUMENTS_DIR, PROCESSED_DIR, VECTOR_STORE_DIR, LOGS_DIR]:
        writable = Path(path).exists() and os.access(path, os.W_OK)
        logger.info(f"Path {path} writable: {writable}")


@app.on_event("shutdown")
async def shutdown_event():
    """Run on application shutdown."""
    logger.info("RAG Chatbot API shutting down...")


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": "Hybrid RAG Chatbot API",
        "docs": "/docs",
        "health": "/health",
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
