@echo off
REM Setup script for RAG Chatbot (Windows)

echo.
echo 🤖 RAG Chatbot Setup Script (Windows)
echo ====================================
echo.

REM Check Python version
echo ✓ Checking Python version...
python --version
echo.

REM Create virtual environment
echo ✓ Creating virtual environment...
python -m venv venv
call venv\Scripts\activate.bat

REM Upgrade pip
echo.
echo ✓ Upgrading pip...
python -m pip install --upgrade pip setuptools wheel

REM Install dependencies
echo.
echo ✓ Installing dependencies...
pip install -r requirements.txt

REM Create directories
echo.
echo ✓ Creating directories...
if not exist "data\documents" mkdir data\documents
if not exist "data\processed" mkdir data\processed
if not exist "vector_store" mkdir vector_store
if not exist "logs" mkdir logs
if not exist "evaluation" mkdir evaluation

REM Create placeholder files
type nul > data\documents\.gitkeep
type nul > data\processed\.gitkeep
type nul > vector_store\.gitkeep
type nul > logs\.gitkeep

REM Copy .env.example to .env if it doesn't exist
if not exist ".env" (
    echo.
    echo ✓ Creating .env file...
    copy .env.example .env
    echo ⚠️  IMPORTANT: Edit .env and add your Groq API key!
    echo GROQ_API_KEY=your_key_here
)

echo.
echo ====================================
echo ✅ Setup complete!
echo.
echo Next steps:
echo 1. Edit .env and add your Groq API key
echo 2. Add documents to data\documents\
echo 3. Run: uvicorn app:app --host 0.0.0.0 --port 8000
echo 4. In another terminal: streamlit run frontend\streamlit_app.py
echo 5. Open http://localhost:8501
echo.
echo Or use Docker:
echo   docker-compose up -d
echo.
echo For more info, see QUICKSTART.md or README.md
echo.
pause
