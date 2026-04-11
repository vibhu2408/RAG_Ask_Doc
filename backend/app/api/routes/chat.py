from fastapi import APIRouter, HTTPException

from backend.app.schemas import AskRequest, AskResponse
from backend.app.services.rag_pipeline import RagPipelineService
from backend.app.services.retrieval import HybridRetrievalService
from backend.app.services.vector_store import VectorStoreService


router = APIRouter(prefix="/api/v1/chat", tags=["chat"])

vector_store_service = VectorStoreService()
retrieval_service = HybridRetrievalService(vector_store_service=vector_store_service)
rag_pipeline_service = RagPipelineService(retrieval_service=retrieval_service)


@router.post("/ask", response_model=AskResponse)
def ask_question(payload: AskRequest) -> AskResponse:
    try:
        return rag_pipeline_service.answer(
            question=payload.question,
            document_ids=payload.document_ids,
        )
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Failed to answer question: {exc}") from exc
