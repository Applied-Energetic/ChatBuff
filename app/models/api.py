from __future__ import annotations

from pydantic import BaseModel, Field

from app.models.entities import (
    AnalysisSnapshotEntity,
    FavoriteQuoteEntity,
    MemoryDocumentEntity,
    QuoteEntity,
    SessionEntity,
    TranscriptChunkEntity,
)


class CreateSessionRequest(BaseModel):
    title: str = "Untitled conversation"


class AddTranscriptChunkRequest(BaseModel):
    text: str
    start_time: float
    end_time: float
    confidence: float = 1.0
    speaker: str | None = None


class ManualQuoteImportItem(BaseModel):
    text: str
    author: str = "Unknown"
    source_title: str = "Manual Import"
    source_type: str = "manual"
    tags: list[str] = Field(default_factory=list)
    context: str = ""
    origin: str = "manual"


class FavoriteCreateRequest(BaseModel):
    quote_id: str
    session_id: str | None = None
    note: str = ""


class SessionDetailResponse(BaseModel):
    session: SessionEntity
    recent_chunks: list[TranscriptChunkEntity]
    latest_snapshot: AnalysisSnapshotEntity | None = None
    memory_documents: list[MemoryDocumentEntity] = Field(default_factory=list)


class QuotesResponse(BaseModel):
    items: list[QuoteEntity]


class FavoritesResponse(BaseModel):
    items: list[FavoriteQuoteEntity]
