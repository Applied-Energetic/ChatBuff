from __future__ import annotations

import json
from pathlib import Path
from uuid import uuid4

from app.core.database import LocalDatabase
from app.models.entities import QuoteEntity
from app.services.session_service import utc_now


class ImportService:
    def __init__(self, db: LocalDatabase):
        self.db = db

    def import_quotes(self, items: list[dict]) -> list[QuoteEntity]:
        rows = self.db.read_table("quotes")
        created: list[QuoteEntity] = []
        for item in items:
            quote = QuoteEntity(
                id=uuid4().hex,
                text=item["text"],
                author=item.get("author", "Unknown"),
                source_title=item.get("source_title", "Manual Import"),
                source_type=item.get("source_type", "manual"),
                tags=item.get("tags", []),
                context=item.get("context", ""),
                origin=item.get("origin", "manual"),
                created_at=utc_now(),
            )
            rows.append(quote.model_dump())
            created.append(quote)
        self.db.write_table("quotes", rows)
        return created

    def list_quotes(self) -> list[QuoteEntity]:
        return [QuoteEntity(**row) for row in self.db.read_table("quotes")]

    def ensure_seed_quotes(self, seed_path: str | Path) -> list[QuoteEntity]:
        if self.list_quotes():
            return self.list_quotes()

        path = Path(seed_path)
        if not path.exists():
            return []

        raw_items = json.loads(path.read_text(encoding="utf-8"))
        normalized = [
            {
                "text": item.get("quote", ""),
                "author": item.get("author", "Unknown"),
                "source_title": item.get("source", "Seed Data"),
                "source_type": item.get("type", "seed"),
                "tags": [item.get("category", "")] if item.get("category") else [],
                "context": item.get("context", ""),
                "origin": "seed",
            }
            for item in raw_items
            if item.get("quote")
        ]
        return self.import_quotes(normalized)
