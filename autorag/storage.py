"""SQLite persistence for documents and text chunks."""
import sqlite3
from pathlib import Path
from typing import Iterable, List
from .models import Chunk, RetrievedChunk

class SQLiteStore:
    def __init__(self, db_path: Path | str):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.initialize()

    def connect(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        return conn

    def initialize(self):
        with self.connect() as conn:
            conn.executescript("""
                CREATE TABLE IF NOT EXISTS documents (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    source TEXT NOT NULL,
                    content_hash TEXT NOT NULL UNIQUE,
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                );
                CREATE TABLE IF NOT EXISTS chunks (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    document_id INTEGER NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
                    ordinal INTEGER NOT NULL,
                    text TEXT NOT NULL,
                    UNIQUE(document_id, ordinal)
                );
                CREATE INDEX IF NOT EXISTS idx_chunks_document ON chunks(document_id);
            """)

    def save_document(self, source: str, content_hash: str, chunks: Iterable[str]) -> int:
        chunk_list = list(chunks)
        with self.connect() as conn:
            existing = conn.execute("SELECT id FROM documents WHERE content_hash=?", (content_hash,)).fetchone()
            if existing:
                return int(existing["id"])
            cur = conn.execute("INSERT INTO documents(source, content_hash) VALUES (?, ?)", (source, content_hash))
            doc_id = int(cur.lastrowid)
            conn.executemany("INSERT INTO chunks(document_id, ordinal, text) VALUES (?, ?, ?)",
                             [(doc_id, i, chunk) for i, chunk in enumerate(chunk_list)])
            return doc_id

    def all_chunks(self) -> List[RetrievedChunk]:
        with self.connect() as conn:
            rows = conn.execute("""SELECT c.id chunk_id, c.document_id, d.source, c.ordinal, c.text
                FROM chunks c JOIN documents d ON d.id=c.document_id""").fetchall()
        return [RetrievedChunk(int(r["chunk_id"]), int(r["document_id"]), r["source"],
                               int(r["ordinal"]), r["text"], 0.0) for r in rows]

    def list_documents(self):
        with self.connect() as conn:
            return [dict(r) for r in conn.execute("""SELECT d.id, d.source, d.created_at,
                COUNT(c.id) AS chunk_count FROM documents d LEFT JOIN chunks c ON c.document_id=d.id
                GROUP BY d.id ORDER BY d.id DESC""").fetchall()]

    def health(self) -> bool:
        with self.connect() as conn:
            return conn.execute("SELECT 1").fetchone()[0] == 1
