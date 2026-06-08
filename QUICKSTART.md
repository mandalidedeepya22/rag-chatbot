# Quick Start Guide

Get the RAG Chatbot up and running in 5 minutes!

## Prerequisites

- Python 3.11+ or Docker
- Groq API key (get at https://console.groq.com)
- 4GB+ RAM
- Internet connection

## Option 1: Local Setup (5 minutes)

### Step 1: Clone & Setup
```bash
git clone <repo-url>
cd RAG-chatbot
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### Step 2: Configure
```bash
cp .env.example .env
# Edit .env and add your Groq API key
# GROQ_API_KEY=your_key_here
```

### Step 3: Add Documents
```bash
# Place documents in data/documents/
cp your_documents/*.pdf data/documents/
cp your_documents/*.docx data/documents/
```

### Step 4: Run
```bash
# Terminal 1: Backend
uvicorn app:app --host 0.0.0.0 --port 8000

# Terminal 2: Frontend
streamlit run frontend/streamlit_app.py --server.port=8501
```

### Step 5: Use
- UI: http://localhost:8501
- API Docs: http://localhost:8000/docs

## Option 2: Docker Setup (3 minutes)

### Step 1: Prepare
```bash
git clone <repo-url>
cd RAG-chatbot
cp .env.example .env
# Edit .env with your Groq API key
```

### Step 2: Run
```bash
docker-compose up -d
```

### Step 3: Use
- UI: http://localhost:8501
- API: http://localhost:8000

## Option 3: Cloud Deployment (10 minutes)

### AWS EC2
```bash
# 1. Launch EC2 (t3.xlarge, Ubuntu 22.04)
# 2. SSH: ssh -i key.pem ubuntu@<ip>
# 3. Install Docker: curl https://get.docker.com | sh
# 4. Clone and deploy: git clone <url> && cd RAG-chatbot
# 5. Configure: cp .env.example .env && nano .env
# 6. Deploy: docker-compose up -d
# 7. Access: http://<ip>:8501
```

### Azure VM / GCE
```bash
# Same as AWS steps 2-7
```

## First Use

1. **Ingest Documents**
   - Click "🔄 Ingest Documents" in UI
   - Or: `curl -X POST http://localhost:8000/ingest`

2. **Ask Questions**
   - Type in chat interface
   - Or: 
```bash
curl -X POST http://localhost:8000/chat \
  -d '{"question": "Your question?"}' \
  -H "Content-Type: application/json"
```

3. **Check Health**
   - API: GET http://localhost:8000/health
   - UI: Click "🔍 Check Health"

## Common Issues

| Issue | Solution |
|-------|----------|
| `GROQ_API_KEY not set` | Add key to `.env` file |
| Port 8000 already in use | Change port: `uvicorn app:app --port 8001` |
| Out of memory | Reduce `EMBEDDING_BATCH_SIZE` in `config.py` |
| No documents ingested | Check `data/documents/` has files |
| Slow response | Reduce `HYBRID_TOP_K` or use fewer documents |

## Next Steps

1. **Read Documentation**
   - [README.md](README.md) - Full documentation
   - [API_EXAMPLES.md](API_EXAMPLES.md) - API examples
   - [DEPLOYMENT.md](DEPLOYMENT.md) - Deployment guide

2. **Add More Documents**
   - Supported: PDF, DOCX, TXT, Markdown
   - Recommended: 50-500 documents

3. **Configure Settings**
   - Edit [config.py](config.py) for customization
   - Adjust chunk size, weights, thresholds

4. **Monitor Performance**
   - Check [logs/query_analytics.jsonl](logs/query_analytics.jsonl)
   - Run `curl http://localhost:8000/health`

5. **Scale for Production**
   - See [DEPLOYMENT.md](DEPLOYMENT.md)
   - Configure load balancer
   - Set up monitoring

## API Endpoints

| Method | Endpoint | Purpose |
|--------|----------|---------|
| POST | `/ingest` | Ingest documents |
| POST | `/chat` | Ask questions |
| GET | `/health` | System status |
| GET | `/docs` | API documentation |

## Performance Expectations

- **Ingestion**: ~5-10 seconds per document
- **Retrieval**: ~200-500ms per query
- **Full Response**: ~2-5 seconds
- **Memory**: 3-4GB RAM with 50-100 documents

## Support

**Still having issues?**

1. Check logs: `docker-compose logs -f` or `logs/RAG-Chatbot_*.log`
2. Verify setup: `curl http://localhost:8000/health`
3. Read docs: [README.md](README.md)
4. Review errors: Check console output

## Architecture Overview

```
User Query
    ↓
Query Embedding (Local: BGE Model)
    ↓
Dense Retrieval (FAISS) + Sparse Retrieval (BM25)
    ↓
Score Normalization & Fusion (0.6 dense + 0.4 BM25)
    ↓
Reranking (Cross-Encoder: Top 20 → Top 5)
    ↓
Context Preparation
    ↓
Answer Generation (Groq: Llama 3.3 70B)
    ↓
Citation Formatting
    ↓
Answer with Sources
```

## What's Included

✅ **Document Processing**
- PDF, DOCX, TXT, Markdown support
- Automatic chunking (500 tokens, 100 overlap)
- Metadata extraction

✅ **Retrieval**
- Dense (FAISS + BAAI embeddings)
- Sparse (BM25)
- Hybrid fusion with normalization

✅ **Reranking**
- Cross-encoder (MS MARCO)
- Top-5 results

✅ **Generation**
- Groq LLM integration
- Async processing
- Automatic citations

✅ **Monitoring**
- Query analytics
- Performance metrics
- Error logging

✅ **Production Ready**
- Rate limiting
- Error handling
- Docker deployment
- Health checks

## Next Steps After Setup

1. **Load Your Documents**
   ```bash
   # Copy your documents
   cp /path/to/docs/* data/documents/
   
   # Ingest
   curl -X POST http://localhost:8000/ingest
   ```

2. **Ask Questions**
   ```bash
   curl -X POST http://localhost:8000/chat \
     -d '{"question": "What is X?"}' \
     -H "Content-Type: application/json"
   ```

3. **Monitor Performance**
   ```bash
   # Check health
   curl http://localhost:8000/health
   
   # View logs
   tail -f logs/query_analytics.jsonl | jq .
   ```

4. **Scale Up**
   - Add more documents
   - Adjust configuration
   - Deploy to cloud
   - Set up monitoring

---

**Congratulations! Your RAG Chatbot is ready to use! 🚀**
