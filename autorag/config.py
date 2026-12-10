"""Application configuration loaded from environment variables."""
import os
from dataclasses import dataclass
from pathlib import Path

@dataclass(frozen=True)
class Settings:
    db_path: Path = Path(os.getenv("AUTORAG_DB_PATH", "data/autorag.db"))
    chunk_size: int = int(os.getenv("AUTORAG_CHUNK_SIZE", "900"))
    chunk_overlap: int = int(os.getenv("AUTORAG_CHUNK_OVERLAP", "150"))
    top_k: int = int(os.getenv("AUTORAG_TOP_K", "5"))

    def validate(self) -> None:
        if self.chunk_size < 100:
            raise ValueError("AUTORAG_CHUNK_SIZE must be at least 100")
        if self.chunk_overlap < 0 or self.chunk_overlap >= self.chunk_size:
            raise ValueError("AUTORAG_CHUNK_OVERLAP must be >= 0 and smaller than chunk size")
        if self.top_k < 1:
            raise ValueError("AUTORAG_TOP_K must be at least 1")

settings = Settings()
settings.validate()
