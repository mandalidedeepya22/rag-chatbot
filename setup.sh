#!/bin/bash
# Setup script for RAG Chatbot

set -e

echo "🤖 RAG Chatbot Setup Script"
echo "================================"
echo ""

# Check Python version
echo "✓ Checking Python version..."
PYTHON_VERSION=$(python3 --version 2>&1 | awk '{print $2}')
echo "  Python version: $PYTHON_VERSION"

# Create virtual environment
echo ""
echo "✓ Creating virtual environment..."
python3 -m venv venv
source venv/bin/activate

# Upgrade pip
echo ""
echo "✓ Upgrading pip..."
pip install --upgrade pip setuptools wheel

# Install dependencies
echo ""
echo "✓ Installing dependencies..."
pip install -r requirements.txt

# Create directories
echo ""
echo "✓ Creating directories..."
mkdir -p data/documents
mkdir -p data/processed
mkdir -p vector_store
mkdir -p logs
mkdir -p evaluation

# Create placeholder files
touch data/documents/.gitkeep
touch data/processed/.gitkeep
touch vector_store/.gitkeep
touch logs/.gitkeep

# Copy .env.example to .env if it doesn't exist
if [ ! -f .env ]; then
    echo ""
    echo "✓ Creating .env file..."
    cp .env.example .env
    echo "  ⚠️  IMPORTANT: Edit .env and add your Groq API key!"
    echo "  GROQ_API_KEY=your_key_here"
fi

echo ""
echo "================================"
echo "✅ Setup complete!"
echo ""
echo "Next steps:"
echo "1. Edit .env and add your Groq API key"
echo "2. Add documents to data/documents/"
echo "3. Run: uvicorn app:app --host 0.0.0.0 --port 8000"
echo "4. In another terminal: streamlit run frontend/streamlit_app.py"
echo "5. Open http://localhost:8501"
echo ""
echo "Or use Docker:"
echo "  docker-compose up -d"
echo ""
echo "For more info, see QUICKSTART.md or README.md"
