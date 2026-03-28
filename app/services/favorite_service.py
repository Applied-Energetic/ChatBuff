from __future__ import annotations

from uuid import uuid4

from app.core.database import LocalDatabase
from app.models.entities import FavoriteQuoteEntity
from app.services.session_service import utc_now


class FavoriteService:
    def __init__(self, db: LocalDatabase):
        self.db = db

    def add_favorite(self, quote_id: str, session_id: str | None = None, note: str = "") -> FavoriteQuoteEntity:
        favorite = FavoriteQuoteEntity(
            id=uuid4().hex,
            quote_id=quote_id,
            session_id=session_id,
            note=note,
            created_at=utc_now(),
        )
        rows = self.db.read_table("favorites")
        rows.append(favorite.model_dump())
        self.db.write_table("favorites", rows)
        return favorite

    def list_favorites(self) -> list[FavoriteQuoteEntity]:
        return [FavoriteQuoteEntity(**row) for row in self.db.read_table("favorites")]
