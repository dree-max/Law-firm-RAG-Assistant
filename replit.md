# Law Firm RAG Assistant

## Overview
An AI-powered legal document assistant with a web-based chat interface. Lawyers can upload documents (.txt, .pdf, .docx), get AI-generated summaries, and ask questions about their legal documents. Includes conversation history so previous chats are remembered. Uses OpenAI (via Replit AI Integrations) for intelligent responses and document analysis.

## Project Architecture
- `app.py` - Flask web server (main entry point), serves chat UI and API endpoints
- `ralph.py` - Original CLI entry point (interactive and single-query modes)
- `rag_engine.py` - RAG engine with document ingestion, keyword retrieval, and AI-powered answer/summary generation
- `text_extractor.py` - Extracts text from PDF and Word documents, converts to plain text
- `db.py` - Database layer for conversation history (PostgreSQL)
- `templates/index.html` - Chat UI template
- `static/style.css` - Styling for the chat interface
- `static/app.js` - Frontend JavaScript for chat interactions, file upload, conversation management
- `data/legal_docs/` - Directory containing `.txt` legal documents (pre-loaded and uploaded)

## API Endpoints
- `GET /` - Serves the chat UI
- `POST /api/query` - Accepts `{"query": "...", "conversation_id": ...}`, returns AI-generated answer
- `POST /api/upload` - File upload (multipart form, .txt/.pdf/.docx files), extracts text and indexes
- `POST /api/summarize` - Accepts `{"filename": "...", "conversation_id": ...}`, returns AI summary
- `GET /api/documents` - Returns loaded document names and chunk count
- `GET /api/conversations` - Lists all conversation history
- `GET /api/conversations/<id>` - Gets messages for a specific conversation
- `POST /api/conversations/new` - Creates a new conversation
- `DELETE /api/conversations/<id>` - Deletes a conversation

## How It Works
1. On startup, the server ingests all `.txt` files from `data/legal_docs/`
2. Lawyers can upload .txt, .pdf, or .docx files — PDFs and Word docs are automatically converted to text
3. Documents are chunked by paragraph for retrieval
4. Questions use keyword retrieval to find relevant chunks, then AI generates a precise answer with conversation context
5. Summaries use AI to analyze the full document and produce structured overviews
6. All conversations are saved to PostgreSQL for history and context

## Database
- PostgreSQL (Replit built-in)
- Tables: `conversations`, `messages`
- Stores chat history for context-aware responses

## Dependencies
- Python 3.12
- Flask (web framework)
- OpenAI (via Replit AI Integrations - no API key needed)
- PyPDF2 (PDF text extraction)
- python-docx (Word document text extraction)
- psycopg2-binary (PostgreSQL driver)
- Gunicorn (production WSGI server)

## Environment Variables
- `AI_INTEGRATIONS_OPENAI_BASE_URL` - OpenAI API base URL (set by Replit)
- `AI_INTEGRATIONS_OPENAI_API_KEY` - OpenAI API key (set by Replit)
- `DATABASE_URL` - PostgreSQL connection string (set by Replit)

## Deployment
- Development: `python app.py` on port 5000
- Production: `gunicorn --bind=0.0.0.0:5000 --reuse-port app:app` (autoscale)

## Recent Changes
- 2026-02-24: Added PDF/DOCX upload support with text extraction, conversation history with PostgreSQL
- 2026-02-24: Added document upload, AI summarization, and AI-powered Q&A
- 2026-02-24: Added web frontend with Flask chat UI
- 2026-02-24: Initial setup in Replit environment
