"""
API REQUEST EXAMPLES for RAG Chatbot

This file contains cURL and Python examples for all API endpoints.
"""

# ============================================================================
# 1. INGEST DOCUMENTS
# ============================================================================

# CURL
curl -X POST http://localhost:8000/ingest \
  -H "Content-Type: application/json"

# Python
import requests

response = requests.post("http://localhost:8000/ingest")
print(response.json())

# Expected Response:
# {
#   "status": "success",
#   "documents": 50,
#   "chunks": 800
# }


# ============================================================================
# 2. CHAT / ASK QUESTION
# ============================================================================

# CURL
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{
    "question": "What is the company refund policy?"
  }'

# Python
import requests

response = requests.post(
    "http://localhost:8000/chat",
    json={"question": "What is the company refund policy?"}
)
print(response.json())

# Expected Response:
# {
#   "answer": "The refund period is 30 days from the date of purchase...\n\nSources:\n[1] RefundPolicy.pdf (Page 3)\n[2] FAQ.md (Page 1)",
#   "sources": [
#     {
#       "index": 1,
#       "filename": "RefundPolicy.pdf",
#       "page_number": 3,
#       "source_path": "/path/to/RefundPolicy.pdf"
#     },
#     {
#       "index": 2,
#       "filename": "FAQ.md",
#       "page_number": 1,
#       "source_path": "/path/to/FAQ.md"
#     }
#   ]
# }


# ============================================================================
# 3. HEALTH CHECK
# ============================================================================

# CURL
curl http://localhost:8000/health

# Python
import requests

response = requests.get("http://localhost:8000/health")
print(response.json())

# Expected Response:
# {
#   "status": "healthy",
#   "documents": 50,
#   "chunks": 800,
#   "index_size": 800,
#   "avg_latency_ms": 120.5,
#   "successful_queries": 150,
#   "failed_queries": 2
# }


# ============================================================================
# 4. VIEW API DOCUMENTATION
# ============================================================================

# Open in browser:
# http://localhost:8000/docs

# Swagger UI will be available with all endpoints documented


# ============================================================================
# 5. PYTHON CLIENT EXAMPLE
# ============================================================================

import requests
import json
from typing import Dict, Any, List

class RAGChatbotClient:
    """Python client for RAG Chatbot API."""
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url
    
    def ingest_documents(self) -> Dict[str, Any]:
        """Ingest documents."""
        response = requests.post(f"{self.base_url}/ingest")
        response.raise_for_status()
        return response.json()
    
    def ask_question(self, question: str) -> Dict[str, Any]:
        """Ask a question."""
        response = requests.post(
            f"{self.base_url}/chat",
            json={"question": question}
        )
        response.raise_for_status()
        return response.json()
    
    def get_health(self) -> Dict[str, Any]:
        """Get health status."""
        response = requests.get(f"{self.base_url}/health")
        response.raise_for_status()
        return response.json()


# Usage Example
if __name__ == "__main__":
    client = RAGChatbotClient()
    
    # Ingest documents
    print("Ingesting documents...")
    result = client.ingest_documents()
    print(f"Ingested {result['documents']} documents with {result['chunks']} chunks")
    
    # Ask question
    print("\nAsking question...")
    answer = client.ask_question("What is the refund policy?")
    print(f"Answer: {answer['answer']}")
    print(f"Sources: {answer['sources']}")
    
    # Check health
    print("\nChecking health...")
    health = client.get_health()
    print(f"Status: {health['status']}")
    print(f"Avg Latency: {health['avg_latency_ms']:.2f}ms")


# ============================================================================
# 6. BATCH QUERY EXAMPLE
# ============================================================================

import asyncio
import aiohttp
from typing import List

async def batch_query(questions: List[str]) -> List[Dict[str, Any]]:
    """Send multiple questions concurrently."""
    async with aiohttp.ClientSession() as session:
        tasks = []
        for question in questions:
            task = session.post(
                "http://localhost:8000/chat",
                json={"question": question}
            )
            tasks.append(task)
        
        responses = await asyncio.gather(*tasks)
        results = []
        for response in responses:
            results.append(await response.json())
        
        return results

# Usage
questions = [
    "What is the refund policy?",
    "How do I contact support?",
    "What payment methods are accepted?"
]

results = asyncio.run(batch_query(questions))
for question, result in zip(questions, results):
    print(f"Q: {question}")
    print(f"A: {result['answer']}\n")


# ============================================================================
# 7. STREAMING RESPONSE EXAMPLE (using Server-Sent Events)
# ============================================================================

# Note: Current implementation returns full response.
# For streaming responses, modify app.py to use StreamingResponse:

from fastapi.responses import StreamingResponse
import json

@app.post("/chat-stream")
async def chat_stream(request: ChatRequest):
    async def generate():
        # Generate answer
        answer = await rag_state.answer_generator.generate(
            request.question,
            reranked_chunks,
        )
        
        # Stream response in chunks
        for i in range(0, len(answer), 20):
            chunk = answer[i:i+20]
            yield f"data: {json.dumps({'text': chunk})}\n\n"
            await asyncio.sleep(0.01)
    
    return StreamingResponse(generate(), media_type="text/event-stream")


# ============================================================================
# 8. ERROR HANDLING EXAMPLES
# ============================================================================

import requests

try:
    # Without API key
    response = requests.post("http://localhost:8000/ingest")
    # Returns: 500 Error - GROQ_API_KEY not set
    
    # Without ingestion
    response = requests.post(
        "http://localhost:8000/chat",
        json={"question": "Test?"}
    )
    # Returns: 422 Error - Indexes not loaded
    
    # Rate limit exceeded
    for i in range(15):
        response = requests.post("http://localhost:8000/chat", ...)
    # Returns: 429 Error - Rate limit exceeded
    
except requests.exceptions.RequestException as e:
    print(f"Error: {e}")
