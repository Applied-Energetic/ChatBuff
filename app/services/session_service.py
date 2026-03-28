from __future__ import annotations

from datetime import datetime, timezone
from uuid import uuid4

from app.core.database import LocalDatabase
from app.models.entities import SessionEntity


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


class SessionService:
    def __init__(self, db: LocalDatabase):
        self.db = db

    def create_session(self, title: str) -> SessionEntity:
        session = SessionEntity(id=uuid4().hex, title=title, started_at=utc_now())
        rows = self.db.read_table("sessions")
        rows.append(session.model_dump())
        self.db.write_table("sessions", rows)
        return session

    def list_sessions(self) -> list[SessionEntity]:
        return [SessionEntity(**row) for row in self.db.read_table("sessions")]

    def get_session(self, session_id: str) -> SessionEntity:
        for row in self.db.read_table("sessions"):
            if row["id"] == session_id:
                return SessionEntity(**row)
        raise KeyError(session_id)

    def update_summary(self, session_id: str, summary: str) -> SessionEntity:
        rows = self.db.read_table("sessions")
        updated: SessionEntity | None = None
        for index, row in enumerate(rows):
            if row["id"] == session_id:
                row["latest_summary"] = summary
                rows[index] = row
                updated = SessionEntity(**row)
                break
        if updated is None:
            raise KeyError(session_id)
        self.db.write_table("sessions", rows)
        return updated
