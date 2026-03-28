from __future__ import annotations

from uuid import uuid4

from app.core.database import LocalDatabase
from app.models.entities import TranscriptChunkEntity
from app.services.session_service import utc_now


class TranscriptService:
    def __init__(self, db: LocalDatabase):
        self.db = db

    def add_chunk(
        self,
        session_id: str,
        text: str,
        start_time: float,
        end_time: float,
        confidence: float = 1.0,
        speaker: str | None = None,
    ) -> TranscriptChunkEntity:
        chunk = TranscriptChunkEntity(
            id=uuid4().hex,
            session_id=session_id,
            text=text,
            start_time=start_time,
            end_time=end_time,
            created_at=utc_now(),
            confidence=confidence,
            speaker=speaker,
        )
        rows = self.db.read_table("transcript_chunks")
        rows.append(chunk.model_dump())
        self.db.write_table("transcript_chunks", rows)
        return chunk

    def list_chunks(self, session_id: str) -> list[TranscriptChunkEntity]:
        rows = [
            TranscriptChunkEntity(**row)
            for row in self.db.read_table("transcript_chunks")
            if row["session_id"] == session_id
        ]
        return sorted(rows, key=lambda item: item.start_time)

    def get_recent_chunks(self, session_id: str, now: float | None = None, window_seconds: float = 300.0) -> list[TranscriptChunkEntity]:
        rows = self.list_chunks(session_id)
        if not rows:
            return []
        if now is None:
            now = max(chunk.end_time for chunk in rows)
        lower_bound = now - window_seconds
        return [chunk for chunk in rows if chunk.end_time >= lower_bound]
