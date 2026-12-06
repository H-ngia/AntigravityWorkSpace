"""Cross-version manuscript comparison."""
from typing import Dict
from ..similarity.ngram import ngram_containment
from ..similarity.semantic_match import tfidf_cosine_similarity


def compare_versions(text_v1: str, text_v2: str) -> Dict[str, float]:
    return {
        "ngram_5_overlap": round(ngram_containment(text_v1, text_v2, n=5), 4),
        "cosine_similarity": round(tfidf_cosine_similarity(text_v1, text_v2), 4),
    }
