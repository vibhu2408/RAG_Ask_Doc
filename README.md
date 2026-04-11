# Ask My Doc

Ask My Doc is a backend-first, production-oriented RAG project for uploading domain-specific documents and asking grounded questions against them.

This repository is being built in two phases:

1. Backend first: FastAPI + LangChain + Chroma hybrid retrieval
2. Frontend next: Next.js React application for uploads, document management, and chat

## Current Status

The backend scaffold is ready with:

- FastAPI API server
- PDF, text, markdown, and web-page ingestion
- Chroma vector persistence
- Hybrid retrieval using semantic search + BM25
- OpenAI-powered answer generation
- Local SQLite metadata store that can later be swapped to PostgreSQL

## Project Structure

```text
backend/
  app/
    api/
    services/
  uploads/
  chroma/
  requirements.txt
  .env.example
```

## Backend Setup on macOS

### 1. Create a virtual environment

```bash
cd /Users/vaibhavgupta/Documents/Projects/Project1
python3 -m venv .venv
source .venv/bin/activate
```

### 2. Install dependencies

```bash
pip install -r backend/requirements.txt
```

### 3. Configure environment variables

```bash
cp backend/.env.example backend/.env
```

Set your `OPENAI_API_KEY` in `backend/.env`.

### 4. Run the backend

```bash
uvicorn backend.app.main:app --reload
```

The API will start at `http://127.0.0.1:8000`.

## First API Endpoints

- `GET /health` - service status
- `POST /api/v1/documents/upload` - upload a document
- `POST /api/v1/documents/ingest-url` - ingest a web page
- `GET /api/v1/documents` - list indexed documents
- `POST /api/v1/chat/ask` - ask questions against your indexed content

Example request body for `/api/v1/chat/ask`:

```json
{
  "question": "Summarize the main points from the uploaded document.",
  "document_ids": [1]
}
```

## Suggested Backend-First Build Roadmap

1. Run the backend locally and validate uploads.
2. Ingest two or three sample PDFs/web pages.
3. Test grounded answers from `/api/v1/chat/ask`.
4. Add authentication and multi-user document isolation.
5. Replace SQLite with PostgreSQL.
6. Add the Next.js frontend.

## Recommended Resume Framing

You can describe this project as:

"Built a full-stack retrieval-augmented generation system using FastAPI, LangChain, ChromaDB, OpenAI, and hybrid retrieval (BM25 + vector search) to answer questions over uploaded PDFs and web documents."
