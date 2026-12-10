"""BM25-style lexical retrieval over stored chunks."""
import math
import re
from collections import Counter
from typing import List
from .models import RetrievedChunk
from .storage import SQLiteStore

_TOKEN_RE = re.compile(r"[a-zA-Z0-9]+")
_STOP_WORDS = {"a", "an", "and", "are", "as", "at", "be", "by", "for", "from", "how", "in", "is", "it", "of", "on", "or", "that", "the", "this", "to", "what", "when", "where", "which", "why", "with"}

def tokenize(text: str) -> List[str]:
    return [t for t in _TOKEN_RE.findall(text.lower()) if t not in _STOP_WORDS]

def retrieve(question: str, store: SQLiteStore, top_k: int = 5) -> List[RetrievedChunk]:
    query_terms = tokenize(question)
    if not query_terms or top_k <= 0:
        return []
    chunks = store.all_chunks()
    if not chunks:
        return []
    tokenized = [tokenize(c.text) for c in chunks]
    n = len(chunks)
    avg_len = sum(map(len, tokenized)) / max(n, 1)
    df = Counter(term for terms in tokenized for term in set(terms))
    scores = []
    k1, b = 1.5, 0.75
    for chunk, terms in zip(chunks, tokenized):
        counts = Counter(terms)
        length = len(terms)
        score = 0.0
        for term in set(query_terms):
            freq = counts[term]
            if not freq:
                continue
            idf = math.log(1 + (n - df[term] + 0.5) / (df[term] + 0.5))
            denominator = freq + k1 * (1 - b + b * length / max(avg_len, 1))
            score += idf * (freq * (k1 + 1)) / denominator
        if score > 0:
            chunk.score = score
            scores.append(chunk)
    return sorted(scores, key=lambda item: item.score, reverse=True)[:top_k]
