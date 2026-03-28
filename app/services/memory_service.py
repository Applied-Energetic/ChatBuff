from __future__ import annotations

from uuid import uuid4

from app.core.database import LocalDatabase
from app.models.entities import MemoryDocumentEntity
from app.services.session_service import utc_now


class MemoryService:
    def __init__(self, db: LocalDatabase):
        self.db = db

    def upsert_memory_document(
        self,
        session_id: str,
        level: str,
        source_range_start: float,
        source_range_end: float,
        content: str,
    ) -> MemoryDocumentEntity:
        rows = self.db.read_table("memory_documents")
        entity = None
        for index, row in enumerate(rows):
            if row["session_id"] == session_id and row["level"] == level:
                row["source_range_start"] = source_range_start
                row["source_range_end"] = source_range_end
                row["content"] = content
                row["created_at"] = utc_now()
                rows[index] = row
                entity = MemoryDocumentEntity(**row)
                break
        if entity is None:
            entity = MemoryDocumentEntity(
                id=uuid4().hex,
                session_id=session_id,
                level=level,
                source_range_start=source_range_start,
                source_range_end=source_range_end,
                content=content,
                created_at=utc_now(),
            )
            rows.append(entity.model_dump())
        self.db.write_table("memory_documents", rows)
        return entity

    def list_memory_documents(self, session_id: str) -> list[MemoryDocumentEntity]:
        rows = [
            MemoryDocumentEntity(**row)
            for row in self.db.read_table("memory_documents")
            if row["session_id"] == session_id
        ]
        return sorted(rows, key=lambda item: item.created_at)
