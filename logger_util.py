"""Logging utilities for RAG Chatbot."""
import logging
import os
import json
from datetime import datetime
from config import LOG_LEVEL, LOG_FORMAT, LOGS_DIR

# Ensure logs directory exists
os.makedirs(LOGS_DIR, exist_ok=True)


def setup_logger(name: str, level: str = LOG_LEVEL) -> logging.Logger:
    """Setup a logger with both file and console handlers."""
    logger = logging.getLogger(name)
    logger.setLevel(getattr(logging, level))

    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(getattr(logging, level))
    console_formatter = logging.Formatter(LOG_FORMAT)
    console_handler.setFormatter(console_formatter)

    # File handler
    log_file = os.path.join(LOGS_DIR, f"{name}_{datetime.now().strftime('%Y%m%d')}.log")
    file_handler = logging.FileHandler(log_file)
    file_handler.setLevel(getattr(logging, level))
    file_formatter = logging.Formatter(LOG_FORMAT)
    file_handler.setFormatter(file_formatter)

    # Add handlers
    if not logger.handlers:
        logger.addHandler(console_handler)
        logger.addHandler(file_handler)

    return logger


def log_query_analytics(
    query: str,
    retrieved_chunk_ids: list,
    dense_scores: list,
    bm25_scores: list,
    hybrid_scores: list,
    rerank_scores: list,
    latency_ms: float,
) -> None:
    """Log query analytics to a structured JSON file."""
    analytics_file = os.path.join(LOGS_DIR, "query_analytics.jsonl")
    
    def to_native(v):
        if hasattr(v, "tolist"):
            return v.tolist()
        if isinstance(v, list):
            return [to_native(x) for x in v]
        if isinstance(v, dict):
            return {k: to_native(val) for k, val in v.items()}
        if hasattr(v, "item"):
            return v.item()
        return v
        
    analytics_entry = {
        "timestamp": datetime.now().isoformat(),
        "query": query,
        "retrieved_chunk_ids": to_native(retrieved_chunk_ids),
        "dense_scores": to_native(dense_scores),
        "bm25_scores": to_native(bm25_scores),
        "hybrid_scores": to_native(hybrid_scores),
        "rerank_scores": to_native(rerank_scores),
        "latency_ms": latency_ms,
    }
    
    with open(analytics_file, "a") as f:
        f.write(json.dumps(analytics_entry) + "\n")


logger = setup_logger("RAG-Chatbot")
