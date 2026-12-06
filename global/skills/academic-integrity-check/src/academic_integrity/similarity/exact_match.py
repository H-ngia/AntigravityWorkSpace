"""Exact and normalized substring/sentence overlap detection."""
import re
from typing import Dict, List


def normalize_text(text: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"[^\w\s]", " ", text.lower())).strip()


def find_exact_overlaps(query: str, corpus_texts: Dict[str, str], min_tokens: int = 8) -> List[Dict]:
    q_norm = normalize_text(query)
    q_tokens = q_norm.split()
    if len(q_tokens) < min_tokens:
        return []
    hits: List[Dict] = []
    for doc_id, body in corpus_texts.items():
        b_norm = normalize_text(body)
        if q_norm in b_norm:
            hits.append({"doc_id": doc_id, "score": 1.0, "method": "exact_match"})
    return hits
