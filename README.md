# AutoRAG – Intermediate Level

### A Modular Retrieval-Augmented Generation (RAG) System

AutoRAG is an intermediate-level Python project that demonstrates how to build a document-based question-answering system using Retrieval-Augmented Generation (RAG) concepts.

The system allows users to ingest documents, split them into smaller text chunks, store them in an SQLite database, retrieve relevant information using BM25-style lexical search, and generate answers with source citations.

The project follows a modular architecture, making it easier to understand, maintain, and extend with advanced RAG technologies.

---

## 1. Project Overview

Traditional question-answering systems may generate responses without referring to a specific knowledge source. AutoRAG addresses this limitation by retrieving relevant information from user-provided documents before constructing an answer.

The project implements the following workflow:

1. Document ingestion
2. Text preprocessing and normalization
3. Text chunking with overlap
4. Document and chunk storage
5. Relevant information retrieval
6. Evidence-based answer generation
7. Source citation generation

**Note:** This implementation uses BM25-style lexical retrieval and extractive answer generation. It does not currently use an external LLM, embeddings, or a vector database. It is designed as a learning foundation for understanding RAG architecture.

---

## 2. Key Features

- **Document Ingestion:** Supports Markdown (`.md`) and plain text (`.txt`) files.
- **Text Preprocessing:** Normalizes whitespace and removes unnecessary formatting differences.
- **Text Chunking:** Divides large documents into smaller chunks with configurable overlap.
- **Persistent Storage:** Stores document metadata and text chunks using SQLite.
- **Information Retrieval:** Uses BM25-style lexical scoring to identify relevant document chunks.
- **Answer Generation:** Constructs answers using relevant sentences from retrieved documents.
- **Source Citations:** Provides document names, chunk IDs, and retrieval scores.
- **REST API:** Provides FastAPI endpoints for document ingestion and question answering.
- **Command-Line Interface:** Supports document indexing, querying, and document listing.
- **Unit Testing:** Includes tests for chunking, retrieval, and answer generation.

---

## 3. System Architecture

The application follows a modular architecture with two primary workflows: document ingestion and question answering.

### Architecture Diagram

```mermaid
flowchart TD
    A["Input Documents (.md / .txt"] --> B["Document Loader"]
    B --> C["Text Preprocessing"]
    C --> D["Text Chunking"]
    D --> E["SQLite Database"]

    F["User Question"] --> G["Query Processing"]
    G --> H["BM25-style Retrieval"]
    E --> H

    H --> I["Relevant Document Chunks"]
    I --> J["Extractive Answer Generation"]
    J --> K["Answer with Citations"]

    K --> L["CLI / FastAPI"]
```

### Architecture Components

| Component | Description |
|---|---|
| Document Loader | Reads Markdown and text files. |
| Text Preprocessing | Normalizes the extracted text. |
| Text Chunking | Splits documents into smaller overlapping chunks. |
| SQLite Storage | Stores document metadata and chunks. |
| Query Processing | Tokenizes the user's question. |
| Retrieval Engine | Ranks relevant chunks using BM25-style scoring. |
| Answer Generator | Selects relevant sentences from retrieved evidence. |
| Citation Generator | Associates answers with their source documents. |
| FastAPI | Exposes the functionality through REST endpoints. |

For a detailed technical explanation, refer to [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md).

---

## 4. Project Folder Structure

```text
AutoRAG-Intermediate/
│
├── autorag/
│   ├── __init__.py
│   ├── api.py
│   ├── answer.py
│   ├── chunking.py
│   ├── cli.py
│   ├── config.py
│   ├── ingestion.py
│   ├── models.py
│   ├── retrieval.py
│   └── storage.py
│
├── docs/
│   └── ARCHITECTURE.md
│
├── sample_data/
│   ├── ev_battery_basics.md
│   └── wiring_harness_basics.md
│
├── tests/
│   ├── test_answer.py
│   ├── test_chunking.py
│   └── test_retrieval.py
│
├── data/
│   └── autorag.db
│
├── .env.example
├── .gitignore
├── LICENSE
├── requirements.txt
└── README.md
```

### Important Python Modules

| File | Responsibility |
|---|---|
| `api.py` | Implements FastAPI endpoints. |
| `answer.py` | Generates evidence-based answers and citations. |
| `chunking.py` | Performs text normalization and chunk splitting. |
| `cli.py` | Provides command-line operations. |
| `config.py` | Manages application configuration. |
| `ingestion.py` | Loads and indexes documents. |
| `models.py` | Defines shared data structures. |
| `retrieval.py` | Implements BM25-style retrieval. |
| `storage.py` | Manages SQLite database operations. |

---

## 5. Technologies Used

| Technology | Purpose |
|---|---|
| Python 3.10+ | Core programming language |
| SQLite | Database and persistent storage |
| FastAPI | REST API development |
| Uvicorn | API server |
| Pydantic | Request validation |
| BM25-style scoring | Document retrieval |
| Unittest | Unit testing |
| Git & GitHub | Version control |

---

## 6. Installation and Setup

### Prerequisites

Make sure the following are installed:

- Python 3.10 or above
- pip
- Git
- VS Code or another Python IDE

### Step 1: Clone the Repository

```bash
git clone https://github.com/Lokesh1571/AUTO-RAG.git
```

Navigate into the project directory:

```bash
cd AUTO-RAG
```

### Step 2: Create a Virtual Environment

For macOS and Linux:

```bash
python3 -m venv .venv
```

Activate the environment:

```bash
source .venv/bin/activate
```

For Windows:

```powershell
py -m venv .venv
.venv\Scripts\activate
```

### Step 3: Install Dependencies

```bash
python3 -m pip install --upgrade pip
```

```bash
python3 -m pip install -r requirements.txt
```

### Step 4: Configure Environment Variables (Optional)

Refer to `.env.example` for the available settings.

The application reads configuration from environment variables. A `.env` file is not automatically loaded.

Example for macOS/Linux:

```bash
export AUTORAG_DB_PATH="data/autorag.db"
export AUTORAG_CHUNK_SIZE="900"
export AUTORAG_CHUNK_OVERLAP="150"
export AUTORAG_TOP_K="5"
```

---

## 7. Running the Project

### Step 1: Ingest Documents

The project includes sample documents related to electric vehicle batteries and vehicle wiring harnesses.

Run:

```bash
python3 -m autorag.cli ingest --path sample_data
```

Example output:

```json
{
  "indexed": [
    {
      "source": "ev_battery_basics.md",
      "chunks": 2
    },
    {
      "source": "wiring_harness_basics.md",
      "chunks": 2
    }
  ],
  "skipped": [],
  "errors": [],
  "indexed_count": 2,
  "error_count": 0
}
```

The exact chunk counts depend on the configured chunk size and document content.

### Step 2: Ask Questions

After indexing the documents, run:

```bash
python3 -m autorag.cli ask --question "What does a BMS monitor?"
```

Additional example questions:

```bash
python3 -m autorag.cli ask --question "Explain EV battery basics."
```

```bash
python3 -m autorag.cli ask --question "What are the functions of a wiring harness?"
```

```bash
python3 -m autorag.cli ask --question "Why is cell balancing important?"
```

The system retrieves relevant document chunks and generates an answer with citations.

### Step 3: List Indexed Documents

```bash
python3 -m autorag.cli documents
```

This displays the documents currently stored in the SQLite database.

---

## 8. REST API Implementation

AutoRAG uses FastAPI to expose its document ingestion and question-answering functionality through HTTP endpoints.

### Start the API Server

```bash
python3 -m uvicorn autorag.api:app --reload
```

Once the server starts, access:

| Resource | URL |
|---|---|
| API Base URL | http://127.0.0.1:8000 |
| Swagger Documentation | http://127.0.0.1:8000/docs |
| Health Check | http://127.0.0.1:8000/health |

### Available API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Checks application and database health. |
| POST | `/ingest` | Ingests documents from a server-accessible path. |
| POST | `/ask` | Retrieves information and generates an answer. |
| GET | `/documents` | Lists indexed documents. |

### Example 1: Document Ingestion

Endpoint:

```http
POST /ingest
```

Request:

```json
{
  "path": "sample_data"
}
```

### Example 2: Ask a Question

Endpoint:

```http
POST /ask
```

Request:

```json
{
  "question": "What does a BMS monitor?",
  "top_k": 4
}
```

Example response structure:

```json
{
  "answer": "A battery management system monitors cell voltages, pack current, and temperatures. [1]",
  "citations": [
    {
      "citation": 1,
      "document": "ev_battery_basics.md",
      "chunk_id": 1,
      "score": 2.41,
      "text": "Relevant source passage..."
    }
  ],
  "found_evidence": true,
  "question": "What does a BMS monitor?"
}
```

The actual response depends on the indexed documents and retrieval results.

### Example 3: Health Check

Endpoint:

```http
GET /health
```

Expected response structure:

```json
{
  "status": "ok",
  "database": true
}
```

---

## 9. Database Design

AutoRAG uses SQLite for persistent document and chunk storage.

### Documents Table

Stores document metadata.

| Column | Description |
|---|---|
| id | Unique document identifier |
| source | Source filename |
| content_hash | SHA-256 content hash |
| created_at | Document ingestion timestamp |

### Chunks Table

Stores the individual document chunks.

| Column | Description |
|---|---|
| id | Unique chunk identifier |
| document_id | Associated document ID |
| ordinal | Chunk position |
| text | Actual chunk content |

The database uses a foreign key relationship between documents and chunks.

A unique content hash prevents identical document content from being inserted multiple times.

---

## 10. Retrieval and Answer Generation

### BM25-Style Retrieval

The retrieval module uses lexical matching to rank document chunks according to their relevance to the user's question.

The implementation considers:

- Query term frequency in each chunk.
- Inverse document frequency.
- Chunk length normalization.
- Configurable number of retrieved chunks (`top_k`).

The highest-scoring chunks are selected as evidence.

### Extractive Answer Generation

The answer module:

1. Receives the user's question.
2. Processes the retrieved chunks.
3. Identifies sentences containing overlapping query terms.
4. Selects up to three relevant sentences.
5. Attaches source citations.
6. Returns an explicit message if sufficient evidence is unavailable.

This implementation is extractive rather than LLM-generated.

---

## 11. Configuration Parameters

The application supports the following environment variables:

| Variable | Default Value | Description |
|---|---|---|
| `AUTORAG_DB_PATH` | `data/autorag.db` | SQLite database location |
| `AUTORAG_CHUNK_SIZE` | `900` | Maximum chunk size in characters |
| `AUTORAG_CHUNK_OVERLAP` | `150` | Overlapping characters between chunks |
| `AUTORAG_TOP_K` | `5` | Default number of retrieved chunks |

---

## 12. Testing

The project includes unit tests for its primary components.

Run the complete test suite:

```bash
python3 -m unittest discover -s tests -v
```

Test coverage includes:

- Text normalization and chunking.
- Chunk overlap validation.
- Document retrieval.
- Retrieval ranking.
- Evidence-based answer generation.
- Citation generation.

---

## 13. Current Limitations

The current implementation is an educational RAG foundation and has the following limitations:

1. Supports only Markdown and plain text documents.
2. Uses lexical retrieval instead of embedding-based semantic search.
3. Does not currently integrate an external LLM.
4. Uses extractive answer generation.
5. Does not include authentication or multi-user access control.
6. Does not provide production-level security hardening.

---

## 14. Future Enhancements

The following features can be added to evolve AutoRAG into an advanced RAG platform:

- PDF and DOCX document ingestion.
- Embedding-based semantic retrieval.
- Vector database integration using FAISS, ChromaDB, or another vector store.
- Hybrid search combining BM25 and vector retrieval.
- Cross-encoder reranking.
- LLM integration using OpenAI or other providers.
- Conversational memory and chat history.
- Document management and deletion.
- Streamlit-based user interface.
- Authentication and access control.
- Retrieval evaluation and performance monitoring.

---

## 15. Learning Outcomes

This project demonstrates practical implementation of:

- Retrieval-Augmented Generation architecture.
- Document processing and preprocessing.
- Text chunking strategies.
- Database integration using SQLite.
- BM25-style information retrieval.
- Evidence-based question answering.
- REST API development using FastAPI.
- Modular Python application development.
- Unit testing and version control.

---

## 16. Author

**Thribuvanesh K.**

GitHub: [Lokesh1571](https://github.com/Lokesh1571)

Project Repository: [AUTO-RAG](https://github.com/Lokesh1571/AUTO-RAG)

---

## License

This project is distributed under the MIT License. See the [LICENSE](LICENSE) file for details.

---

**AutoRAG – Building a Foundation for Intelligent Document Retrieval and Question Answering.**