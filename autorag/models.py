"""Shared data structures used between pipeline stages."""
from dataclasses import dataclass

@dataclass
class Document:
    source: str
    text: str
    content_hash: str

@dataclass
class Chunk:
    document_id: int
    ordinal: int
    text: str

@dataclass
class RetrievedChunk:
    chunk_id: int
    document_id: int
    source: str
    ordinal: int
    text: str
    score: float
