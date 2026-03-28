import shutil
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch


class LocalWorkflowTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = Path(tempfile.mkdtemp(prefix="chatbuff-test-"))
        self.addCleanup(lambda: shutil.rmtree(self.temp_dir, ignore_errors=True))

    def test_session_transcript_analysis_and_favorites_flow(self):
        from app.core.database import LocalDatabase
        from app.services.session_service import SessionService
        from app.services.transcript_service import TranscriptService
        from app.services.import_service import ImportService
        from app.services.recommendation_service import RecommendationService
        from app.services.favorite_service import FavoriteService
        from app.services.memory_service import MemoryService

        db = LocalDatabase(self.temp_dir)
        session_service = SessionService(db)
        transcript_service = TranscriptService(db)
        import_service = ImportService(db)
        memory_service = MemoryService(db)
        recommendation_service = RecommendationService(db, memory_service)
        favorite_service = FavoriteService(db)

        imported = import_service.import_quotes(
            [
                {
                    "text": "真正重要的不是你看见了什么，而是你选择如何理解。",
                    "author": "佚名",
                    "source_title": "测试书籍",
                    "source_type": "book",
                    "tags": ["理解", "对话"],
                    "context": "适合对深入表达和理解类话题做回应",
                    "origin": "manual",
                }
            ]
        )
        self.assertEqual(len(imported), 1)

        session = session_service.create_session(title="Evening chat")
        transcript_service.add_chunk(
            session_id=session.id,
            text="我们刚才一直在聊沟通和理解别人这件事。",
            start_time=0.0,
            end_time=8.0,
        )

        snapshot = recommendation_service.generate_snapshot(session.id)

        self.assertEqual(snapshot.session_id, session.id)
        self.assertTrue(snapshot.summary)
        self.assertGreaterEqual(len(snapshot.recommendations), 1)
        self.assertEqual(snapshot.recommendations[0].quote_id, imported[0].id)

        favorites = favorite_service.add_favorite(
            quote_id=imported[0].id,
            session_id=session.id,
            note="适合沟通场景",
        )
        self.assertEqual(favorites.quote_id, imported[0].id)
        self.assertEqual(len(favorite_service.list_favorites()), 1)

        memory_docs = memory_service.list_memory_documents(session.id)
        self.assertEqual(len(memory_docs), 1)
        self.assertEqual(memory_docs[0].level, "rolling")

    def test_recent_window_limits_old_transcript_chunks(self):
        from app.core.database import LocalDatabase
        from app.services.session_service import SessionService
        from app.services.transcript_service import TranscriptService

        db = LocalDatabase(self.temp_dir)
        session_service = SessionService(db)
        transcript_service = TranscriptService(db)

        session = session_service.create_session(title="Window test")
        transcript_service.add_chunk(session.id, "old", 0.0, 1.0)
        transcript_service.add_chunk(session.id, "recent", 400.0, 401.0)

        recent = transcript_service.get_recent_chunks(session.id, now=401.0, window_seconds=300)

        self.assertEqual([chunk.text for chunk in recent], ["recent"])

    def test_api_routes_support_bootstrap_import_and_analysis(self):
        temp_data_dir = self.temp_dir / "api-data"
        with patch.dict("os.environ", {"DATA_DIR": str(temp_data_dir)}):
            from fastapi.testclient import TestClient
            from app.main import app

            client = TestClient(app)

            session = client.post("/api/sessions", json={"title": "API test"}).json()
            session_id = session["id"]

            client.post(
                f"/api/quotes/import",
                json=[
                    {
                        "text": "理解别人，有时比证明自己更重要。",
                        "author": "测试作者",
                        "source_title": "测试来源",
                        "source_type": "manual",
                        "tags": ["理解"],
                        "context": "适用于聊天中的同理心场景",
                    }
                ],
            )

            client.post(
                f"/api/sessions/{session_id}/chunks",
                json={
                    "text": "我们聊到了理解彼此和沟通方式。",
                    "start_time": 0,
                    "end_time": 10,
                    "confidence": 1,
                },
            )

            snapshot = client.post(f"/api/sessions/{session_id}/analyze").json()

            self.assertEqual(snapshot["session_id"], session_id)
            self.assertGreaterEqual(len(snapshot["recommendations"]), 1)


if __name__ == "__main__":
    unittest.main()
