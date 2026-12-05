from typing import Any
from pydantic import BaseModel


class QueryRequest(BaseModel):
    question: str


class SourceResponse(BaseModel):
    document_id: str
    title: str
    source: str
    chunk_id: str
    content: str
    score: float


class QueryResponse(BaseModel):
    answer: str
    sources: list[SourceResponse]
    abstained: bool
    timing: dict[str, float]
    trace: dict[str, Any]
