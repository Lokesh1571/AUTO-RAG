"""Evidence-first extractive answer construction."""
import re
from typing import Dict, List
from .models import RetrievedChunk
from .retrieval import tokenize

def generate_answer(question: str, evidence: List[RetrievedChunk]) -> Dict[str, object]:
    if not evidence:
        return {"answer": "I couldn't find relevant evidence in the indexed documents.",
                "citations": [], "found_evidence": False}
    query_terms = set(tokenize(question))
    candidates = []
    seen = set()
    for chunk in evidence:
        sentences = re.split(r"(?<=[.!?])\s+|\n+", chunk.text)
        for sentence in sentences:
            sentence = sentence.strip(" -#\t")
            if len(sentence) < 25:
                continue
            key = sentence.lower()
            if key in seen:
                continue
            seen.add(key)
            terms = set(tokenize(sentence))
            overlap = len(query_terms & terms)
            if overlap:
                candidates.append((overlap / max(len(query_terms), 1), sentence, chunk))
    candidates.sort(key=lambda row: row[0], reverse=True)
    selected, used = [], set()
    for _, sentence, chunk in candidates:
        if sentence not in used:
            selected.append((sentence, chunk))
            used.add(sentence)
        if len(selected) == 3:
            break
    if not selected:
        return {"answer": "The retrieved passages do not provide enough direct evidence to answer this question.",
                "citations": [], "found_evidence": False}
    citations, answer_parts, citation_ids = [], [], {}
    for sentence, chunk in selected:
        if chunk.chunk_id not in citation_ids:
            citation_no = len(citations) + 1
            citation_ids[chunk.chunk_id] = citation_no
            citations.append({"citation": citation_no, "document": chunk.source,
                              "chunk_id": chunk.chunk_id, "score": round(chunk.score, 4),
                              "text": chunk.text})
        answer_parts.append(f"{sentence} [{citation_ids[chunk.chunk_id]}]")
    return {"answer": " ".join(answer_parts), "citations": citations, "found_evidence": True}
