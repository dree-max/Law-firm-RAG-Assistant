# Law Firm RAG Assistant

## Overview
A simple Retrieval-Augmented Generation (RAG) assistant for legal documents, integrated into the "Ralph" command-line interface. It uses keyword-based retrieval (no external dependencies) to search through legal documents and answer queries.

## Project Architecture
- `ralph.py` - Main entry point; CLI with interactive and single-query modes
- `rag_engine.py` - RAG engine with document ingestion, keyword retrieval, and answer generation
- `data/legal_docs/` - Directory containing `.txt` legal documents for ingestion

## How It Works
1. On startup, Ralph ingests all `.txt` files from `data/legal_docs/`
2. Documents are chunked by paragraph (double newline)
3. Queries are matched using keyword overlap (Jaccard-like similarity)
4. Top matching chunks are returned with source attribution

## Usage
- **Interactive mode**: Run `python ralph.py` and type queries
- **Single query**: Run `python ralph.py "your question here"`

## Dependencies
- Python 3.12 (standard library only, no external packages)

## Recent Changes
- 2026-02-24: Initial setup in Replit environment
