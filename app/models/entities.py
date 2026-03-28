from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field


class SessionEntity(BaseModel):
    id: str
    title: str
    started_at: str
    ended_at: str | None = None
    status: Literal["active", "stopped"] = "active"
    source_device: str = "browser"
    latest_summary: str = ""


class TranscriptChunkEntity(BaseModel):
    id: str
    session_id: str
    text: str
    start_time: float
    end_time: float
    created_at: str
    confidence: float = 1.0
    speaker: str | None = None


class RecommendationItem(BaseModel):
    quote_id: str
    quote_text: str
    author: str
    source_title: str
    rationale: str
    score: float


class AnalysisSnapshotEntity(BaseModel):
    id: str
    session_id: str
    window_start: float
    window_end: float
    summary: str
    topics: list[str] = Field(default_factory=list)
    keywords: list[str] = Field(default_factory=list)
    mood: str = "neutral"
    recommendations: list[RecommendationItem] = Field(default_factory=list)
    created_at: str


class MemoryDocumentEntity(BaseModel):
    id: str
    session_id: str
    level: Literal["rolling", "stage", "session"]
    source_range_start: float
    source_range_end: float
    content: str
    created_at: str


class QuoteEntity(BaseModel):
    id: str
    text: str
    author: str
    source_title: str
    source_type: str
    tags: list[str] = Field(default_factory=list)
    context: str = ""
    origin: Literal["seed", "manual", "book_import"] = "manual"
    created_at: str


class FavoriteQuoteEntity(BaseModel):
    id: str
    quote_id: str
    session_id: str | None = None
    note: str = ""
    created_at: str


class ImportTaskEntity(BaseModel):
    id: str
    book_title: str
    status: Literal["pending", "running", "completed", "failed"] = "pending"
    query: str = ""
    result_count: int = 0
    started_at: str | None = None
    finished_at: str | None = None
    error_message: str = ""
