# Hybrid RAG Chatbot

A production-ready Retrieval-Augmented Generation (RAG) chatbot built with Python, FastAPI, Groq API, local embeddings, FAISS, and BM25.

## Features

- **Hybrid Retrieval**: Combines dense retrieval (FAISS + embeddings) and sparse retrieval (BM25)
- **Score Normalization**: Min-Max scaling for fair score comparison
- **Weighted Score Fusion**: Configurable weights for dense and BM25 scores
- **Cross-Encoder Reranking**: Re-ranks top-20 results to top-5 using MS MARCO reranker
- **Local Embeddings**: Uses BAAI/bge-large-en-v1.5 for local inference (no external APIs)
- **Groq LLM Integration**: Uses Llama 3.3 70B via Groq API for fast answer generation
- **Source Citations**: Automatically includes source citations with every answer
- **Multiple File Formats**: Supports PDF, DOCX, TXT, and Markdown files
- **Async Processing**: Concurrent document ingestion and async answer generation
- **Production-Ready**: Comprehensive error handling, logging, rate limiting, and monitoring
- **Dockerized**: Complete Docker and Docker Compose support

## Tech Stack

### Backend
- Python 3.11+
- FastAPI
- LangChain
- Groq Python SDK
- FAISS (IndexFlatIP)
- Rank-BM25
- SentenceTransformers
- scikit-learn
- slowapi
- python-dotenv

### Frontend
- Streamlit

### Infrastructure
- Docker
- Docker Compose

## Models

| Component | Model | Provider |
|-----------|-------|----------|
| LLM | llama-3.3-70b-versatile | Groq |
| Embeddings | BAAI/bge-large-en-v1.5 | Hugging Face (local) |
| Reranker | cross-encoder/ms-marco-MiniLM-L-6-v2 | Hugging Face (local) |

## Project Structure

```
RAG-chatbot/
├── app.py                          # Main FastAPI application
├── config.py                       # Configuration management
├── logger_util.py                  # Logging utilities
│
├── api/
│   ├── __init__.py
│   └── routes.py                   # API endpoints (ingest, chat, health)
│
├── rag/
│   ├── __init__.py
│   ├── ingestion.py               # Document loading (PDF, DOCX, TXT, Markdown)
│   ├── chunking.py                # Text chunking with metadata
│   ├── embeddings.py              # FAISS vector store & embeddings
│   ├── bm25.py                    # BM25 sparse retrieval
│   ├── hybrid_retriever.py        # Hybrid retrieval with score fusion
│   ├── reranker.py                # Cross-encoder reranking
│   └── generator.py               # Answer generation with citations
│
├── evaluation/
│   ├── __init__.py
│   ├── retrieval_eval.py          # Retrieval evaluation (Recall, MRR, nDCG)
│   └── ragas_eval.py              # RAGAS metrics evaluation
│
├── tests/
│   ├── __init__.py
│   ├── test_ingestion.py          # Ingestion tests
│   └── test_api.py                # API endpoint tests
│
├── scripts/
│   ├── __init__.py
│   └── generate_qa_dataset.py     # QA dataset generation
│
├── frontend/
│   └── streamlit_app.py           # Streamlit UI
│
├── data/
│   ├── documents/                 # Input documents
│   └── processed/
│       ├── chunks_metadata.json   # Chunk metadata
│       └── bm25_index.pkl         # BM25 index
│
├── vector_store/
│   └── faiss.index                # FAISS index
│
├── logs/                          # Application logs
│   ├── RAG-Chatbot_*.log
│   ├── query_analytics.jsonl      # Query metrics
│   └── *.py_*.log
│
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── .env                           # Environment variables (API keys)
├── .env.example                   # Example environment file
└── README.md
```

## Installation

### Prerequisites
- Python 3.11 or higher
- Groq API key (get it at https://console.groq.com)
- 4GB+ RAM (for embedding models)

### Local Setup

1. **Clone the repository**
```bash
cd RAG-chatbot
```

2. **Create virtual environment**
```bash
python -m venv venv

# On Windows
venv\Scripts\activate

# On macOS/Linux
source venv/bin/activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Configure environment**
```bash
# Copy example env file
cp .env.example .env

# Edit .env and add your Groq API key
# GROQ_API_KEY=your_groq_api_key_here
```

### Docker Setup

1. **Build images**
```bash
docker-compose build
```

2. **Add your Groq API key to .env**
```bash
GROQ_API_KEY=your_groq_api_key_here
```

3. **Start services**
```bash
docker-compose up -d
```

## Configuration

Edit `config.py` to customize:

```python
# Chunking
CHUNK_SIZE = 500
CHUNK_OVERLAP = 100

# Retrieval
DENSE_TOP_K = 20
BM25_TOP_K = 20
RERANKING_TOP_K = 5
DENSE_WEIGHT = 0.6
BM25_WEIGHT = 0.4

# Rate Limiting
RATE_LIMIT_REQUESTS = 10
RATE_LIMIT_PERIOD = 60  # seconds
```

## Usage

### 1. Add Documents

Place your documents in `data/documents/`:
- PDF files: `*.pdf`
- DOCX files: `*.docx`
- Text files: `*.txt`
- Markdown files: `*.md`

Supported: 50+ documents

### 2. Ingest Documents

#### Using API
```bash
curl -X POST http://localhost:8000/ingest
```

#### Using Streamlit UI
1. Go to http://localhost:8501
2. Click "🔄 Ingest Documents"

### 3. Ask Questions

#### Using API
```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"question": "What is the refund policy?"}'
```

#### Using Streamlit UI
1. Type your question in the chat box
2. Click "Send ➤"

## API Documentation

### Endpoints

#### POST /ingest
Ingest documents from `data/documents/` directory.

**Response:**
```json
{
  "status": "success",
  "documents": 50,
  "chunks": 800
}
```

#### POST /chat
Ask a question and get an answer with sources.

**Request:**
```json
{
  "question": "What is the refund policy?"
}
```

**Response:**
```json
{
  "answer": "The refund period is 30 days...\n\nSources:\n[1] RefundPolicy.pdf (Page 3)\n[2] FAQ.md",
  "sources": [
    {
      "index": 1,
      "filename": "RefundPolicy.pdf",
      "page_number": 3,
      "source_path": "/path/to/RefundPolicy.pdf"
    },
    {
      "index": 2,
      "filename": "FAQ.md",
      "page_number": 1,
      "source_path": "/path/to/FAQ.md"
    }
  ]
}
```

#### GET /health
Health check endpoint with system metrics.

**Response:**
```json
{
  "status": "healthy",
  "documents": 50,
  "chunks": 800,
  "index_size": 800,
  "avg_latency_ms": 120,
  "successful_queries": 150,
  "failed_queries": 2
}
```

## Performance Metrics

### Targets
- Corpus Size: 50–500 documents
- Retrieval Latency: < 500 ms
- End-to-End Response: < 5 seconds
- Concurrent Users: 10+
- Memory Usage: < 4 GB RAM

### Monitoring

Query analytics are logged to `logs/query_analytics.jsonl`:
```json
{
  "timestamp": "2024-01-15T10:30:00.000000",
  "query": "What is machine learning?",
  "retrieved_chunk_ids": ["chunk-1", "chunk-2", ...],
  "dense_scores": [0.85, 0.72, ...],
  "bm25_scores": [0.90, 0.65, ...],
  "hybrid_scores": [0.87, 0.69, ...],
  "rerank_scores": [0.92, 0.81, 0.73, 0.65, 0.58],
  "latency_ms": 245
}
```

## Evaluation

### Retrieval Evaluation

```bash
python -c "
import asyncio
from evaluation.retrieval_eval import RetrievalEvaluator
from rag.chunking import ChunkProcessor
from rag.ingestion import DocumentIngester

# Load data
chunk_processor = ChunkProcessor()
metadata = chunk_processor.load_metadata()

# Evaluate
evaluator = RetrievalEvaluator()
report = evaluator.evaluate_retrieval(
    qa_dataset,  # Your QA dataset
    retrieval_function  # Your retrieval function
)
evaluator.save_report(report)
"
```

### RAGAS Evaluation

```bash
python -c "
import asyncio
from evaluation.ragas_eval import RAGASEvaluator

evaluator = RAGASEvaluator()
report = asyncio.run(evaluator.evaluate_dataset(
    qa_dataset,
    retrieval_function,
    generation_function
))
evaluator.save_report(report)
"
```

### Generate QA Dataset

```bash
python scripts/generate_qa_dataset.py
```

## Testing

Run unit tests:

```bash
# All tests
pytest tests/ -v

# Specific test file
pytest tests/test_ingestion.py -v

# With coverage
pytest tests/ --cov=. --cov-report=html
```

Test coverage targets: ≥ 80%

## Logging

Logs are stored in `logs/` directory:

- `RAG-Chatbot_*.log`: Application logs
- `query_analytics.jsonl`: Query metrics
- `*.py_*.log`: Module-specific logs

## Error Handling

The system handles:
- Missing API keys ❌ → 500 error with descriptive message
- Empty vector store ❌ → 422 error, prompt to ingest documents
- Missing indexes ❌ → 422 error, prompt to ingest documents
- Corrupt files ⚠️ → Logged as warning, skipped
- Unsupported files ⚠️ → Logged as warning, skipped
- Groq timeout ❌ → Retries with exponential backoff
- Embedding failures ❌ → Retries with exponential backoff
- Rate limiting ❌ → 429 error

## Deployment

### AWS EC2

1. **Launch EC2 instance** (Ubuntu 22.04, t3.xlarge or larger)
2. **SSH into instance**
```bash
ssh -i key.pem ubuntu@<instance-ip>
```

3. **Install Docker**
```bash
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh
```

4. **Clone repository**
```bash
git clone <repo-url>
cd RAG-chatbot
```

5. **Set environment variables**
```bash
echo "GROQ_API_KEY=your_key" > .env
```

6. **Start with Docker Compose**
```bash
docker-compose up -d
```

7. **Access services**
- API: `http://<instance-ip>:8000/docs`
- UI: `http://<instance-ip>:8501`

### Azure VM

1. **Create VM** (Ubuntu 22.04, D4s_v3 or larger)
2. **Configure Network Security Group**
   - Allow inbound: 8000 (FastAPI), 8501 (Streamlit), 22 (SSH)
3. **SSH and deploy** (same steps as AWS)

### Google Compute Engine

1. **Create VM** (Ubuntu 22.04, n1-standard-4 or larger)
2. **Configure Firewall Rules**
   - Allow: tcp:8000, tcp:8501, tcp:22
3. **SSH and deploy** (same steps as AWS)

## Troubleshooting

### Issue: "GROQ_API_KEY not set"
**Solution:** 
```bash
# Add to .env file
GROQ_API_KEY=your_groq_api_key_here
```

### Issue: Indexes not found after ingestion
**Solution:** 
Check that `data/documents/` contains files and documents are being loaded:
```bash
# View documents
ls -la data/documents/

# Check logs
tail -f logs/RAG-Chatbot_*.log
```

### Issue: Out of memory during embedding
**Solution:** 
Reduce batch size in `config.py`:
```python
EMBEDDING_BATCH_SIZE = 50  # instead of 100
```

### Issue: Slow retrieval
**Solution:** 
- Reduce `HYBRID_TOP_K` in `config.py`
- Use fewer documents
- Increase chunk size to reduce total chunks

### Issue: Docker container won't start
**Solution:** 
```bash
# Check logs
docker-compose logs -f fastapi-backend

# Rebuild
docker-compose build --no-cache
docker-compose up -d
```

## API Examples

### Ingest Documents
```bash
curl -X POST http://localhost:8000/ingest
```

### Ask Question
```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{
    "question": "What is the company policy on remote work?"
  }'
```

### Check Health
```bash
curl http://localhost:8000/health
```

### View API Docs
```
http://localhost:8000/docs
```

## Contributing

To extend or modify:

1. **Add custom embeddings model**
   - Edit `config.py`: `EMBEDDING_MODEL`
   - Models: https://huggingface.co/models?task=sentence-similarity

2. **Add custom LLM**
   - Edit `rag/generator.py`: Initialize different provider
   - Supported: Groq, OpenRouter, HuggingFace, etc.

3. **Add new file format**
   - Add loader in `rag/ingestion.py`
   - Register in `config.py`: `SUPPORTED_FILE_TYPES`

## License

MIT

## Support

For issues, questions, or suggestions:
1. Check the troubleshooting section
2. Review logs in `logs/` directory
3. Check API documentation at `/docs`

## Performance Tips

1. **Batch ingest large documents**: Split very large files
2. **Adjust chunk size**: Smaller = more chunks = slower retrieval
3. **Cache results**: Use built-in LRU cache for embeddings
4. **Monitor latency**: Check `logs/query_analytics.jsonl`
5. **Scale horizontally**: Use multiple instances with load balancer

## Citation Format

Every answer includes source citations:
```
[1] RefundPolicy.pdf (Page 3)
[2] FAQ.md (Page 1)
```

## Version

Current version: 1.0.0

**Built with:**
- Python 3.11
- FastAPI 0.104.1
- Streamlit 1.29.0
- FAISS 1.7.4
- Groq SDK 0.4.2
