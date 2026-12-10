"""Command-line entry point for indexing and asking questions."""
import argparse
import json
from .answer import generate_answer
from .config import settings
from .ingestion import ingest_path
from .retrieval import retrieve
from .storage import SQLiteStore

def main():
    parser = argparse.ArgumentParser(prog="autorag", description="Local document RAG demo")
    sub = parser.add_subparsers(dest="command", required=True)
    ingest = sub.add_parser("ingest", help="Index a .txt/.md file or folder")
    ingest.add_argument("--path", required=True)
    ask = sub.add_parser("ask", help="Ask a question against indexed documents")
    ask.add_argument("--question", required=True)
    ask.add_argument("--top-k", type=int, default=settings.top_k)
    sub.add_parser("documents", help="List indexed documents")
    args = parser.parse_args()
    store = SQLiteStore(settings.db_path)
    if args.command == "ingest":
        result = ingest_path(args.path, store, settings.chunk_size, settings.chunk_overlap)
        print(json.dumps(result, indent=2))
    elif args.command == "ask":
        evidence = retrieve(args.question, store, args.top_k)
        result = generate_answer(args.question, evidence)
        print("\nANSWER\n" + result["answer"])
        if result["citations"]:
            print("\nSOURCES")
            for citation in result["citations"]:
                print(f"[{citation['citation']}] {citation['document']} (chunk {citation['chunk_id']}, score {citation['score']})")
                print(f"    {citation['text'][:280]}...")
    else:
        print(json.dumps(store.list_documents(), indent=2))

if __name__ == "__main__":
    main()
