from __future__ import annotations

import re
from collections import Counter
from uuid import uuid4

from app.core.database import LocalDatabase
from app.models.entities import AnalysisSnapshotEntity, QuoteEntity, RecommendationItem
from app.services.memory_service import MemoryService
from app.services.session_service import SessionService, utc_now
from app.services.transcript_service import TranscriptService


def tokenize(text: str) -> list[str]:
    normalized = re.sub(r"[^\w\u4e00-\u9fff]+", " ", text.lower())
    return [token for token in normalized.split() if token]


class RecommendationService:
    def __init__(self, db: LocalDatabase, memory_service: MemoryService):
        self.db = db
        self.memory_service = memory_service
        self.transcript_service = TranscriptService(db)
        self.session_service = SessionService(db)

    def _quote_rows(self) -> list[QuoteEntity]:
        return [QuoteEntity(**row) for row in self.db.read_table("quotes")]

    def _score_quote(self, quote: QuoteEntity, tokens: list[str]) -> float:
        if not tokens:
            return 0.0
        bag = Counter(tokens)
        quote_text = " ".join([quote.text, quote.context, " ".join(quote.tags), quote.source_title]).lower()
        return float(sum(freq for token, freq in bag.items() if token in quote_text))

    def _build_summary(self, transcript_text: str) -> str:
        compact = transcript_text.strip()
        if not compact:
            return "暂无足够内容生成摘要。"
        if len(compact) <= 80:
            return compact
        return compact[:80].rstrip() + "..."

    def generate_snapshot(self, session_id: str) -> AnalysisSnapshotEntity:
        chunks = self.transcript_service.get_recent_chunks(session_id)
        if not chunks:
            snapshot = AnalysisSnapshotEntity(
                id=uuid4().hex,
                session_id=session_id,
                window_start=0.0,
                window_end=0.0,
                summary="等待新的转写内容。",
                created_at=utc_now(),
            )
            self._save_snapshot(snapshot)
            return snapshot

        transcript_text = " ".join(chunk.text for chunk in chunks)
        tokens = tokenize(transcript_text)
        summary = self._build_summary(transcript_text)
        keywords = [token for token, _ in Counter(tokens).most_common(5)]
        topics = keywords[:3]
        ranked_quotes = sorted(
            ((quote, self._score_quote(quote, tokens)) for quote in self._quote_rows()),
            key=lambda item: item[1],
            reverse=True,
        )

        recommendations: list[RecommendationItem] = []
        for quote, score in ranked_quotes[:3]:
            if score <= 0 and recommendations:
                continue
            rationale = f"与你最近五分钟对话中的关键词“{'、'.join(keywords[:2] or ['对话'])}”相关。"
            recommendations.append(
                RecommendationItem(
                    quote_id=quote.id,
                    quote_text=quote.text,
                    author=quote.author,
                    source_title=quote.source_title,
                    rationale=rationale,
                    score=score,
                )
            )

        snapshot = AnalysisSnapshotEntity(
            id=uuid4().hex,
            session_id=session_id,
            window_start=min(chunk.start_time for chunk in chunks),
            window_end=max(chunk.end_time for chunk in chunks),
            summary=summary,
            topics=topics,
            keywords=keywords,
            mood="reflective" if keywords else "neutral",
            recommendations=recommendations,
            created_at=utc_now(),
        )
        self._save_snapshot(snapshot)
        self.memory_service.upsert_memory_document(
            session_id,
            "rolling",
            snapshot.window_start,
            snapshot.window_end,
            summary,
        )
        self.session_service.update_summary(session_id, summary)
        return snapshot

    def _save_snapshot(self, snapshot: AnalysisSnapshotEntity) -> None:
        rows = self.db.read_table("analysis_snapshots")
        rows.append(snapshot.model_dump())
        self.db.write_table("analysis_snapshots", rows)

    def list_snapshots(self, session_id: str) -> list[AnalysisSnapshotEntity]:
        rows = [
            AnalysisSnapshotEntity(**row)
            for row in self.db.read_table("analysis_snapshots")
            if row["session_id"] == session_id
        ]
        return sorted(rows, key=lambda item: item.created_at)

    def latest_snapshot(self, session_id: str) -> AnalysisSnapshotEntity | None:
        rows = self.list_snapshots(session_id)
        return rows[-1] if rows else None
