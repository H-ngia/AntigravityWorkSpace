"""Check whether an in-text claim has lexical/semantic support in the cited source title/abstract."""
from ..similarity.semantic_match import tfidf_cosine_similarity


def verify_claim_support(claim_text: str, source_text: str, threshold: float = 0.15) -> dict:
    score = tfidf_cosine_similarity(claim_text, source_text)
    supported = score >= threshold
    return {
        "supported": supported,
        "support_score": round(score, 4),
        "note": "Lexical/topical overlap found." if supported else "Low overlap between claim and cited source summary; manual verification recommended.",
    }
