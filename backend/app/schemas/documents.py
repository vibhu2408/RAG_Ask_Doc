from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict


class DocumentResponse(BaseModel):
    id: int
    source_type: str
    title: str
    source_path: str
    status: str
    chunk_count: int
    summary: Optional[str]
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class IngestUrlRequest(BaseModel):
    url: str
    title: Optional[str] = None
