# Law Firm RAG Assistant

## Overview
An AI-powered legal document assistant with a web-based chat interface. Lawyers can upload documents, get AI-generated summaries, and ask questions about their legal documents. Uses OpenAI (via Replit AI Integrations) for intelligent responses and document analysis.

## Project Architecture
- `app.py` - Flask web server (main entry point), serves chat UI and API endpoints
- `ralph.py` - Original CLI entry point (interactive and single-query modes)
- `rag_engine.py` - RAG engine with document ingestion, keyword retrieval, and AI-powered answer/summary generation
- `templates/index.html` - Chat UI template
- `static/style.css` - Styling for the chat interface
- `static/app.js` - Frontend JavaScript for chat interactions, file upload, and document management
- `data/legal_docs/` - Directory containing `.txt` legal documents (pre-loaded and uploaded)

## API Endpoints
- `GET /` - Serves the chat UI
- `POST /api/query` - Accepts `{"query": "..."}`, returns AI-generated `{"answer": "..."}`
- `POST /api/upload` - File upload (multipart form, .txt files), returns upload status
- `POST /api/summarize` - Accepts `{"filename": "..."}`, returns AI-generated `{"summary": "..."}`
- `GET /api/documents` - Returns loaded document names and chunk count

## How It Works
1. On startup, the server ingests all `.txt` files from `data/legal_docs/`
2. Lawyers can upload additional .txt documents via the UI
3. Documents are chunked by paragraph for retrieval
4. Questions use keyword retrieval to find relevant chunks, then AI generates a precise answer
5. Summaries use AI to analyze the full document and produce structured overviews

## Dependencies
- Python 3.12
- Flask (web framework)
- OpenAI (via Replit AI Integrations - no API key needed)
- Gunicorn (production WSGI server)

## Environment Variables
- `AI_INTEGRATIONS_OPENAI_BASE_URL` - OpenAI API base URL (set by Replit)
- `AI_INTEGRATIONS_OPENAI_API_KEY` - OpenAI API key (set by Replit)

## Deployment
- Development: `python app.py` on port 5000
- Production: `gunicorn --bind=0.0.0.0:5000 --reuse-port app:app` (autoscale)

## Recent Changes
- 2026-02-24: Added document upload, AI summarization, and AI-powered Q&A
- 2026-02-24: Added web frontend with Flask chat UI
- 2026-02-24: Initial setup in Replit environment
