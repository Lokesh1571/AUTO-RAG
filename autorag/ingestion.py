"""Load supported files and send their chunks to persistent storage."""
import hashlib
from pathlib import Path
from typing import Dict, List
from .chunking import split_text
from .storage import SQLiteStore

SUPPORTED_EXTENSIONS = {".txt", ".md"}

def discover_files(path: Path) -> List[Path]:
    if path.is_file():
        files = [path]
    elif path.is_dir():
        files = sorted(p for p in path.rglob("*") if p.is_file())
    else:
        raise FileNotFoundError(f"Path does not exist: {path}")
    return [p for p in files if p.suffix.lower() in SUPPORTED_EXTENSIONS]

def ingest_path(path: str | Path, store: SQLiteStore, chunk_size: int, overlap: int) -> Dict[str, object]:
    root = Path(path).expanduser().resolve()
    files = discover_files(root)
    indexed, skipped, errors = [], [], []
    for file_path in files:
        try:
            text = file_path.read_text(encoding="utf-8-sig")
            if not text.strip():
                skipped.append(str(file_path))
                continue
            digest = hashlib.sha256(text.encode("utf-8")).hexdigest()
            chunks = split_text(text, chunk_size, overlap)
            if not chunks:
                skipped.append(str(file_path))
                continue
            relative_source = str(file_path.relative_to(root)) if root.is_dir() else file_path.name
            store.save_document(relative_source, digest, chunks)
            indexed.append({"source": relative_source, "chunks": len(chunks)})
        except (OSError, UnicodeError) as exc:
            errors.append({"file": str(file_path), "error": str(exc)})
    return {"indexed": indexed, "skipped": skipped, "errors": errors,
            "indexed_count": len(indexed), "error_count": len(errors)}
