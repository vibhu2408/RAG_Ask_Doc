# Ask My Doc Project Overview

Generated on 2026-05-09 from `/Users/vaibhavgupta/Documents/Projects/Ask_Doc`.

## Executive Summary

Ask My Doc is a full-stack retrieval-augmented generation workspace. Users can upload PDF, text, and markdown files, ingest webpages, store document metadata in SQLite, index chunks into Chroma, and ask grounded questions that return answers with source evidence.

## Architecture Diagram

```mermaid
flowchart TB
  U[Authenticated browser user] --> F[Next.js App Router frontend]
  G[Google OAuth / NextAuth] <--> F
  F --> A[FastAPI API]
  A --> D[Document routes]
  A --> C[Chat route]
  D --> S[LocalDocumentStore]
  D --> I[IngestionService]
  I --> V[VectorStoreService]
  V --> CH[(Chroma persistent collection)]
  D --> DB[(SQLite DocumentRecord metadata)]
  C --> R[HybridRetrievalService]
  R --> V
  R --> BM[BM25 corpus from Chroma chunks]
  R --> RRF[Reciprocal rank fusion]
  RRF --> P[RagPipelineService]
  P --> O[OpenAI ChatOpenAI]
  P --> RESP[Answer + SourceChunk evidence]
```

## Ingestion Sequence

```mermaid
sequenceDiagram
  participant User
  participant UI as UploadPanel
  participant API as FastAPI documents route
  participant Store as LocalDocumentStore
  participant DB as SQLite DocumentRecord
  participant Ingest as IngestionService
  participant Chroma as VectorStoreService/Chroma
  User->>UI: Select file or submit URL
  UI->>API: POST upload or ingest-url
  API->>Store: Save uploaded source file
  API->>DB: Create processing record
  API->>Ingest: Extract text and split chunks
  Ingest-->>API: LangChain Document chunks
  API->>Chroma: Embed and persist chunks
  API->>DB: Mark indexed and save chunk_count
  API-->>UI: DocumentResponse
```

## Chat Sequence

```mermaid
sequenceDiagram
  participant User
  participant UI as ChatWorkspace
  participant API as /api/v1/chat/ask
  participant Ret as HybridRetrievalService
  participant Chroma
  participant BM25
  participant RAG as RagPipelineService
  participant LLM as OpenAI ChatOpenAI
  User->>UI: Ask question
  UI->>API: question + optional document_ids
  API->>Ret: retrieve()
  Ret->>Chroma: semantic similarity search
  Ret->>BM25: lexical search over chunk corpus
  Ret->>Ret: reciprocal rank fusion
  Ret-->>RAG: ranked chunks
  RAG->>LLM: prompt with context
  LLM-->>RAG: answer
  RAG-->>UI: answer + source chunks
```

## Core API

| Endpoint | Method | Responsibility |
|---|---:|---|
| `/health` | GET | Service liveness. |
| `/api/v1/documents` | GET | List document records. |
| `/api/v1/documents/upload` | POST | Upload, chunk, embed, and index PDF/TXT/MD. |
| `/api/v1/documents/ingest-url` | POST | Fetch, clean, chunk, embed, and index webpage text. |
| `/api/v1/chat/ask` | POST | Retrieve relevant chunks and answer with sources. |

## Important Recommendation

`frontend/.env.example` currently contains credential-looking Google OAuth values. If those values are real, rotate them and replace the example file with placeholders.

The complete formatted version, with cover page, TOC field, headers, footers, tables, captions, page numbers, risk register, and approval block, is in `Ask_My_Doc_Project_Overview.docx`.
