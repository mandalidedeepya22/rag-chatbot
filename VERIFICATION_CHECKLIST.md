# Verification Checklist

Use this checklist to verify your RAG Chatbot installation is complete and working correctly.

## Pre-Installation ✅

- [ ] Python 3.11+ installed: `python --version`
- [ ] Groq API key obtained from https://console.groq.com
- [ ] Git installed (for cloning): `git --version`
- [ ] Docker installed (for containerized deployment): `docker --version`

## Installation Verification

### Option 1: Local Setup

```bash
# Verify virtual environment
[ ] source venv/bin/activate  # Windows: venv\Scripts\activate
[ ] which python  # Should show venv path

# Verify dependencies
[ ] pip list | grep fastapi
[ ] pip list | grep groq
[ ] pip list | grep faiss
[ ] pip list | grep rank-bm25
[ ] pip list | grep sentence-transformers
[ ] pip list | grep streamlit
```

### Option 2: Docker Setup

```bash
# Verify Docker
[ ] docker --version
[ ] docker-compose --version
[ ] docker ps  # Should show running containers
```

## Configuration Verification

```bash
# Verify .env file
[ ] .env file exists
[ ] .env contains GROQ_API_KEY
[ ] API key is valid (starts with gsk_)

# Test API key
[ ] python -c "from config import GROQ_API_KEY; print('✓ API Key loaded')"
```

## File Structure Verification

```bash
[ ] app.py exists
[ ] api/routes.py exists
[ ] rag/ directory with modules:
    [ ] rag/ingestion.py
    [ ] rag/chunking.py
    [ ] rag/embeddings.py
    [ ] rag/bm25.py
    [ ] rag/hybrid_retriever.py
    [ ] rag/reranker.py
    [ ] rag/generator.py
[ ] tests/ directory with test files
[ ] frontend/streamlit_app.py exists
[ ] requirements.txt exists
[ ] README.md exists
[ ] docker-compose.yml exists
```

## Backend Startup Verification

```bash
# Start backend
[ ] uvicorn app:app --port 8000

# In another terminal, test endpoints
[ ] curl http://localhost:8000/
# Expected: {"message": "Hybrid RAG Chatbot API", ...}

[ ] curl http://localhost:8000/health
# Expected: {"status": "healthy", "documents": 0, ...}

[ ] curl -X POST http://localhost:8000/docs
# Should show Swagger UI at http://localhost:8000/docs
```

## Frontend Startup Verification

```bash
# Start frontend (in new terminal)
[ ] streamlit run frontend/streamlit_app.py

# Access frontend
[ ] http://localhost:8501 loads
[ ] Chat interface is visible
[ ] "🔄 Ingest Documents" button visible
[ ] "💚 System Status" panel visible
```

## Document Ingestion Verification

```bash
# Add sample documents
[ ] Create data/documents/ directory (if not exists)
[ ] Add sample documents (PDF, DOCX, TXT, or MD)
[ ] At least 1 document in data/documents/

# Verify ingestion
[ ] Click "🔄 Ingest Documents" in Streamlit UI
   OR
[ ] curl -X POST http://localhost:8000/ingest

# Check results
[ ] logs/RAG-Chatbot_*.log shows ingestion messages
[ ] data/processed/chunks_metadata.json created
[ ] data/processed/bm25_index.pkl created
[ ] vector_store/faiss.index created

# Verify ingestion success
[ ] curl http://localhost:8000/health
# Expected: documents > 0, chunks > 0
```

## Chat Functionality Verification

```bash
# Test chat endpoint
[ ] curl -X POST http://localhost:8000/chat \
     -H "Content-Type: application/json" \
     -d '{"question": "What is in the documents?"}'

# Should return:
# - "answer": some text
# - "sources": list of sources

# Test Streamlit UI
[ ] Type question in Streamlit chat box
[ ] Click "Send ➤"
[ ] Answer appears with sources
[ ] Citations show filenames and page numbers
```

## Logging Verification

```bash
# Check application logs
[ ] tail -f logs/RAG-Chatbot_*.log
[ ] Log entries show timestamps, level, message

# Check query analytics
[ ] tail logs/query_analytics.jsonl
[ ] Each line is valid JSON
[ ] Contains: query, dense_scores, bm25_scores, hybrid_scores, etc.
```

## Performance Verification

```bash
# Check latency
[ ] curl http://localhost:8000/health
[ ] avg_latency_ms is reasonable (<1000ms)

# Monitor memory
[ ] Local: top or Task Manager shows <4GB usage
[ ] Docker: docker stats shows reasonable memory
```

## Docker Verification

```bash
# If using Docker Compose
[ ] docker-compose ps
# Expected: fastapi-backend and streamlit-frontend running

[ ] docker-compose logs fastapi-backend
# Should show "Application startup complete"

[ ] docker-compose logs streamlit-frontend
# Should show "You can now view your Streamlit app"

# Test services
[ ] curl http://localhost:8000/health
[ ] Open http://localhost:8501
```

## Rate Limiting Verification

```bash
# Test rate limiting
[ ] for i in {1..15}; do curl http://localhost:8000/health; done
# Last 5 requests should get 429 Too Many Requests

# Verify limit works
[ ] Wait 60 seconds
[ ] curl http://localhost:8000/health  # Should work again
```

## Error Handling Verification

```bash
# Test missing API key error
[ ] Rename .env temporarily
[ ] python app:app should fail with "GROQ_API_KEY not set"
[ ] Restore .env

# Test empty index error
[ ] rm -f data/processed/* vector_store/*
[ ] curl -X POST http://localhost:8000/chat -d '{"question": "test"}'
# Expected: 422 error "Indexes not loaded"
```

## Testing Verification

```bash
# Run unit tests
[ ] pytest tests/ -v
# All tests should pass

# Run specific test
[ ] pytest tests/test_api.py -v

# Check coverage
[ ] pytest tests/ --cov=. --cov-report=html
[ ] coverage/index.html shows ≥80% coverage
```

## Models Verification

```bash
# Verify models are loaded
[ ] Check first chat request takes longer (model loading)
[ ] python -c "from rag.embeddings import EmbeddingGenerator; g = EmbeddingGenerator(); print('✓ Embedding model loaded')"
[ ] python -c "from rag.reranker import CrossEncoderReranker; r = CrossEncoderReranker(); print('✓ Reranker model loaded')"
```

## API Documentation Verification

```bash
# Access Swagger UI
[ ] http://localhost:8000/docs loads
[ ] Shows all endpoints: /ingest, /chat, /health
[ ] Can execute endpoints from Swagger UI

# ReDoc alternative
[ ] http://localhost:8000/redoc loads
```

## Deployment Verification

### Local Deployment
```bash
[ ] Application runs without Docker
[ ] All endpoints accessible
[ ] Performance is acceptable
[ ] Logs are generated
```

### Docker Deployment
```bash
[ ] docker-compose up -d builds successfully
[ ] All services start without errors
[ ] Health checks pass
[ ] Endpoints accessible on configured ports
[ ] Volumes are properly mounted
[ ] Environment variables loaded correctly
[ ] Services restart after stop
```

## Security Verification

```bash
# Verify API key is not exposed
[ ] grep -r "gsk_" . --exclude-dir=.git --exclude-dir=venv
# Should not find API key in code files

# Verify .env is git-ignored
[ ] git check-ignore .env
# Should return: .env

# Verify CORS is configured
[ ] Check app.py has CORSMiddleware
```

## Final System Check

```bash
# Overall health
[ ] http://localhost:8000/health returns:
    [ ] status: "healthy"
    [ ] documents: > 0
    [ ] chunks: > 0
    [ ] index_size: > 0
    [ ] avg_latency_ms: reasonable
    [ ] successful_queries: tracked
    [ ] failed_queries: tracked

# Complete workflow
[ ] Document ingestion: ✅
[ ] Query processing: ✅
[ ] Answer generation: ✅
[ ] Citation formatting: ✅
[ ] Performance: ✅
[ ] Monitoring: ✅
```

## Troubleshooting Checklist

If something doesn't work:

- [ ] Check logs: `tail -f logs/RAG-Chatbot_*.log`
- [ ] Verify .env: `cat .env | grep GROQ_API_KEY`
- [ ] Test API: `curl http://localhost:8000/health`
- [ ] Check ports: `lsof -i :8000` (Mac/Linux) or `netstat -ano` (Windows)
- [ ] Verify documents: `ls -la data/documents/`
- [ ] Check Docker: `docker-compose ps`, `docker-compose logs`
- [ ] Review README.md troubleshooting section
- [ ] Check DEVELOPMENT.md for customization issues

## Sign-Off

Once all checks are complete:

✅ **Hybrid RAG Chatbot is Ready for Use!**

### Verified Components:
- [ ] Backend API
- [ ] Frontend UI
- [ ] Document Ingestion
- [ ] Hybrid Retrieval
- [ ] Answer Generation
- [ ] Error Handling
- [ ] Logging & Monitoring
- [ ] Docker Deployment

### Ready for:
- [ ] Local Development
- [ ] Production Deployment
- [ ] Cloud Hosting
- [ ] Scaling
- [ ] Customization

---

**Date Verified:** _____________

**Verified By:** _____________

**Notes:** _________________________________________________

---

For issues or questions, see:
- README.md - Full documentation
- QUICKSTART.md - Quick start guide
- DEPLOYMENT.md - Deployment instructions
- DEVELOPMENT.md - Extension guide
