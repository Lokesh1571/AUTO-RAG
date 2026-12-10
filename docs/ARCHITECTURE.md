# Architecture and Design

## 1. Overview

AutoRAG Intermediate follows a small, layered RAG design. Ingestion and question answering share the persistent repository but otherwise remain separate pipelines. The design favors understandable boundaries over framework-heavy abstractions.

## 2. Component diagram

```mermaid
flowchart LR
  subgraph Ingestion
    A[File system] --> B[ingestion.py]
    B --> C[chunking.py]
    C --> D[storage.py]
  end
  subgraph Question answering
    E[Question] --> F[retrieval.py]
    D --> F
    F --> G[answer.py]
    G --> H[Answer and citations]
  end
  I[cli.py] --> B
  I --> F
  J[api.py] --> B
  J --> F
  D <--> K[(SQLite)]
```

## 3. Modules

| Module | Responsibility | Input | Output |
|---|---|---|---|
| `config.py` | Read settings from environment | Environment variables | Settings object |
| `ingestion.py` | Discover and load `.txt` / `.md` files | Folder path | Normalized documents |
| `chunking.py` | Split text into overlapping pieces | Document text | Chunk records |
| `storage.py` | Persist documents and chunks | Document/chunk records | SQLite rows |
| `retrieval.py` | Tokenize query and rank chunks | Question, stored chunks | Ranked evidence |
| `answer.py` | Build answer from evidence sentences | Question, ranked evidence | Answer and citations |
| `cli.py` | Provide terminal commands | CLI arguments | Human-readable output |
| `api.py` | Expose HTTP endpoints | JSON requests | JSON responses |

## 4. Data model

- **Document:** unique ID, source filename, content hash, and ingestion timestamp.
- **Chunk:** unique ID, document ID, ordinal position, text, and token count.
- **Citation:** response-only reference to a document and chunk, with retrieval score and evidence text.

SQLite uses a unique content hash to avoid re-indexing an identical file. Re-ingesting a changed file updates its stored content and chunks.

## 5. Retrieval algorithm

The retriever uses a compact BM25-style lexical scoring function:

1. Lowercase and tokenize the question and each chunk.
2. Compute document frequency for query terms across the stored chunk set.
3. Calculate inverse document frequency and term-frequency saturation with chunk-length normalization.
4. Sort descending and return the best `top_k` chunks.

This is a useful baseline and does not require a vector database. It is not semantic retrieval: matching related concepts that share no terms requires embeddings or query expansion.

## 6. Answer generation and grounding

The answer module ranks sentences from retrieved chunks by overlap with the question terms. It selects a small number of sentences and appends citation markers such as `[1]`. The API returns the full citation objects so a client can display the exact supporting passage. When retrieval yields no meaningful overlap, the system says that the indexed documents do not contain enough evidence rather than inventing an answer.

## 7. Storage lifecycle

```mermaid
sequenceDiagram
  participant User
  participant Loader
  participant Chunker
  participant Store
  User->>Loader: ingest folder
  Loader->>Loader: read and normalize files
  Loader->>Chunker: document text
  Chunker-->>Loader: chunk list
  Loader->>Store: save document and chunks
  Store-->>User: ingestion summary
```

## 8. API contract

- `GET /health` — process and database health.
- `POST /ingest` — index a server-accessible folder path.
- `POST /ask` — retrieve evidence and construct a cited answer.
- `GET /documents` — list indexed document metadata.

For a deployed service, do not expose arbitrary server filesystem ingestion to untrusted users. Add path allow-lists, authentication, request limits, and tenant isolation before production use.

## 9. Extension points

To evolve this into a fuller RAG system:

1. Add parsers in `ingestion.py` while keeping a common document shape.
2. Add an embedding interface and vector index alongside lexical retrieval.
3. Combine lexical and vector scores for hybrid search.
4. Add a reranker before answer generation.
5. Add an LLM adapter that receives only retrieved evidence and requires citations.
6. Evaluate retrieval quality with a small question/expected-source dataset.
