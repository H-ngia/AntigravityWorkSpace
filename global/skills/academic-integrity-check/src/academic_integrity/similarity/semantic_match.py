"""Local vector / TF-IDF cosine semantic similarity with optional embedding adapter."""
import math
import re
from collections import Counter
from typing import Callable, Dict, List, Optional


def _tokenize(text: str) -> List[str]:
    return re.findall(r"[a-z0-9_]+", text.lower())


def tfidf_cosine_similarity(a: str, b: str) -> float:
    """Compute local cosine similarity over term frequencies (dependency-free baseline)."""
    ta = Counter(_tokenize(a))
    tb = Counter(_tokenize(b))
    if not ta or not tb:
        return 0.0
    common = set(ta.keys()) & set(tb.keys())
    dot = sum(ta[t] * tb[t] for t in common)
    na = math.sqrt(sum(v * v for v in ta.values()))
    nb = math.sqrt(sum(v * v for v in tb.values()))
    if na == 0.0 or nb == 0.0:
        return 0.0
    return dot / (na * nb)


def semantic_similarity(
    a: str,
    b: str,
    embed_fn: Optional[Callable[[str], List[float]]] = None,
) -> float:
    """Use optional dense embedding function if provided; otherwise fall back to local cosine."""
    if embed_fn is None:
        return tfidf_cosine_similarity(a, b)
    va = embed_fn(a)
    vb = embed_fn(b)
    dot = sum(x * y for x, y in zip(va, vb))
    na = math.sqrt(sum(x * x for x in va))
    nb = math.sqrt(sum(y * y for y in vb))
    return dot / (na * nb) if na and nb else 0.0
