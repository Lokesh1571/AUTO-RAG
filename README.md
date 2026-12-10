# AutoRAG Intermediate

A modular, local-first Retrieval-Augmented Generation (RAG) learning project. It ingests Markdown and text files, splits them into overlapping chunks, stores them in SQLite, retrieves relevant passages with BM25-style lexical scoring, and returns an evidence-grounded answer with source citations.

> **Scope:** This is an educational intermediate implementation. The answer generator is extractive (it selects and combines relevant sentences); it does not call an external LLM or claim to perform neural semantic search. This keeps the project runnable without API keys while making each RAG stage visible and replaceable.

## Features

- Ingest `.txt` and `.md` documents from a folder or through the API.
- Configurable chunk size and overlap.
- Persistent SQLite document and chunk store.
- BM25-style ranked retrieval with query-term matching.
- Evidence-grounded answers with document and chunk citations.
- FastAPI REST API and interactive Swagger UI.
- Command-line interface for ingestion, querying, and listing documents.
- Unit tests for chunking, retrieval, and answer generation.

## Architecture

```mermaid
flowchart TD
    A[Markdown / TXT files] --> B[Document Loader]
    B --> C[Text Normalizer]
    C --> D[Overlapping Chunker]
    D --> E[SQLite Repository]
    Q[User question] --> R[Query Processor]
    R --> S[BM25-style Retriever]
    E --> S
    S --> T[Ranked Evidence Chunks]
    T --> U[Extractive Answer Generator]
    U --> V[Answer + Citations]
    V --> W[CLI / FastAPI]
```

### Request flow

1. **Ingestion:** Read supported files and normalize whitespace.
2. **Chunking:** Split text into bounded chunks with overlap so context is not lost at boundaries.
3. **Storage:** Persist source metadata and chunks in SQLite.
4. **Retrieval:** Tokenize the question and rank chunks using a BM25-style score.
5. **Answering:** Select relevant sentences from the highest-ranked evidence. If no useful evidence is found, return an explicit not-found response.
6. **Citation:** Attach the source filename and chunk ID to every evidence item.

See [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) for component responsibilities and design decisions.

## Project structure

```text
AutoRAG-Intermediate/
├── autorag/
│   ├── __init__.py
│   ├── api.py              # FastAPI routes
│   ├── answer.py           # Extractive answer generation
│   ├── chunking.py         # Overlapping text chunking
│   ├── cli.py              # Command-line interface
│   ├── config.py           # Environment-based settings
│   ├── ingestion.py        # File loading and ingestion pipeline
│   ├── models.py           # Shared data models
│   ├── retrieval.py        # BM25-style retrieval
│   └── storage.py          # SQLite persistence
├── docs/
│   └── ARCHITECTURE.md
├── sample_data/
│   ├── ev_battery_basics.md
│   └── wiring_harness_basics.md
├── tests/
│   ├── test_answer.py
│   ├── test_chunking.py
│   └── test_retrieval.py
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## Requirements

- Python 3.10 or newer
- pip

## Installation

### 1. Extract and enter the project

```bash
unzip AutoRAG-Intermediate.zip
cd AutoRAG-Intermediate
```

### 2. Create a virtual environment

**macOS / Linux**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

**Windows PowerShell**

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Configure (optional)

```bash
cp .env.example .env
```

The project works with defaults; `.env` is optional. Set `AUTORAG_DB_PATH` to change the SQLite database location.

## Quick start

### Ingest the included sample documents

```bash
python -m autorag.cli ingest --path sample_data
```

### Ask a question

```bash
python -m autorag.cli ask --question "What is the purpose of a vehicle wiring harness?"
```

Try another question:

```bash
python -m autorag.cli ask --question "Why is cell balancing important in a battery pack?"
```

### List indexed documents

```bash
python -m autorag.cli documents
```

## Run the REST API

```bash
uvicorn autorag.api:app --reload
```

Open:

- API base: http://127.0.0.1:8000
- Swagger UI: http://127.0.0.1:8000/docs
- Health check: http://127.0.0.1:8000/health

### API examples

Ingest a local folder:

```bash
curl -X POST "http://127.0.0.1:8000/ingest" \
  -H "Content-Type: application/json" \
  -d '{"path":"sample_data"}'
```

Ask a question:

```bash
curl -X POST "http://127.0.0.1:8000/ask" \
  -H "Content-Type: application/json" \
  -d '{"question":"What does a BMS monitor?","top_k":4}'
```

Example response shape:

```json
{
  "answer": "A battery management system monitors ... [1]",
  "citations": [
    {
      "citation": 1,
      "document": "ev_battery_basics.md",
      "chunk_id": 3,
      "score": 2.41,
      "text": "..."
    }
  ],
  "found_evidence": true
}
```

Scores and exact answer wording depend on the indexed content.

## Run tests

```bash
python -m unittest discover -s tests -v
```

## Configuration

| Variable | Default | Description |
|---|---|---|
| `AUTORAG_DB_PATH` | `data/autorag.db` | SQLite database path |
| `AUTORAG_CHUNK_SIZE` | `900` | Maximum chunk size in characters |
| `AUTORAG_CHUNK_OVERLAP` | `150` | Overlap between adjacent chunks |
| `AUTORAG_TOP_K` | `5` | Default number of retrieved chunks |

## Limitations and next improvements

- Retrieval is lexical BM25-style ranking, not vector/embedding search. Synonyms may be missed.
- The answer generator is extractive, not a generative language model.
- Supported input formats are plain text and Markdown.
- This starter project is intended for local learning and is not hardened for production or multi-user deployment.

Suggested intermediate extensions: add PDF parsing, embedding-based vector retrieval, a cross-encoder reranker, an LLM provider adapter, document deletion/versioning, and authentication. Keep each addition behind a separate module/interface.

## Troubleshooting

- **No evidence found:** ingest documents first and use terms that appear in the source documents.
- **Module not found:** activate the virtual environment and install `requirements.txt` from the project root.
- **Database path issue:** ensure the parent directory is writable; the application creates it automatically.
- **Port already in use:** run `uvicorn autorag.api:app --port 8001 --reload`.

## License

This educational project is provided under the MIT License. See `LICENSE`.
