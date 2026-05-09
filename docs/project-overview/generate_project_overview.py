from __future__ import annotations

from datetime import date
from pathlib import Path
from xml.sax.saxutils import escape
from zipfile import ZIP_DEFLATED, ZipFile


OUT_DIR = Path(__file__).resolve().parent
DOCX_PATH = OUT_DIR / "Ask_My_Doc_Project_Overview.docx"
MD_PATH = OUT_DIR / "Ask_My_Doc_Project_Overview.md"


def x(text: object) -> str:
    return escape(str(text), {'"': "&quot;"})


def text_run(text: str, bold: bool = False, italic: bool = False, color: str | None = None) -> str:
    props = []
    if bold:
        props.append("<w:b/>")
    if italic:
        props.append("<w:i/>")
    if color:
        props.append(f'<w:color w:val="{color}"/>')
    rpr = f"<w:rPr>{''.join(props)}</w:rPr>" if props else ""
    return f'<w:r>{rpr}<w:t xml:space="preserve">{x(text)}</w:t></w:r>'


def para(
    text: str = "",
    style: str | None = None,
    align: str | None = None,
    keep_next: bool = False,
    shade: str | None = None,
    runs: list[str] | None = None,
) -> str:
    props = []
    if style:
        props.append(f'<w:pStyle w:val="{style}"/>')
    if align:
        props.append(f'<w:jc w:val="{align}"/>')
    if keep_next:
        props.append("<w:keepNext/>")
    if shade:
        props.append(f'<w:shd w:fill="{shade}"/>')
    ppr = f"<w:pPr>{''.join(props)}</w:pPr>" if props else ""
    body = "".join(runs) if runs is not None else text_run(text)
    return f"<w:p>{ppr}{body}</w:p>"


def bullet(text: str, level: int = 0) -> str:
    indent = 720 + level * 360
    return (
        f'<w:p><w:pPr><w:pStyle w:val="ListParagraph"/>'
        f'<w:ind w:left="{indent}" w:hanging="360"/></w:pPr>'
        f'{text_run("• ")}{text_run(text)}</w:p>'
    )


def page_break() -> str:
    return '<w:p><w:r><w:br w:type="page"/></w:r></w:p>'


def caption(text: str) -> str:
    return para(text, style="Caption", align="center")


def code_block(text: str) -> str:
    lines = []
    for line in text.splitlines():
        lines.append(para(line, style="CodeBlock", shade="F2F5F7"))
    return "".join(lines)


def cell(content: str, width: int = 2000, shade: str | None = None, grid_span: int | None = None) -> str:
    props = [f'<w:tcW w:w="{width}" w:type="dxa"/>', '<w:vAlign w:val="top"/>']
    if shade:
        props.append(f'<w:shd w:fill="{shade}"/>')
    if grid_span:
        props.append(f'<w:gridSpan w:val="{grid_span}"/>')
    return f"<w:tc><w:tcPr>{''.join(props)}</w:tcPr>{content}</w:tc>"


def table(rows: list[list[str]], widths: list[int] | None = None, header_rows: int = 1) -> str:
    if not rows:
        return ""
    col_count = max(len(row) for row in rows)
    widths = widths or [int(9000 / col_count)] * col_count
    grid = "".join(f'<w:gridCol w:w="{w}"/>' for w in widths)
    out = [
        '<w:tbl><w:tblPr><w:tblStyle w:val="ProjectTable"/>'
        '<w:tblW w:w="0" w:type="auto"/>'
        '<w:tblLook w:firstRow="1" w:noHBand="0" w:noVBand="1"/>'
        '</w:tblPr>',
        f"<w:tblGrid>{grid}</w:tblGrid>",
    ]
    for r_index, row in enumerate(rows):
        shade = "0F766E" if r_index < header_rows else None
        out.append("<w:tr>")
        for c_index, value in enumerate(row):
            style = "TableHeader" if r_index < header_rows else "TableText"
            content = "".join(para(line, style=style) for line in str(value).split("\n"))
            out.append(cell(content, width=widths[min(c_index, len(widths) - 1)], shade=shade))
        out.append("</w:tr>")
    out.append("</w:tbl>")
    return "".join(out)


def merged_table(title: str, rows: list[list[str]], widths: list[int] | None = None) -> str:
    col_count = max(len(row) for row in rows)
    widths = widths or [int(9000 / col_count)] * col_count
    title_row = (
        "<w:tr>"
        + cell(para(title, style="MergedHeader"), width=sum(widths), shade="DDEFEA", grid_span=col_count)
        + "</w:tr>"
    )
    body = table(rows, widths=widths, header_rows=1)
    insert_at = body.find("<w:tr>")
    return body[:insert_at] + title_row + body[insert_at:]


def toc_field() -> str:
    return (
        para("Table of Contents", style="Heading1")
        + '<w:p><w:r><w:fldChar w:fldCharType="begin"/></w:r>'
        + '<w:r><w:instrText xml:space="preserve">TOC \\o "1-3" \\h \\z \\u</w:instrText></w:r>'
        + '<w:r><w:fldChar w:fldCharType="separate"/></w:r>'
        + '<w:r><w:t>Right-click this table and choose Update Field in Word to refresh page numbers.</w:t></w:r>'
        + '<w:r><w:fldChar w:fldCharType="end"/></w:r></w:p>'
    )


def page_number_footer() -> str:
    return (
        '<w:ftr xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
        + para(
            runs=[
                text_run("Ask My Doc Project Overview | Page "),
                '<w:r><w:fldChar w:fldCharType="begin"/></w:r><w:r><w:instrText>PAGE</w:instrText></w:r><w:r><w:fldChar w:fldCharType="end"/></w:r>',
                text_run(" of "),
                '<w:r><w:fldChar w:fldCharType="begin"/></w:r><w:r><w:instrText>NUMPAGES</w:instrText></w:r><w:r><w:fldChar w:fldCharType="end"/></w:r>',
            ],
            style="Footer",
            align="center",
        )
        + "</w:ftr>"
    )


def header() -> str:
    return (
        '<w:hdr xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
        + para("Ask My Doc | Full Project Overview", style="Header", align="right")
        + "</w:hdr>"
    )


def styles_xml() -> str:
    return """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:styles xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
  <w:style w:type="paragraph" w:default="1" w:styleId="Normal"><w:name w:val="Normal"/><w:qFormat/><w:rPr><w:rFonts w:ascii="Aptos" w:hAnsi="Aptos"/><w:sz w:val="21"/><w:color w:val="16211F"/></w:rPr><w:pPr><w:spacing w:after="120" w:line="276" w:lineRule="auto"/></w:pPr></w:style>
  <w:style w:type="paragraph" w:styleId="Title"><w:name w:val="Title"/><w:basedOn w:val="Normal"/><w:qFormat/><w:rPr><w:rFonts w:ascii="Aptos Display" w:hAnsi="Aptos Display"/><w:b/><w:sz w:val="48"/><w:color w:val="0F766E"/></w:rPr><w:pPr><w:spacing w:after="220"/></w:pPr></w:style>
  <w:style w:type="paragraph" w:styleId="Subtitle"><w:name w:val="Subtitle"/><w:basedOn w:val="Normal"/><w:qFormat/><w:rPr><w:sz w:val="25"/><w:color w:val="52615B"/></w:rPr><w:pPr><w:spacing w:after="240"/></w:pPr></w:style>
  <w:style w:type="paragraph" w:styleId="Heading1"><w:name w:val="heading 1"/><w:basedOn w:val="Normal"/><w:next w:val="Normal"/><w:qFormat/><w:pPr><w:keepNext/><w:outlineLvl w:val="0"/><w:spacing w:before="360" w:after="160"/></w:pPr><w:rPr><w:rFonts w:ascii="Aptos Display" w:hAnsi="Aptos Display"/><w:b/><w:sz w:val="32"/><w:color w:val="115E59"/></w:rPr></w:style>
  <w:style w:type="paragraph" w:styleId="Heading2"><w:name w:val="heading 2"/><w:basedOn w:val="Normal"/><w:next w:val="Normal"/><w:qFormat/><w:pPr><w:keepNext/><w:outlineLvl w:val="1"/><w:spacing w:before="240" w:after="120"/></w:pPr><w:rPr><w:rFonts w:ascii="Aptos Display" w:hAnsi="Aptos Display"/><w:b/><w:sz w:val="25"/><w:color w:val="16211F"/></w:rPr></w:style>
  <w:style w:type="paragraph" w:styleId="Heading3"><w:name w:val="heading 3"/><w:basedOn w:val="Normal"/><w:next w:val="Normal"/><w:qFormat/><w:pPr><w:keepNext/><w:outlineLvl w:val="2"/><w:spacing w:before="180" w:after="80"/></w:pPr><w:rPr><w:b/><w:sz w:val="22"/><w:color w:val="0F766E"/></w:rPr></w:style>
  <w:style w:type="paragraph" w:styleId="Caption"><w:name w:val="Caption"/><w:basedOn w:val="Normal"/><w:rPr><w:i/><w:sz w:val="18"/><w:color w:val="52615B"/></w:rPr><w:pPr><w:spacing w:after="180"/></w:pPr></w:style>
  <w:style w:type="paragraph" w:styleId="CodeBlock"><w:name w:val="Code Block"/><w:basedOn w:val="Normal"/><w:rPr><w:rFonts w:ascii="Menlo" w:hAnsi="Menlo"/><w:sz w:val="16"/><w:color w:val="243B38"/></w:rPr><w:pPr><w:spacing w:before="0" w:after="0" w:line="220"/><w:ind w:left="180" w:right="180"/></w:pPr></w:style>
  <w:style w:type="paragraph" w:styleId="ListParagraph"><w:name w:val="List Paragraph"/><w:basedOn w:val="Normal"/><w:pPr><w:spacing w:after="80"/></w:pPr></w:style>
  <w:style w:type="paragraph" w:styleId="TableText"><w:name w:val="Table Text"/><w:basedOn w:val="Normal"/><w:rPr><w:sz w:val="18"/></w:rPr><w:pPr><w:spacing w:after="40" w:line="230"/></w:pPr></w:style>
  <w:style w:type="paragraph" w:styleId="TableHeader"><w:name w:val="Table Header"/><w:basedOn w:val="TableText"/><w:rPr><w:b/><w:color w:val="FFFFFF"/></w:rPr></w:style>
  <w:style w:type="paragraph" w:styleId="MergedHeader"><w:name w:val="Merged Header"/><w:basedOn w:val="TableText"/><w:rPr><w:b/><w:sz w:val="20"/><w:color w:val="115E59"/></w:rPr></w:style>
  <w:style w:type="paragraph" w:styleId="Header"><w:name w:val="Header"/><w:basedOn w:val="Normal"/><w:rPr><w:sz w:val="17"/><w:color w:val="52615B"/></w:rPr></w:style>
  <w:style w:type="paragraph" w:styleId="Footer"><w:name w:val="Footer"/><w:basedOn w:val="Normal"/><w:rPr><w:sz w:val="17"/><w:color w:val="52615B"/></w:rPr></w:style>
  <w:style w:type="table" w:styleId="ProjectTable"><w:name w:val="Project Table"/><w:tblPr><w:tblBorders><w:top w:val="single" w:sz="6" w:color="D6DED9"/><w:left w:val="single" w:sz="6" w:color="D6DED9"/><w:bottom w:val="single" w:sz="6" w:color="D6DED9"/><w:right w:val="single" w:sz="6" w:color="D6DED9"/><w:insideH w:val="single" w:sz="4" w:color="D6DED9"/><w:insideV w:val="single" w:sz="4" w:color="D6DED9"/></w:tblBorders><w:tblCellMar><w:top w:w="90" w:type="dxa"/><w:left w:w="90" w:type="dxa"/><w:bottom w:w="90" w:type="dxa"/><w:right w:w="90" w:type="dxa"/></w:tblCellMar></w:tblPr></w:style>
</w:styles>
"""


def app_tables() -> dict[str, list[list[str]]]:
    return {
        "stats": [
            ["Area", "Observed value", "Notes"],
            ["Backend source", "678 lines across Python modules", "Includes active app code plus legacy helper files under core/config and chunking/document_loader."],
            ["Frontend source", "2,636 lines across App Router, components, API client, auth, types, and CSS", "The global CSS file is the largest single UI asset at 1,057 lines."],
            ["Total source inspected", "3,314 lines", "Excludes generated node_modules and most binary/data artifacts."],
            ["Runtime artifacts present", "SQLite app DB, Chroma SQLite store, 9 upload files", "These make the local workspace stateful."],
            ["Current branch", "main", "Recent commits: Initial commit: Ask My Doc RAG app; Initial commit."],
        ],
        "endpoints": [
            ["Endpoint", "Method", "Request body", "Response", "Responsibility"],
            ["/health", "GET", "None", "{ status: 'ok' }", "Simple service liveness check."],
            ["/api/v1/documents", "GET", "None", "DocumentResponse[]", "Lists indexed, processing, and failed document records ordered newest first."],
            ["/api/v1/documents/upload", "POST", "multipart/form-data file", "DocumentResponse", "Stores PDF/TXT/MD uploads, chunks content, embeds chunks, persists metadata."],
            ["/api/v1/documents/ingest-url", "POST", "{ url, title? }", "DocumentResponse", "Fetches a webpage, strips script/style/no-script content, chunks and indexes text."],
            ["/api/v1/chat/ask", "POST", "{ question, document_ids? }", "AskResponse", "Runs hybrid retrieval and uses OpenAI chat completion to answer from context."],
        ],
        "services": [
            ["Service/file", "Primary role", "Important implementation details"],
            ["LocalDocumentStore", "Upload persistence", "Creates backend/uploads when initialized; stores uploaded file with a UUID-derived safe filename and original suffix."],
            ["IngestionService", "Content extraction and chunking", "Supports PDF through pypdf, TXT/MD through pathlib text reads, and URLs through requests + BeautifulSoup."],
            ["VectorStoreService", "Embedding and vector persistence", "Uses Chroma PersistentClient, collection ask_my_doc_chunks, OpenAIEmbeddings, and chunk_id values as vector IDs."],
            ["HybridRetrievalService", "Semantic + lexical retrieval", "Combines vector similarity search with BM25Retriever; filters by document_ids when supplied; ranks via reciprocal rank fusion."],
            ["RagPipelineService", "Prompting and answer generation", "Builds context from retrieved chunks, invokes ChatOpenAI with temperature 0, returns answer plus source chunks."],
            ["document_loader.py / chunking.py", "Legacy or alternate helpers", "Present but not wired into current FastAPI routes; worth consolidating later to reduce duplicate ingestion abstractions."],
        ],
        "frontend": [
            ["Layer", "Files", "Responsibilities"],
            ["App Router pages", "page.tsx, documents/page.tsx, chat/page.tsx, settings/page.tsx, signin/page.tsx, signup/page.tsx", "Defines dashboard, document workspace, chat workspace, account preferences, and Google auth entry points."],
            ["Shell/navigation", "AppShell, Sidebar, UserMenu", "Creates the persistent app frame, primary navigation, backend contract note, profile card, sign-out action, and theme toggle."],
            ["Document workflow", "UploadPanel, DocumentLibrary", "Handles file uploads, URL ingestion, refresh, empty states, status pills, source-path display, and failure summaries."],
            ["Chat workflow", "ChatWorkspace", "Loads indexed documents, lets the user constrain retrieval by document IDs, posts questions, and renders answers with source chunks."],
            ["Auth/preferences", "auth.ts, SessionProvider, PreferencesProvider, middleware.ts", "Uses NextAuth Google provider, JWT sessions, route protection for /, /documents, /chat, and browser localStorage preferences."],
            ["API contract", "lib/api.ts, types/api.ts", "Centralizes fetch calls, response parsing, typed payloads, and NEXT_PUBLIC_API_BASE_URL fallback."],
        ],
        "env": [
            ["Variable", "Side", "Purpose", "Default/example behavior"],
            ["OPENAI_API_KEY", "Backend", "Authenticates embedding and chat model calls.", "Required for ingestion and chat to work."],
            ["OPENAI_CHAT_MODEL", "Backend", "Model used by ChatOpenAI.", "gpt-4o-mini in current config."],
            ["OPENAI_EMBEDDING_MODEL", "Backend", "Model used by OpenAIEmbeddings.", "text-embedding-3-small in current config."],
            ["DATABASE_URL", "Backend", "SQLAlchemy database connection.", "sqlite:///./backend/app.db."],
            ["CHROMA_PERSIST_DIR", "Backend", "Directory for persistent Chroma vector store.", "./backend/chroma."],
            ["UPLOAD_DIR", "Backend", "Directory for uploaded source files.", "./backend/uploads."],
            ["TOP_K_SEMANTIC / TOP_K_BM25 / TOP_K_CONTEXT", "Backend", "Retrieval breadth and final context size.", "All currently default to 6."],
            ["NEXT_PUBLIC_API_BASE_URL", "Frontend", "FastAPI base URL used by fetch client.", "http://127.0.0.1:8000 fallback."],
            ["NEXTAUTH_URL / NEXTAUTH_SECRET", "Frontend", "NextAuth callback URL and signing secret.", "Required in frontend/.env.local."],
            ["GOOGLE_CLIENT_ID / GOOGLE_CLIENT_SECRET", "Frontend", "Google OAuth provider credentials.", "Should be private; do not commit real secrets."],
        ],
        "schemas": [
            ["Data object", "Fields", "Where used"],
            ["DocumentRecord / DocumentResponse", "id, source_type, title, source_path, status, chunk_count, summary, created_at", "SQLAlchemy model, backend response model, frontend document library and selectors."],
            ["IngestUrlRequest / IngestUrlPayload", "url, title?", "URL ingestion request from frontend to backend."],
            ["AskRequest", "question, document_ids?", "Chat request body; question must be at least 3 characters."],
            ["AskResponse", "answer, sources[]", "Returned to the chat workspace after RAG completion."],
            ["SourceChunk", "document_id?, title?, chunk_id?, score?, content", "Evidence passages shown below the answer."],
        ],
        "risks": [
            ["Category", "Current observation", "Recommended next action"],
            ["Security", "FastAPI CORS allows all origins and credentials.", "Restrict allow_origins to trusted frontend origins before deployment."],
            ["Secret hygiene", "frontend/.env.example contains credential-looking Google OAuth values.", "Rotate those credentials if real and replace examples with placeholders."],
            ["Authentication boundary", "NextAuth protects selected frontend routes, but backend endpoints do not enforce user identity.", "Add backend auth verification and per-user document ownership before multi-user use."],
            ["Data isolation", "DocumentRecord lacks user_id/tenant_id and vector metadata only identifies document_id.", "Introduce users/tenants and filter both SQL and vector retrieval by owner."],
            ["Deletes", "There is no delete endpoint for documents, uploads, or vector chunks.", "Add transactional delete for SQL record, upload file, and Chroma chunk IDs."],
            ["Testing", "No automated backend or frontend tests are present.", "Add pytest for services/routes and React/UI tests for ingestion/chat surfaces."],
            ["Duplication", "Two config paths and alternate loader/chunker helpers exist.", "Consolidate around backend.app.config and the active IngestionService."],
        ],
        "dependencies": [
            ["Package", "Side", "Version", "Role in project"],
            ["fastapi", "Backend", "0.115.12", "HTTP API framework, routing, dependency injection, file upload handling."],
            ["uvicorn[standard]", "Backend", "0.34.1", "ASGI development/runtime server."],
            ["python-multipart", "Backend", "0.0.20", "Enables multipart file uploads through FastAPI."],
            ["sqlalchemy", "Backend", "2.0.40", "ORM, database engine, sessions, and DocumentRecord persistence."],
            ["pydantic-settings", "Backend", "2.8.1", "Environment-backed application configuration."],
            ["langchain", "Backend", "0.3.23", "Common LangChain abstractions used by the RAG pipeline."],
            ["langchain-openai", "Backend", "0.3.12", "OpenAI embeddings and chat model integrations."],
            ["langchain-community", "Backend", "0.3.21", "BM25Retriever and alternate document loaders."],
            ["langchain-chroma", "Backend", "0.2.2", "LangChain wrapper for Chroma vector store."],
            ["chromadb", "Backend", "0.6.3", "Persistent local vector database."],
            ["pypdf", "Backend", "5.4.0", "PDF text extraction in active ingestion service."],
            ["beautifulsoup4", "Backend", "4.13.3", "HTML parsing and text cleanup for URL ingestion."],
            ["requests", "Backend", "2.32.3", "Synchronous HTTP fetch for URL ingestion."],
            ["tiktoken", "Backend", "0.9.0", "Tokenization utility dependency relevant to LLM workflows."],
            ["rank-bm25", "Backend", "0.2.2", "Lexical retrieval foundation used by BM25Retriever."],
            ["next", "Frontend", "^14.2.0", "React framework, App Router, server/client components, middleware."],
            ["next-auth", "Frontend", "^4.24.11", "Google OAuth and JWT session management."],
            ["react / react-dom", "Frontend", "^18.2.0", "UI component model and DOM rendering."],
            ["typescript", "Frontend", "^5.4.0", "Static typing and strict frontend contracts."],
        ],
        "backend_files": [
            ["File", "Type", "Detailed purpose"],
            ["backend/app/main.py", "Entrypoint", "Creates database tables, initializes FastAPI, configures CORS, and mounts the combined router."],
            ["backend/app/config.py", "Configuration", "Active Settings class for app name, environment, OpenAI models, DB URL, Chroma directory, upload directory, and top-k retrieval settings."],
            ["backend/app/core/config.py", "Legacy configuration", "Alternate settings module with max_chunk_size/chunk_overlap naming; not imported by active routes/services."],
            ["backend/app/db.py", "Database", "Builds SQLAlchemy engine and SessionLocal; exposes get_db dependency."],
            ["backend/app/models.py", "ORM", "Defines DocumentRecord with source metadata, status, chunk count, optional summary, and created_at timestamp."],
            ["backend/app/api/routes/__init__.py", "Router bundle", "Creates the root APIRouter and includes health, document, and chat routers."],
            ["backend/app/api/routes/health.py", "Route", "Provides GET /health liveness endpoint."],
            ["backend/app/api/routes/documents.py", "Route", "Implements upload, URL ingestion, and document listing; updates SQL status around ingestion errors."],
            ["backend/app/api/routes/chat.py", "Route", "Implements POST /api/v1/chat/ask and wraps pipeline failures as HTTP 500 responses."],
            ["backend/app/schemas/documents.py", "Schema", "Defines DocumentResponse and IngestUrlRequest."],
            ["backend/app/schemas/chat.py", "Schema", "Defines AskRequest, SourceChunk, and AskResponse."],
            ["backend/app/schemas/__init__.py", "Schema exports", "Re-exports document and chat schemas for clean imports."],
            ["backend/app/services/document_store.py", "Service", "Saves uploaded files under configured upload directory with UUID filenames."],
            ["backend/app/services/ingestion.py", "Service", "Active extraction and chunking service for PDF, TXT, MD, and webpage content."],
            ["backend/app/services/vector_store.py", "Service", "Owns Chroma client/store initialization, OpenAI embeddings, document insertion, similarity search, and all-chunk reads."],
            ["backend/app/services/retrieval.py", "Service", "Runs semantic search, constructs BM25 corpus, performs lexical search, and fuses rankings."],
            ["backend/app/services/rag_pipeline.py", "Service", "Builds prompt context, calls ChatOpenAI, and serializes sources."],
            ["backend/app/services/document_loader.py", "Legacy helper", "Async upload save and alternate loaders based on httpx, PyPDFLoader, and TextLoader; not used by active route code."],
            ["backend/app/services/chunking.py", "Legacy helper", "Standalone chunk_text function importing app.core.config; currently inconsistent with backend.app imports."],
        ],
        "frontend_files": [
            ["File", "Type", "Detailed purpose"],
            ["frontend/src/app/layout.tsx", "Root layout", "Loads Google fonts, gets server session, and wraps children with SessionProvider/PreferencesProvider."],
            ["frontend/src/app/page.tsx", "Dashboard route", "Fetches documents server-side and renders DashboardHero, overview workflow cards, ProductionChecklist, and DocumentLibrary."],
            ["frontend/src/app/documents/page.tsx", "Documents route", "Client state for document list, refresh, upload creation callback, loading/error states, UploadPanel, and DocumentLibrary."],
            ["frontend/src/app/chat/page.tsx", "Chat route", "Client state for available documents and loading/error handling before rendering ChatWorkspace."],
            ["frontend/src/app/settings/page.tsx", "Settings route", "Profile image preview/cropping, phone/theme drafts, local preference save, and account action placeholders."],
            ["frontend/src/app/signin/page.tsx", "Auth route", "Server session redirect plus marketing copy, AuthCta, and link to signup."],
            ["frontend/src/app/signup/page.tsx", "Auth route", "Server session redirect plus onboarding copy, AuthCta, and link to signin."],
            ["frontend/src/app/api/auth/[...nextauth]/route.ts", "Auth API route", "Exports NextAuth GET and POST handlers using shared authOptions."],
            ["frontend/middleware.ts", "Middleware", "Applies NextAuth middleware to /, /documents, and /chat."],
            ["frontend/src/lib/api.ts", "API client", "Defines base URL, parseResponse, getDocuments, uploadDocument, ingestUrl, and askQuestion."],
            ["frontend/src/lib/auth.ts", "Auth config", "Configures GoogleProvider, signin page, JWT sessions, and session callback."],
            ["frontend/src/types/api.ts", "Types", "Defines TypeScript mirrors of backend document, URL, ask, and source payloads."],
            ["frontend/src/components/app-shell.tsx", "Layout component", "Wraps Sidebar and main content inside shell/grid layout."],
            ["frontend/src/components/sidebar.tsx", "Navigation", "Navigation links, brand block, backend contract note, production note, and UserMenu."],
            ["frontend/src/components/dashboard-hero.tsx", "Dashboard component", "Computes indexed document count and total chunks for hero metrics."],
            ["frontend/src/components/production-checklist.tsx", "Dashboard component", "Displays interview/product-strength notes for hybrid retrieval and ingestion paths."],
            ["frontend/src/components/upload-panel.tsx", "Document component", "Handles selected file state, URL/title state, upload/ingest submissions, success/error messages."],
            ["frontend/src/components/document-library.tsx", "Document component", "Renders document cards, statuses, metadata, source paths, and normalized failure summaries."],
            ["frontend/src/components/chat-workspace.tsx", "Chat component", "Question state, selected document IDs, ask submission, answer display, and source chunk cards."],
            ["frontend/src/components/auth-cta.tsx", "Auth component", "Client button that calls signIn('google') with callbackUrl '/'."],
            ["frontend/src/components/session-provider.tsx", "Provider", "Composes NextAuth SessionProvider and local PreferencesProvider."],
            ["frontend/src/components/preferences-provider.tsx", "Provider", "Reads/writes avatar, phone, and theme from localStorage and applies document theme."],
            ["frontend/src/components/user-menu.tsx", "Auth/navigation component", "Displays current user, edit-profile link, theme toggle, and sign-out action."],
            ["frontend/src/app/globals.css", "Stylesheet", "Global tokens, light/dark variables, shell, panels, forms, auth pages, document cards, chat, settings, and responsive layout."],
        ],
        "ui_state": [
            ["Component", "Key state/props", "User-facing behavior"],
            ["UploadPanel", "selectedFile, url, title, messages, errors, uploading flags", "Separates file and URL ingestion with independent loading and feedback states."],
            ["DocumentLibrary", "documents prop", "Normalizes long summaries, maps backend statuses to status pills, and makes OpenAI quota/rate/auth errors readable."],
            ["ChatWorkspace", "question, selectedIds, response, loading, error", "Allows scoped retrieval by selected indexed documents and renders evidence chunks."],
            ["DocumentsPage", "documents, loading, error", "Refreshes backend library and prepends newly created records after ingestion."],
            ["ChatPage", "documents, loading, error", "Loads available documents before mounting chat interactions."],
            ["PreferencesProvider", "avatar, phone, theme, isReady", "Hydrates browser preferences and persists them after initial localStorage read."],
            ["SettingsPage", "draftAvatar, draftPhone, draftTheme, saving, feedback, error", "Lets users stage profile changes and save them to local device storage."],
        ],
        "lifecycle": [
            ["Status/state", "Where set", "Meaning", "UI treatment"],
            ["processing", "documents.py before chunking/indexing", "A document record exists but ingestion has not completed.", "Orange processing pill."],
            ["indexed", "documents.py after successful vector insert", "Chunks were added to Chroma and the document can be used for retrieval.", "Green/default pill and selectable in chat."],
            ["failed", "documents.py exception handlers", "Extraction, fetch, embedding, or storage failed; summary stores exception text.", "Failed card styling and friendlier failure summary when known patterns match."],
            ["empty library", "DocumentLibrary when documents.length is 0", "No indexed or attempted documents exist.", "Empty-state message prompting upload."],
            ["chat unavailable", "ChatWorkspace when no indexed documents exist", "There are no indexed documents to query.", "Empty-state message prompting indexing first."],
        ],
        "styling": [
            ["Area", "Implementation details", "Why it matters"],
            ["Typography", "IBM Plex Sans body and Space Grotesk display loaded through next/font/google.", "Creates a distinct product feel without shipping manual font assets."],
            ["Theme variables", ":root and :root[data-theme='dark'] define surfaces, text, borders, accents, warnings, danger, shadows, and page glow variables.", "Centralizes light/dark visual identity."],
            ["Shell layout", ".shell and .shell-grid create a bounded app frame with sidebar and main content.", "Makes the app feel like a stable workspace."],
            ["Panels/cards", ".panel, .doc-card, .source-card, .production-note, .sidebar-card", "Reusable surfaces for repeated content and workflow grouping."],
            ["Forms", ".field, .input, .textarea, .button, feedback states", "Gives ingestion and chat controls consistent spacing and focus states."],
            ["Responsive design", "CSS includes media queries later in globals.css for narrower viewports.", "Keeps dashboard, grids, auth, and settings layouts usable on smaller screens."],
        ],
    }


ARCH = """
+--------------------------+       +-----------------------------+
| Authenticated Browser UI |       | Google OAuth / NextAuth     |
| Next.js App Router       |<----->| Session + JWT callbacks     |
+------------+-------------+       +-----------------------------+
             |
             | HTTPS/fetch via frontend/src/lib/api.ts
             v
+------------+-------------+
| FastAPI Application      |
| main.py + APIRouter      |
+------+-------------+-----+
       |             |
       |             +---------------------+
       v                                   v
+------+-------------+        +------------+-------------+
| Document Routes     |        | Chat Route               |
| upload / ingest-url |        | /api/v1/chat/ask         |
+------+-------------+        +------------+-------------+
       |                                   |
       v                                   v
+------+-------------+        +------------+-------------+
| IngestionService    |        | RagPipelineService       |
| PDF/TXT/MD/URL text |        | prompt + ChatOpenAI      |
+------+-------------+        +------------+-------------+
       |                                   ^
       v                                   |
+------+-------------+        +------------+-------------+
| VectorStoreService  |<-------| HybridRetrievalService   |
| Chroma + embeddings |        | vector + BM25 + RRF      |
+------+-------------+        +------------+-------------+
       |                                   |
       v                                   v
+------+-------------+        +------------+-------------+
| Chroma persistence  |        | SQLite metadata store    |
| backend/chroma      |        | backend/app.db           |
+--------------------+        +--------------------------+
"""


INGEST = """
User selects PDF/TXT/MD
        |
        v
UploadPanel -> uploadDocument(file) -> POST /api/v1/documents/upload
        |
        v
LocalDocumentStore saves file under backend/uploads
        |
        v
DocumentRecord created with status='processing'
        |
        v
IngestionService extracts text and creates chunk metadata
        |
        v
VectorStoreService embeds chunks and writes to Chroma
        |
        v
DocumentRecord updated to status='indexed', chunk_count=N, summary=...
"""


CHAT = """
User asks a question in ChatWorkspace
        |
        v
askQuestion({ question, document_ids? }) -> POST /api/v1/chat/ask
        |
        v
HybridRetrievalService runs semantic Chroma search
        |
        +--> optional document_id filtering
        |
        v
HybridRetrievalService builds BM25 corpus from all Chroma chunks
        |
        v
Reciprocal rank fusion combines semantic and BM25 candidates
        |
        v
RagPipelineService formats context and calls ChatOpenAI
        |
        v
AskResponse returns answer + SourceChunk[] evidence for the UI
"""


def build_document_xml() -> str:
    today = date.today().isoformat()
    t = app_tables()
    body: list[str] = []

    body += [
        para("Ask My Doc", style="Title", align="center"),
        para("Full Project Overview and Technical Architecture Document", style="Subtitle", align="center"),
        para(f"Generated from local repository analysis on {today}", align="center"),
        para("Repository: /Users/vaibhavgupta/Documents/Projects/Ask_Doc", align="center"),
        merged_table(
            "Document Control",
            [
                ["Field", "Value", "Notes"],
                ["Document type", "Project overview / architecture specification", "Designed for portfolio, handoff, review, and future engineering planning."],
                ["Application", "Ask My Doc", "Full-stack RAG workspace for document upload, indexing, retrieval, and grounded chat."],
                ["Primary stack", "FastAPI, SQLAlchemy, LangChain, ChromaDB, OpenAI, Next.js, NextAuth, React, TypeScript", "Backend-first RAG architecture with a polished frontend product surface."],
                ["Prepared for", "Project owner / reviewer", "Includes approval fields and implementation notes."],
            ],
            widths=[2300, 3600, 3600],
        ),
        page_break(),
        toc_field(),
        page_break(),
    ]

    body += [
        para("1. Executive Summary", style="Heading1"),
        para("Ask My Doc is a full-stack retrieval-augmented generation application. It lets a user upload PDF, plain-text, and markdown documents, ingest webpage text, persist document metadata, index chunks into a vector database, and ask grounded questions that return answers with supporting source chunks."),
        para("The backend is the system of record for ingestion, retrieval, metadata, vector storage, and model calls. The frontend is a product-quality Next.js workspace with authentication, dashboard views, document operations, chat, evidence display, local preferences, and a consistent visual system."),
        bullet("Backend runtime: FastAPI application mounted with a shared APIRouter and permissive CORS middleware for local development."),
        bullet("Document metadata: SQLAlchemy model DocumentRecord persisted in SQLite at backend/app.db by default."),
        bullet("Vector search: Chroma persistent collection ask_my_doc_chunks stored under backend/chroma."),
        bullet("Retrieval strategy: semantic vector search plus BM25 lexical search, merged with reciprocal rank fusion."),
        bullet("Model layer: OpenAIEmbeddings for chunk embedding and ChatOpenAI for answer generation."),
        bullet("Frontend runtime: Next.js 14 App Router with React 18, TypeScript strict mode, NextAuth Google OAuth, and custom CSS design tokens."),
        para("The project is already strong as a resume or portfolio artifact because it exposes the full RAG lifecycle: data entry, indexing, operational visibility, retrieval controls, source-backed answers, authentication, and a polished user interface."),
        table(t["stats"], widths=[2600, 3000, 4000]),
        caption("Table 1. Repository and runtime snapshot captured from the local workspace."),
    ]

    body += [
        para("2. Product Purpose and Scope", style="Heading1"),
        para("The application turns unstructured personal, business, or domain-specific documents into a searchable question-answering workspace. Instead of asking a general-purpose model to answer from memory, Ask My Doc constrains the answer to retrieved context from indexed assets."),
        para("The practical value is trust: users can inspect source chunks alongside the answer, document indexing status is visible, and the UI makes ingestion and retrieval understandable without requiring direct API usage."),
        para("Primary user workflows", style="Heading2"),
        bullet("Sign in with Google and enter the authenticated workspace."),
        bullet("Open the dashboard to see indexed document counts and knowledge chunk totals."),
        bullet("Upload a PDF, TXT, or MD file and track indexing success or failure."),
        bullet("Ingest a webpage by URL with an optional title override."),
        bullet("Review the document library, source paths, status labels, chunk counts, and human-friendly failure summaries."),
        bullet("Ask a question against all indexed content or limit retrieval to selected documents."),
        bullet("Read the generated answer and inspect the supporting source chunks with document title, chunk ID, score, and content."),
        bullet("Manage local profile preferences such as avatar, phone, and light/dark theme in settings."),
        para("Current scope boundaries", style="Heading2"),
        bullet("The current backend is single-tenant from an API/data perspective even though the frontend has authentication."),
        bullet("Chat history is not persisted; answers appear in the active browser session only."),
        bullet("Documents can be listed and ingested but not deleted or reindexed from the UI."),
        bullet("Settings data is stored in browser localStorage rather than a backend user profile table."),
    ]

    body += [
        para("3. Architecture Overview", style="Heading1"),
        para("The system is separated into a Next.js frontend, a FastAPI backend, local persistence stores, and external model providers. The frontend owns presentation, authentication experience, and user actions. The backend owns document processing, persistence, retrieval, and model orchestration."),
        code_block(ARCH),
        caption("Figure 1. High-level architecture diagram showing the UI, API, service layer, stores, retrieval, and model boundary."),
        para("Architectural principles", style="Heading2"),
        bullet("Backend-first RAG: ingestion, retrieval, and answer generation live in Python services where LangChain, Chroma, and OpenAI dependencies are already established."),
        bullet("Typed API contract: Pydantic schemas and TypeScript types mirror the document and chat payloads."),
        bullet("Visible evidence: every answer returns source chunks, not just model text."),
        bullet("Persistent local state: SQL metadata, uploaded originals, and Chroma vectors survive process restarts."),
        bullet("Replaceable infrastructure: SQLite and local Chroma are suitable for development and can later move to PostgreSQL and managed vector infrastructure."),
    ]

    body += [
        para("4. Repository Structure", style="Heading1"),
        para("The repository is organized into a backend directory for Python/FastAPI code and a frontend directory for the Next.js application. Runtime data currently lives under backend/app.db, backend/chroma, and backend/uploads."),
        merged_table(
            "Repository Structure and Ownership",
            [
                ["Path", "Purpose", "Important notes"],
                ["README.md", "Top-level project introduction and backend-first setup notes.", "Mentions the original roadmap and primary API endpoints."],
                ["backend/app/main.py", "FastAPI application factory/runtime entrypoint.", "Creates SQL tables at import/startup and includes the route bundle."],
                ["backend/app/api/routes", "HTTP endpoint definitions.", "Contains health, documents, and chat routers."],
                ["backend/app/services", "Business logic and RAG orchestration.", "Contains active services plus alternate legacy helpers."],
                ["backend/app/schemas", "Pydantic request/response models.", "Defines document and chat contracts."],
                ["backend/app/models.py", "SQLAlchemy ORM model.", "Defines DocumentRecord table."],
                ["backend/app/config.py", "Active backend settings source.", "Reads backend/.env and exposes model, DB, Chroma, upload, and retrieval settings."],
                ["frontend/src/app", "Next.js App Router pages and API auth route.", "Includes overview, documents, chat, settings, signin, signup, and NextAuth route."],
                ["frontend/src/components", "Reusable UI components.", "Shell, sidebar, uploads, library, chat, auth CTA, user menu, preferences, and dashboard cards."],
                ["frontend/src/lib", "Client utilities.", "API fetch wrapper and NextAuth configuration."],
                ["frontend/src/types", "Shared frontend TypeScript contracts.", "Keeps UI payloads aligned with backend schemas."],
                ["frontend/src/app/globals.css", "Global visual system.", "Theme variables, layout, cards, forms, buttons, auth, settings, and responsive rules."],
            ],
            widths=[2600, 3400, 3600],
        ),
        caption("Table 2. Structural map of the major files and folders."),
    ]

    body += [
        para("5. Backend Architecture", style="Heading1"),
        para("The backend exposes a simple API surface over a service-oriented implementation. Route files remain thin: they validate HTTP-level concerns, create or update database records, and delegate document and RAG logic to services."),
        para("Application startup", style="Heading2"),
        bullet("backend/app/main.py imports settings, creates all SQLAlchemy tables from Base.metadata, initializes FastAPI with the configured app title, applies CORS middleware, and includes the root router."),
        bullet("CORS currently allows every origin, method, header, and credentials. This is friendly for local development but should be narrowed before deployment."),
        para("Configuration", style="Heading2"),
        bullet("backend/app/config.py is the active settings module used by db.py and all active services."),
        bullet("The backend reads backend/.env using pydantic-settings with case-insensitive variable names."),
        bullet("backend/app/core/config.py also exists but uses different field names and env-file behavior. Active imports point to backend.app.config, so core/config.py appears to be older scaffolding."),
        para("Database", style="Heading2"),
        bullet("backend/app/db.py creates a SQLAlchemy engine from DATABASE_URL and applies check_same_thread=False only for SQLite URLs."),
        bullet("SessionLocal is configured with autocommit=False and autoflush=False."),
        bullet("get_db yields a scoped session to FastAPI dependencies and closes it after the request."),
        table(t["schemas"], widths=[2500, 4200, 3200]),
        caption("Table 3. Backend data contracts and their frontend equivalents."),
        para("Document routes", style="Heading2"),
        bullet("POST /api/v1/documents/upload accepts UploadFile, enforces PDF/TXT/MD suffixes, stores the original file, creates a processing record, chunks and indexes content, then marks the record indexed or failed."),
        bullet("POST /api/v1/documents/ingest-url creates a processing record from URL input, fetches text from the webpage, chunks and indexes it, and updates the record."),
        bullet("GET /api/v1/documents returns every document ordered by created_at descending."),
        para("Chat route", style="Heading2"),
        bullet("POST /api/v1/chat/ask receives a question and optional document IDs, delegates to RagPipelineService, and returns answer plus source chunks."),
        table(t["endpoints"], widths=[2500, 1100, 2300, 2000, 3000]),
        caption("Table 4. HTTP API reference."),
    ]

    body += [
        para("6. RAG Pipeline in Detail", style="Heading1"),
        para("The retrieval-augmented generation flow is the core of the application. It separates ingestion-time work from question-time work so uploaded content is processed once and reused for later queries."),
        para("Ingestion sequence", style="Heading2"),
        code_block(INGEST),
        caption("Figure 2. File ingestion sequence from browser selection to indexed metadata."),
        para("Question-answering sequence", style="Heading2"),
        code_block(CHAT),
        caption("Figure 3. Chat sequence from user question to grounded answer and evidence."),
        para("Chunking and metadata", style="Heading2"),
        bullet("Active chunking uses RecursiveCharacterTextSplitter with chunk_size=900 and chunk_overlap=180 inside IngestionService."),
        bullet("Each LangChain Document chunk receives metadata: document_id, title, source, chunk_index, and chunk_id."),
        bullet("chunk_id is formatted as document_id:chunk_index and is reused as the Chroma vector ID."),
        para("Retrieval math", style="Heading2"),
        para("HybridRetrievalService combines semantic and lexical candidates with reciprocal rank fusion. The score assigned to a chunk is the sum of 1 / (k + rank) across retrieval methods, with k=60 in the implementation. This favors chunks that rank well in multiple retrieval systems while still allowing a strong candidate from one method to appear."),
        para("Equation: fused_score(chunk) = sum over result lists of 1 / (60 + rank_in_that_list)."),
        para("Prompt behavior", style="Heading2"),
        bullet("The prompt tells the model to answer only from provided context."),
        bullet("If the answer is not supported by context, the model is instructed to say the answer is not available in the indexed documents."),
        bullet("ChatOpenAI uses temperature=0 for deterministic, grounded behavior."),
        table(t["services"], widths=[2600, 3300, 4200]),
        caption("Table 5. Service layer responsibilities."),
    ]

    body += [
        para("7. Frontend Architecture", style="Heading1"),
        para("The frontend is a Next.js App Router application with client components for interactive workflows and server components where session loading or initial data fetching is helpful. It uses no external component library; the visual system is implemented in globals.css with CSS variables, custom layout classes, and light/dark theme tokens."),
        table(t["frontend"], widths=[2200, 3500, 4300]),
        caption("Table 6. Frontend layers and ownership."),
        para("Routing and page behavior", style="Heading2"),
        bullet("/ is an overview dashboard. It fetches documents server-side through getDocuments().catch(() => []) and shows hero metrics, build notes, and latest knowledge assets."),
        bullet("/documents is a client-side ingestion workspace with file upload, URL ingestion, document refresh, and live library updates."),
        bullet("/chat is a client-side question-answering workspace that loads documents, filters indexed documents, and passes optional document_ids to the backend."),
        bullet("/settings is a local profile and appearance preferences page gated by the current session inside the component."),
        bullet("/signin and /signup are server pages that redirect authenticated users to / and render AuthCta for Google sign-in."),
        para("Authentication", style="Heading2"),
        bullet("frontend/src/lib/auth.ts configures the GoogleProvider with GOOGLE_CLIENT_ID and GOOGLE_CLIENT_SECRET."),
        bullet("Session strategy is JWT. Session callback fills user name, email, and image from the token where needed."),
        bullet("frontend/middleware.ts applies NextAuth middleware to /, /documents, and /chat. Settings is not included in that matcher but checks session at render time."),
        para("Preferences and theme", style="Heading2"),
        bullet("PreferencesProvider stores avatar, phone, and theme in localStorage under user_profile_avatar, user_phone, and app_theme."),
        bullet("When ready, theme is applied to document.documentElement.dataset.theme and colorScheme."),
        bullet("UserMenu exposes theme toggle and sign-out; Settings provides richer profile controls and image preview cropping through canvas."),
        para("Design system", style="Heading2"),
        bullet("Fonts are loaded through next/font/google: IBM Plex Sans for body text and Space Grotesk for display text."),
        bullet("globals.css defines light and dark theme variables, shell/grid layout, sidebar, cards, forms, feedback states, document cards, chat, auth pages, settings, and responsive behavior."),
        bullet("The UI consistently uses panels, cards, buttons, status pills, helper text, and metric blocks to keep hierarchy clear."),
        table(t["ui_state"], widths=[2500, 3400, 4100]),
        caption("Table 7. Frontend component state and behavior map."),
        table(t["styling"], widths=[2000, 4700, 3300]),
        caption("Table 8. Visual system and styling implementation notes."),
    ]

    body += [
        para("8. Document Lifecycle and Status Model", style="Heading1"),
        para("The document lifecycle is intentionally simple: a record is created before expensive ingestion work begins, then updated to indexed or failed. This makes failures visible in the UI and preserves the diagnostic summary for the user."),
        table(t["lifecycle"], widths=[1900, 2700, 3600, 2800]),
        caption("Table 9. Document status lifecycle and UI representation."),
        para("A more production-ready lifecycle would add queued, reindexing, deleting, archived, and deleted states, especially if ingestion becomes asynchronous through a worker queue."),
    ]

    body += [
        para("9. Configuration and Environments", style="Heading1"),
        para("The backend and frontend each have their own environment files. Backend settings are read from backend/.env. Frontend settings are expected in frontend/.env.local, with frontend/.env.example acting as a template."),
        table(t["env"], widths=[2500, 1300, 3300, 2900]),
        caption("Table 10. Environment variable matrix."),
        para("Security note", style="Heading2"),
        para("The current frontend/.env.example contains credential-looking Google OAuth values. If those are real, they should be rotated in Google Cloud Console and replaced in the repository with placeholders. Even example files should avoid live secrets because public repositories and demos tend to spread quickly."),
        table(t["dependencies"], widths=[2200, 1300, 1500, 5000]),
        caption("Table 11. Dependency matrix with package roles."),
    ]

    body += [
        para("10. Data Storage and State", style="Heading1"),
        merged_table(
            "State and Persistence Map",
            [
                ["Storage location", "Contains", "Lifecycle", "Current risk / improvement"],
                ["backend/app.db", "documents table rows with source metadata and indexing status.", "Created automatically by Base.metadata.create_all at backend startup.", "No migrations; add Alembic before schema evolution."],
                ["backend/uploads", "Original uploaded files with UUID filenames.", "Created by LocalDocumentStore during service initialization.", "No delete/reindex cleanup path yet."],
                ["backend/chroma", "Chroma collection data for chunk embeddings and metadata.", "Persistent across backend restarts.", "Needs deletion/update logic when documents change."],
                ["Browser localStorage", "User avatar preview, phone, and theme.", "Written by PreferencesProvider after hydration.", "Device-local only; not tied to backend identity."],
                ["NextAuth JWT session", "Authenticated user session state.", "Created during Google OAuth flow.", "Protects frontend routes only; backend still trusts anonymous API calls."],
            ],
            widths=[2400, 3000, 3000, 3100],
        ),
        caption("Table 12. Runtime state and persistence responsibilities."),
    ]

    body += [
        para("11. Quality, Testing, and Operations", style="Heading1"),
        para("The repository includes runnable scripts but does not yet include automated tests. The next quality milestone is to add focused backend service tests and frontend interaction tests around the most valuable flows."),
        para("Local runbook", style="Heading2"),
        bullet("Backend setup: create a virtual environment, install backend/requirements.txt, create backend/.env, set OPENAI_API_KEY, and run uvicorn backend.app.main:app --reload."),
        bullet("Frontend setup: enter frontend, create .env.local from .env.example, set auth variables, run npm install, then npm run dev."),
        bullet("Frontend scripts: npm run dev, npm run build, npm run start, npm run typecheck."),
        para("Recommended tests", style="Heading2"),
        bullet("Backend route tests for upload validation, URL ingestion errors, document listing, and chat error wrapping."),
        bullet("Service tests for chunk metadata, PDF/TXT/MD parsing, BM25 corpus filtering, reciprocal rank fusion ordering, and source chunk serialization."),
        bullet("Frontend tests for UploadPanel success/error states, DocumentLibrary failure summarization, ChatWorkspace document filtering, and auth redirects."),
        bullet("Integration smoke test that indexes a tiny text file and asks a question with a deterministic mocked model response."),
        para("Operational checklist", style="Heading2"),
        bullet("Confirm backend health at GET /health before using frontend workflows."),
        bullet("Ensure OpenAI quota is available before ingestion because embeddings are created at index time."),
        bullet("Keep backend/uploads and backend/chroma aligned when adding delete/reindex functionality."),
        bullet("Move from SQLite create_all to migrations before production use."),
        bullet("Use environment-specific CORS origins and secrets."),
    ]

    body += [
        para("12. Risks, Gaps, and Recommendations", style="Heading1"),
        table(t["risks"], widths=[1900, 4300, 3800]),
        caption("Table 13. Current risk register and practical next actions."),
        para("Near-term roadmap", style="Heading2"),
        bullet("Add backend authentication middleware that verifies NextAuth or another token issued to the frontend."),
        bullet("Add users and document ownership to the database, vector metadata, and query filters."),
        bullet("Add delete, reindex, and document detail endpoints."),
        bullet("Persist chat sessions and messages so conversations can be revisited."),
        bullet("Add test suites and continuous integration for backend type/smoke checks and frontend typecheck/build."),
        bullet("Introduce Alembic migrations and PostgreSQL-ready configuration."),
        bullet("Replace global CORS with environment-specific allowed origins."),
        bullet("Consolidate duplicate ingestion/config helper files."),
        bullet("Add observability: structured logs, request IDs, ingestion timing, token usage, and retrieval diagnostics."),
    ]

    body += [
        para("13. Glossary", style="Heading1"),
        merged_table(
            "Key Terms",
            [
                ["Term", "Meaning in this project"],
                ["RAG", "Retrieval-augmented generation: retrieve relevant indexed context before asking the model to answer."],
                ["Chunk", "A smaller passage produced from a document or webpage so retrieval can target relevant sections."],
                ["Embedding", "A vector representation of chunk text used for semantic similarity search."],
                ["BM25", "A lexical ranking method that rewards exact or near-exact query term overlap."],
                ["Reciprocal rank fusion", "A ranking technique that combines multiple result lists using rank positions instead of raw scores."],
                ["SourceChunk", "The frontend-visible evidence object returned with each answer."],
                ["DocumentRecord", "The SQL metadata record for a source document or URL."],
                ["Chroma", "The local persistent vector database used for chunk embeddings and metadata."],
            ],
            widths=[2500, 6500],
        ),
        caption("Table 14. Glossary for reviewers and future maintainers."),
    ]

    body += [
        para("14. Approval and Sign-Off", style="Heading1"),
        merged_table(
            "Review and Approval Form",
            [
                ["Role", "Name", "Signature", "Date", "Decision"],
                ["Project Owner", "", "", "", "Approved / Changes requested"],
                ["Backend Reviewer", "", "", "", "Approved / Changes requested"],
                ["Frontend Reviewer", "", "", "", "Approved / Changes requested"],
                ["Security Reviewer", "", "", "", "Approved / Changes requested"],
            ],
            widths=[1800, 2200, 2200, 1600, 2400],
        ),
        caption("Table 15. Signature block for project review, handoff, or portfolio approval."),
        para("Appendix A. File Inventory", style="Heading1"),
        table(t["backend_files"], widths=[2900, 1800, 5300]),
        caption("Appendix Table A1. Backend file-by-file inventory."),
        table(t["frontend_files"], widths=[3300, 1800, 4900]),
        caption("Appendix Table A2. Frontend file-by-file inventory."),
        code_block("""backend/app/api/routes/chat.py
backend/app/api/routes/documents.py
backend/app/api/routes/health.py
backend/app/config.py
backend/app/db.py
backend/app/models.py
backend/app/schemas/chat.py
backend/app/schemas/documents.py
backend/app/services/document_store.py
backend/app/services/ingestion.py
backend/app/services/rag_pipeline.py
backend/app/services/retrieval.py
backend/app/services/vector_store.py
frontend/src/app/page.tsx
frontend/src/app/documents/page.tsx
frontend/src/app/chat/page.tsx
frontend/src/app/settings/page.tsx
frontend/src/app/signin/page.tsx
frontend/src/app/signup/page.tsx
frontend/src/components/upload-panel.tsx
frontend/src/components/document-library.tsx
frontend/src/components/chat-workspace.tsx
frontend/src/components/sidebar.tsx
frontend/src/lib/api.ts
frontend/src/lib/auth.ts
frontend/src/types/api.ts"""),
        caption("Appendix Figure A1. Key source files summarized in this document."),
    ]

    sect = (
        '<w:sectPr>'
        '<w:headerReference w:type="default" r:id="rIdHeader1"/>'
        '<w:footerReference w:type="default" r:id="rIdFooter1"/>'
        '<w:pgSz w:w="12240" w:h="15840"/>'
        '<w:pgMar w:top="1080" w:right="900" w:bottom="900" w:left="900" w:header="450" w:footer="450" w:gutter="0"/>'
        '<w:cols w:space="720"/>'
        '<w:docGrid w:linePitch="360"/>'
        '</w:sectPr>'
    )
    return (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" '
        'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
        f"<w:body>{''.join(body)}{sect}</w:body></w:document>"
    )


def write_docx() -> None:
    content_types = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
  <Default Extension="xml" ContentType="application/xml"/>
  <Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>
  <Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/>
  <Override PartName="/word/settings.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.settings+xml"/>
  <Override PartName="/word/header1.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.header+xml"/>
  <Override PartName="/word/footer1.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.footer+xml"/>
  <Override PartName="/docProps/core.xml" ContentType="application/vnd.openxmlformats-package.core-properties+xml"/>
  <Override PartName="/docProps/app.xml" ContentType="application/vnd.openxmlformats-officedocument.extended-properties+xml"/>
</Types>
"""
    root_rels = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>
  <Relationship Id="rId2" Type="http://schemas.openxmlformats.org/package/2006/relationships/metadata/core-properties" Target="docProps/core.xml"/>
  <Relationship Id="rId3" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/extended-properties" Target="docProps/app.xml"/>
</Relationships>
"""
    doc_rels = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rIdStyles" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>
  <Relationship Id="rIdSettings" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/settings" Target="settings.xml"/>
  <Relationship Id="rIdHeader1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/header" Target="header1.xml"/>
  <Relationship Id="rIdFooter1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/footer" Target="footer1.xml"/>
</Relationships>
"""
    settings = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:settings xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
  <w:updateFields w:val="true"/>
  <w:zoom w:percent="100"/>
</w:settings>
"""
    today = date.today().isoformat()
    core = f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:dcterms="http://purl.org/dc/terms/" xmlns:dcmitype="http://purl.org/dc/dcmitype/" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">
  <dc:title>Ask My Doc Project Overview</dc:title>
  <dc:subject>Full-stack RAG architecture document</dc:subject>
  <dc:creator>Codex</dc:creator>
  <cp:keywords>FastAPI, Next.js, RAG, Chroma, LangChain, OpenAI</cp:keywords>
  <dcterms:created xsi:type="dcterms:W3CDTF">{today}T00:00:00Z</dcterms:created>
</cp:coreProperties>
"""
    app = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Properties xmlns="http://schemas.openxmlformats.org/officeDocument/2006/extended-properties" xmlns:vt="http://schemas.openxmlformats.org/officeDocument/2006/docPropsVTypes">
  <Application>Codex OOXML Generator</Application>
  <DocSecurity>0</DocSecurity>
  <ScaleCrop>false</ScaleCrop>
  <Company>Ask My Doc</Company>
</Properties>
"""
    with ZipFile(DOCX_PATH, "w", ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", content_types)
        z.writestr("_rels/.rels", root_rels)
        z.writestr("word/_rels/document.xml.rels", doc_rels)
        z.writestr("word/document.xml", build_document_xml())
        z.writestr("word/styles.xml", styles_xml())
        z.writestr("word/settings.xml", settings)
        z.writestr("word/header1.xml", header())
        z.writestr("word/footer1.xml", page_number_footer())
        z.writestr("docProps/core.xml", core)
        z.writestr("docProps/app.xml", app)


def write_markdown() -> None:
    md = f"""# Ask My Doc Project Overview

Generated on {date.today().isoformat()} from `/Users/vaibhavgupta/Documents/Projects/Ask_Doc`.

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
"""
    MD_PATH.write_text(md, encoding="utf-8")


if __name__ == "__main__":
    write_docx()
    write_markdown()
    print(DOCX_PATH)
    print(MD_PATH)
