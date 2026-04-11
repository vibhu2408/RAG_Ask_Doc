from typing import List, Optional

from pydantic import BaseModel, Field


class AskRequest(BaseModel):
    question: str = Field(..., min_length=3)
    document_ids: Optional[List[int]] = None


class SourceChunk(BaseModel):
    document_id: Optional[int] = None
    title: Optional[str] = None
    chunk_id: Optional[str] = None
    score: Optional[float] = None
    content: str


class AskResponse(BaseModel):
    answer: str
    sources: List[SourceChunk]
