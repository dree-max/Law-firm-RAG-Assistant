# Law Firm RAG Assistant

A simple Retrieval-Augmented Generation (RAG) assistant for legal documents, integrated into the "Ralph" command-line interface.

## Features

-   **Document Ingestion**: Automatically reads text files from `data/legal_docs`.
-   **Legal Query**: Ask questions about your contracts and NDAs in natural language.
-   **Interactive Mode**: Chat loop for continuous research.

## functional Setup

1.  **Clone the repo**:
    ```bash
    git clone https://github.com/dree-max/Law-firm-RAG-Assistant.git
    cd Law-firm-RAG-Assistant
    ```

2.  **Add your documents**:
    Place `.txt` files in `data/legal_docs/`.

## Usage

**Interactive Mode:**
```bash
python ralph.py
```

**Single Query:**
```bash
python ralph.py "What is the termination policy?"
```
