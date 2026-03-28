import json
from pathlib import Path
from typing import Any


class LocalDatabase:
    def __init__(self, root: str | Path):
        self.root = Path(root)
        self.root.mkdir(parents=True, exist_ok=True)
        self._bootstrap()

    def _bootstrap(self) -> None:
        defaults = {
            "sessions.json": [],
            "transcript_chunks.json": [],
            "analysis_snapshots.json": [],
            "memory_documents.json": [],
            "quotes.json": [],
            "favorites.json": [],
            "import_tasks.json": [],
        }
        for filename, payload in defaults.items():
            path = self.root / filename
            if not path.exists():
                path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")

    def read_table(self, table_name: str) -> list[dict[str, Any]]:
        path = self.root / f"{table_name}.json"
        if not path.exists():
            return []
        return json.loads(path.read_text(encoding="utf-8"))

    def write_table(self, table_name: str, rows: list[dict[str, Any]]) -> None:
        path = self.root / f"{table_name}.json"
        path.write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")
