from typing import List

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.orm import Session

from backend.app.db import get_db
from backend.app.models import DocumentRecord
from backend.app.schemas import DocumentResponse, IngestUrlRequest
from backend.app.services.document_store import LocalDocumentStore
from backend.app.services.ingestion import IngestionService
from backend.app.services.vector_store import VectorStoreService


router = APIRouter(prefix="/api/v1/documents", tags=["documents"])

document_store = LocalDocumentStore()
ingestion_service = IngestionService()
vector_store_service = VectorStoreService()


@router.post("/upload", response_model=DocumentResponse)
def upload_document(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    if not file.filename:
        raise HTTPException(status_code=400, detail="Missing file name.")

    supported_suffixes = {".pdf", ".txt", ".md"}
    suffix = file.filename[file.filename.rfind(".") :].lower() if "." in file.filename else ""
    if suffix not in supported_suffixes:
        raise HTTPException(
            status_code=400,
            detail="Unsupported file type. Use PDF, TXT, or MD.",
        )

    stored_path, original_name = document_store.save_upload(file)
    record = DocumentRecord(
        source_type="file",
        title=original_name,
        source_path=stored_path,
        status="processing",
    )
    db.add(record)
    db.commit()
    db.refresh(record)

    try:
        chunks = ingestion_service.load_from_file(
            file_path=stored_path,
            title=record.title,
            document_id=record.id,
        )
        vector_store_service.add_documents(chunks)
        record.chunk_count = len(chunks)
        record.status = "indexed"
        record.summary = f"Indexed {len(chunks)} chunks from {record.title}."
        db.commit()
        db.refresh(record)
    except Exception as exc:
        record.status = "failed"
        record.summary = str(exc)
        db.commit()
        raise HTTPException(status_code=500, detail=f"Failed to ingest document: {exc}") from exc

    return record


@router.post("/ingest-url", response_model=DocumentResponse)
def ingest_url(payload: IngestUrlRequest, db: Session = Depends(get_db)):
    record = DocumentRecord(
        source_type="url",
        title=payload.title or payload.url,
        source_path=payload.url,
        status="processing",
    )
    db.add(record)
    db.commit()
    db.refresh(record)

    try:
        chunks = ingestion_service.load_from_url(
            url=payload.url,
            title=record.title,
            document_id=record.id,
        )
        vector_store_service.add_documents(chunks)
        record.chunk_count = len(chunks)
        record.status = "indexed"
        record.summary = f"Indexed {len(chunks)} chunks from {record.source_path}."
        db.commit()
        db.refresh(record)
    except Exception as exc:
        record.status = "failed"
        record.summary = str(exc)
        db.commit()
        raise HTTPException(status_code=500, detail=f"Failed to ingest URL: {exc}") from exc

    return record


@router.get("", response_model=List[DocumentResponse])
def list_documents(db: Session = Depends(get_db)):
    return db.query(DocumentRecord).order_by(DocumentRecord.created_at.desc()).all()
