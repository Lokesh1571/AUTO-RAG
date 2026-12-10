"""FastAPI application exposing ingestion and question-answering endpoints."""
from pathlib import Path
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from .answer import generate_answer
from .config import settings
from .ingestion import ingest_path
from .retrieval import retrieve
from .storage import SQLiteStore

app = FastAPI(title="AutoRAG Intermediate API", version="1.0.0",
              description="Local document ingestion, lexical retrieval, and cited extractive answers.")
store = SQLiteStore(settings.db_path)

class IngestRequest(BaseModel):
    path: str = Field(..., description="Folder or .txt/.md file path visible to the API process")

class AskRequest(BaseModel):
    question: str = Field(..., min_length=3, max_length=2000)
    top_k: int = Field(default=settings.top_k, ge=1, le=20)

@app.get("/health")
def health():
    return {"status": "ok", "database": store.health()}

@app.post("/ingest")
def ingest(request: IngestRequest):
    try:
        return ingest_path(Path(request.path), store, settings.chunk_size, settings.chunk_overlap)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

@app.post("/ask")
def ask(request: AskRequest):
    evidence = retrieve(request.question, store, request.top_k)
    result = generate_answer(request.question, evidence)
    result["question"] = request.question
    return result

@app.get("/documents")
def documents():
    return {"documents": store.list_documents()}
