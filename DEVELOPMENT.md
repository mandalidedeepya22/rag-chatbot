# Development Guide

Guide for extending and customizing the RAG Chatbot.

## Adding Custom Embedding Models

### 1. Modify config.py

```python
# config.py
EMBEDDING_MODEL = "BAAI/bge-large-en-v1.5"  # Change model name

# Or use your own model:
EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"  # Smaller model
EMBEDDING_MODEL = "sentence-transformers/paraphrase-multilingual-mpnet-base-v2"  # Multilingual
```

### 2. Test the model

```python
from rag.embeddings import EmbeddingGenerator

generator = EmbeddingGenerator()
embeddings = generator.encode_batch(["Hello world"])
print(f"Embedding shape: {embeddings.shape}")
```

## Adding Custom LLM Providers

### 1. Modify rag/generator.py

```python
from anthropic import AsyncAnthropic  # For Claude

class AnswerGenerator:
    def __init__(self, api_key: str = None, model: str = None):
        # Use Claude instead of Groq
        self.client = AsyncAnthropic(api_key=api_key)
        self.model = "claude-3-opus-20240229"

    async def generate(self, question: str, chunks: List[Dict[str, Any]]) -> str:
        # Implementation for Claude
        message = await self.client.messages.create(
            model=self.model,
            messages=[{"role": "user", "content": user_message}],
            max_tokens=1024,
        )
        return message.content[0].text
```

## Adding New File Format Support

### 1. Add loader to rag/ingestion.py

```python
@staticmethod
def load_epub(file_path: str) -> List[Dict[str, Any]]:
    """Load and extract text from EPUB file."""
    try:
        import epub_loader  # Your EPUB library
        pages = []
        
        for page_num, page_text in epub_loader.load(file_path):
            pages.append({
                "page_number": page_num,
                "text": page_text,
                "filename": os.path.basename(file_path),
                "source_path": file_path,
            })
        
        return pages
    except Exception as e:
        logger.error(f"Error loading EPUB {file_path}: {str(e)}")
        return []

# Add to load_document method
def load_document(self, file_path: str) -> List[Dict[str, Any]]:
    file_ext = Path(file_path).suffix.lower()
    
    if file_ext == ".epub":
        return self.load_epub(file_path)
    # ... rest of code
```

### 2. Register in config.py

```python
SUPPORTED_FILE_TYPES = {".pdf", ".docx", ".txt", ".md", ".epub"}
```

## Adding Custom Reranker

### 1. Create reranker class

```python
from rag.reranker import CrossEncoderReranker

class CustomReranker:
    def __init__(self, model_name: str = "my-custom-reranker"):
        self.model = load_my_model(model_name)
    
    def rerank(self, query: str, chunks: List[Dict]) -> tuple:
        # Your reranking logic
        scores = self.model.score(query, chunks)
        return reranked_chunks, scores
```

### 2. Use in routes.py

```python
from rag.reranker import CustomReranker

# In RAGState
rag_state.reranker = CustomReranker()

# In chat endpoint
reranked_chunks, rerank_scores = rag_state.reranker.rerank(...)
```

## Adding Caching Layer

### 1. Create cache module

```python
# rag/cache.py
from functools import lru_cache
from config import CACHE_TTL_SECONDS

class EmbeddingCache:
    def __init__(self, max_size: int = 1000):
        self.cache = {}
        self.max_size = max_size
    
    def get(self, text: str):
        return self.cache.get(text)
    
    def set(self, text: str, embedding):
        if len(self.cache) >= self.max_size:
            # Remove oldest
            oldest_key = next(iter(self.cache))
            del self.cache[oldest_key]
        self.cache[text] = embedding
```

### 2. Use in embeddings.py

```python
from rag.cache import EmbeddingCache

class EmbeddingGenerator:
    def __init__(self):
        self.cache = EmbeddingCache()
    
    def encode_batch(self, texts: List[str]) -> np.ndarray:
        # Check cache first
        embeddings = []
        to_embed = []
        
        for text in texts:
            cached = self.cache.get(text)
            if cached is not None:
                embeddings.append(cached)
            else:
                to_embed.append(text)
        
        # Only embed uncached texts
        if to_embed:
            new_embeddings = self.model.encode(to_embed)
            for text, emb in zip(to_embed, new_embeddings):
                self.cache.set(text, emb)
```

## Adding Authentication

### 1. Create auth module

```python
# api/auth.py
from fastapi import Depends, HTTPException
from fastapi.security import APIKeyHeader

API_KEY_HEADER = APIKeyHeader(name="X-API-Key")

async def verify_api_key(api_key: str = Depends(API_KEY_HEADER)):
    if api_key != os.getenv("API_KEY"):
        raise HTTPException(status_code=403, detail="Invalid API key")
    return api_key
```

### 2. Use in routes

```python
from api.auth import verify_api_key

@router.post("/chat")
async def chat(
    request: ChatRequest,
    api_key: str = Depends(verify_api_key)
) -> ChatResponse:
    # Route implementation
```

## Adding Database Support

### 1. Store metadata in database

```python
# rag/db.py
from sqlalchemy import create_engine, Column, String, Integer, Float
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

Base = declarative_base()
engine = create_engine("sqlite:///rag.db")

class Chunk(Base):
    __tablename__ = "chunks"
    
    chunk_id = Column(String, primary_key=True)
    filename = Column(String)
    page_number = Column(Integer)
    chunk_text = Column(String)
    embedding = Column(String)  # JSON serialized

Base.metadata.create_all(engine)
```

## Performance Optimization

### 1. Batch Processing

```python
# Increase batch size for faster processing
EMBEDDING_BATCH_SIZE = 200  # Instead of 100
```

### 2. Vector Index Optimization

```python
# Use different FAISS index types
from rag.embeddings import FAISSIndex
import faiss

# HNSW index for faster search
index = faiss.IndexHNSWFlat(embedding_dim, 32)

# GPU-accelerated search (if available)
index = faiss.index_cpu_to_gpu(gpu_resource, index)
```

### 3. Query Optimization

```python
# Reduce number of results to rerank
RERANKING_TOP_K = 3  # Instead of 5

# Reduce hybrid retrieval results
HYBRID_TOP_K = 10  # Instead of 20
```

## Testing

### 1. Unit Tests

```python
# tests/test_custom.py
import pytest

def test_my_custom_feature():
    from my_module import MyFeature
    
    feature = MyFeature()
    result = feature.process()
    
    assert result is not None
    assert len(result) > 0
```

### 2. Integration Tests

```python
# tests/test_integration.py
@pytest.mark.asyncio
async def test_full_pipeline():
    # Load documents
    # Ingest
    # Query
    # Verify results
```

## Monitoring and Logging

### 1. Add custom metrics

```python
# logger_util.py
def log_custom_metric(metric_name: str, value: float):
    with open("logs/metrics.jsonl", "a") as f:
        f.write(json.dumps({
            "timestamp": datetime.now().isoformat(),
            "metric": metric_name,
            "value": value
        }) + "\n")
```

### 2. Custom logging

```python
from logger_util import setup_logger

logger = setup_logger(__name__)
logger.info(f"Custom metric: {value}")
```

## Deployment Customization

### 1. Custom Docker image

```dockerfile
# Dockerfile.custom
FROM python:3.11-slim

WORKDIR /app

# Add your custom dependencies
RUN apt-get install -y custom-lib

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000"]
```

### 2. Custom docker-compose

```yaml
version: '3.8'

services:
  rag-chatbot:
    build:
      context: .
      dockerfile: Dockerfile.custom
    ports:
      - "8000:8000"
    environment:
      - GROQ_API_KEY=${GROQ_API_KEY}
    volumes:
      - ./data:/app/data
      - ./vector_store:/app/vector_store
```

## Contributing

To contribute improvements:

1. Create a new branch
2. Make your changes
3. Add tests
4. Update documentation
5. Submit pull request

## Resources

- [FastAPI Docs](https://fastapi.tiangolo.com/)
- [Sentence Transformers](https://www.sbert.net/)
- [FAISS](https://github.com/facebookresearch/faiss)
- [Groq SDK](https://github.com/groq/groq-python)
- [Streamlit Docs](https://docs.streamlit.io/)
