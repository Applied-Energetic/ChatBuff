from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.core.database import LocalDatabase
from app.models.api import (
    AddTranscriptChunkRequest,
    CreateSessionRequest,
    FavoriteCreateRequest,
    FavoritesResponse,
    ManualQuoteImportItem,
    QuotesResponse,
    SessionDetailResponse,
)
from app.services.favorite_service import FavoriteService
from app.services.import_service import ImportService
from app.services.memory_service import MemoryService
from app.services.recommendation_service import RecommendationService
from app.services.session_service import SessionService
from app.services.transcript_service import TranscriptService

app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    description="Local-first conversation analysis and quote recommendation API.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

database = LocalDatabase(Path(settings.DATA_DIR))
session_service = SessionService(database)
transcript_service = TranscriptService(database)
memory_service = MemoryService(database)
recommendation_service = RecommendationService(database, memory_service)
favorite_service = FavoriteService(database)
import_service = ImportService(database)
import_service.ensure_seed_quotes(Path("app/db/seeds/quotes.json"))


@app.get("/")
async def root():
    return {
        "name": settings.PROJECT_NAME,
        "version": settings.VERSION,
        "provider": settings.LLM_PROVIDER,
        "status": "running",
    }


@app.get("/health")
async def health_check():
    return {"status": "ok"}


@app.get("/api/bootstrap")
async def bootstrap():
    sessions = session_service.list_sessions()
    latest_session = sessions[-1] if sessions else None
    return {
        "sessions": sessions,
        "latest_session": latest_session,
        "quotes_count": len(import_service.list_quotes()),
        "favorites_count": len(favorite_service.list_favorites()),
    }


@app.post("/api/sessions")
async def create_session(request: CreateSessionRequest):
    return session_service.create_session(request.title)


@app.get("/api/sessions/{session_id}", response_model=SessionDetailResponse)
async def get_session_detail(session_id: str):
    try:
        session = session_service.get_session(session_id)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail="Session not found") from exc
    return SessionDetailResponse(
        session=session,
        recent_chunks=transcript_service.get_recent_chunks(session_id),
        latest_snapshot=recommendation_service.latest_snapshot(session_id),
        memory_documents=memory_service.list_memory_documents(session_id),
    )


@app.post("/api/sessions/{session_id}/chunks")
async def add_transcript_chunk(session_id: str, request: AddTranscriptChunkRequest):
    try:
        session_service.get_session(session_id)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail="Session not found") from exc
    chunk = transcript_service.add_chunk(
        session_id=session_id,
        text=request.text,
        start_time=request.start_time,
        end_time=request.end_time,
        confidence=request.confidence,
        speaker=request.speaker,
    )
    return {"chunk": chunk}


@app.post("/api/sessions/{session_id}/analyze")
async def analyze_session(session_id: str):
    try:
        session_service.get_session(session_id)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail="Session not found") from exc
    return recommendation_service.generate_snapshot(session_id)


@app.get("/api/quotes", response_model=QuotesResponse)
async def list_quotes():
    return QuotesResponse(items=import_service.list_quotes())


@app.post("/api/quotes/import", response_model=QuotesResponse)
async def import_quotes(items: list[ManualQuoteImportItem]):
    created = import_service.import_quotes([item.model_dump() for item in items])
    return QuotesResponse(items=created)


@app.get("/api/favorites", response_model=FavoritesResponse)
async def list_favorites():
    return FavoritesResponse(items=favorite_service.list_favorites())


@app.post("/api/favorites")
async def add_favorite(request: FavoriteCreateRequest):
    return favorite_service.add_favorite(
        quote_id=request.quote_id,
        session_id=request.session_id,
        note=request.note,
    )


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
