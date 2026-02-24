# Law Firm RAG Assistant

## Overview
A simple Retrieval-Augmented Generation (RAG) assistant for legal documents with a web-based chat interface. It uses keyword-based retrieval to search through legal documents and answer queries.

## Project Architecture
- `app.py` - Flask web server (main entry point), serves chat UI and API endpoints
- `ralph.py` - Original CLI entry point (interactive and single-query modes)
- `rag_engine.py` - RAG engine with document ingestion, keyword retrieval, and answer generation
- `templates/index.html` - Chat UI template
- `static/style.css` - Styling for the chat interface
- `static/app.js` - Frontend JavaScript for chat interactions
- `data/legal_docs/` - Directory containing `.txt` legal documents for ingestion

## API Endpoints
- `GET /` - Serves the chat UI
- `POST /api/query` - Accepts `{"query": "..."}`, returns `{"answer": "..."}`
- `GET /api/documents` - Returns loaded document info

## How It Works
1. On startup, the server ingests all `.txt` files from `data/legal_docs/`
2. Documents are chunked by paragraph (double newline)
3. Queries are matched using keyword overlap (Jaccard-like similarity)
4. Top matching chunks are returned with source attribution

## Dependencies
- Python 3.12
- Flask (web framework)
- Gunicorn (production WSGI server)

## Deployment
- Development: `python app.py` on port 5000
- Production: `gunicorn --bind=0.0.0.0:5000 --reuse-port` (autoscale)

## Recent Changes
- 2026-02-24: Added web frontend with Flask chat UI
- 2026-02-24: Initial setup in Replit environment
