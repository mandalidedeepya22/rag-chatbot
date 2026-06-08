"""Configuration module for RAG Chatbot."""
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# API Configuration
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

# Model Configuration
LLM_MODEL = "llama-3.3-70b-versatile"
EMBEDDING_MODEL = "BAAI/bge-large-en-v1.5"
RERANKER_MODEL = "cross-encoder/ms-marco-MiniLM-L-6-v2"

# Chunking Configuration
CHUNK_SIZE = 500
CHUNK_OVERLAP = 100

# Embedding Configuration
EMBEDDING_BATCH_SIZE = 100
EMBEDDING_MAX_RETRIES = 5
EMBEDDING_RETRY_BACKOFF = 2.0

# Retrieval Configuration
DENSE_TOP_K = 20
BM25_TOP_K = 20
HYBRID_TOP_K = 20
RERANKING_TOP_K = 5
DENSE_WEIGHT = 0.6
BM25_WEIGHT = 0.4

# Generation Configuration
GENERATION_TIMEOUT = 30
GENERATION_RETRIES = 3
GENERATION_BACKOFF = 2.0

# Rate Limiting
RATE_LIMIT_REQUESTS = 10
RATE_LIMIT_PERIOD = 60  # seconds

# Paths
DATA_DIR = "data"
DOCUMENTS_DIR = os.path.join(DATA_DIR, "documents")
PROCESSED_DIR = os.path.join(DATA_DIR, "processed")
VECTOR_STORE_DIR = "vector_store"
LOGS_DIR = "logs"
LOCAL_CACHE_DIR = os.path.join(DATA_DIR, "cache")
SENTENCE_TRANSFORMERS_HOME = os.getenv("SENTENCE_TRANSFORMERS_HOME", os.path.join(DATA_DIR, ".sentence_transformers"))
TRANSFORMERS_CACHE = os.getenv("TRANSFORMERS_CACHE", os.path.join(DATA_DIR, "transformers_cache"))
TORCH_HOME = os.getenv("TORCH_HOME", os.path.join(DATA_DIR, "torch_cache"))

# Index Files
CHUNKS_METADATA_FILE = os.path.join(PROCESSED_DIR, "chunks_metadata.json")
BM25_INDEX_FILE = os.path.join(PROCESSED_DIR, "bm25_index.pkl")
FAISS_INDEX_FILE = os.path.join(VECTOR_STORE_DIR, "faiss.index")

# Supported File Types
SUPPORTED_FILE_TYPES = {".pdf", ".docx", ".txt", ".md"}

# Cache Configuration
CACHE_TTL_SECONDS = 3600  # 1 hour
CACHE_MAX_SIZE = 1000

# Logging Configuration
LOG_LEVEL = "INFO"
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
