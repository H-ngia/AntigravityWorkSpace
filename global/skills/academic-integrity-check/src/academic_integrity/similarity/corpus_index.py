"""Local corpus index for comparing manuscripts against reference corpora."""
from typing import Any, Dict, List
from .exact_match import find_exact_overlaps
from .fuzzy_match import fuzzy_ratio
from .ngram import ngram_containment
from .semantic_match import semantic_similarity
from .winnowing import winnow_similarity


class CorpusIndex:
    """In-memory local-first corpus index (no automatic uploads)."""

    def __init__(self) -> None:
        self.documents: Dict[str, Dict[str, Any]] = {}

    def add_document(
        self,
        doc_id: str,
        text: str,
        title: str = "",
        author: str = "",
        year: int | None = None,
        doi_or_url: str = "",
        is_self: bool = False,
    ) -> None:
        self.documents[doc_id] = {
            "text": text,
            "title": title or doc_id,
            "author": author or "Unknown",
            "year": year,
            "doi_or_url": doi_or_url,
            "is_self": is_self,
        }

    def query_passage(self, passage: str, top_k: int = 10) -> List[Dict[str, Any]]:
        results: List[Dict[str, Any]] = []
        exact_hits = {
            h["doc_id"]: h
            for h in find_exact_overlaps(passage, {k: v["text"] for k, v in self.documents.items()})
        }
        for doc_id, meta in self.documents.items():
            ref_text = meta["text"]
            ex = 1.0 if doc_id in exact_hits else 0.0
            ng = ngram_containment(passage, ref_text, n=5)
            wn = winnow_similarity(passage, ref_text)
            fz = fuzzy_ratio(passage, ref_text)
            sm = semantic_similarity(passage, ref_text)
            best = max(ex, ng, wn, fz, sm)
            method = (
                "exact_match"
                if ex == 1.0
                else ("ngram" if ng >= max(wn, fz, sm) else ("fuzzy_match" if fz >= sm else "semantic_match"))
            )
            if best >= 0.25:
                results.append(
                    {
                        "doc_id": doc_id,
                        "title": meta["title"],
                        "author": meta["author"],
                        "year": meta["year"],
                        "doi_or_url": meta["doi_or_url"],
                        "is_self": meta["is_self"],
                        "matched_passage": ref_text[:300],
                        "score": round(best, 4),
                        "method": method,
                        "scores": {"exact": ex, "ngram": round(ng, 4), "winnow": round(wn, 4), "fuzzy": round(fz, 4), "semantic": round(sm, 4)},
                    }
                )
        results.sort(key=lambda x: x["score"], reverse=True)
        return results[:top_k]
