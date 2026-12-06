"""Overlap classifier distinguishing legitimate overlaps from suspicious ones."""
import re
from typing import Any, Dict, List

_QUOTE_RE = re.compile(r'["“][^"”]{15,}["”]')
_CITATION_RE = re.compile(r"(\[[0-9,\s\-]+\]|\([A-Z][A-Za-z\-]+.*?\d{4}\)|\\cite)")
_COMMON_PHRASES = (
    "in this study",
    "the remainder of this paper is organized as follows",
    "to the best of our knowledge",
    "materials and methods",
    "results and discussion",
)


def classify_overlap(
    passage: str,
    match: Dict[str, Any],
    domain_profile: Dict[str, Any],
) -> str:
    """Classify an overlap into one of the 8 canonical categories."""
    low = passage.lower().strip()
    if "$" in passage or "\\begin{equation" in passage:
        return "FORMULA_OVERLAP"
    if any(p in low for p in _COMMON_PHRASES):
        return "COMMON_ACADEMIC_PHRASE"
    terms = [t.lower() for t in domain_profile.get("common_terminology", [])]
    if any(t in low for t in terms) and match.get("score", 0.0) < 0.85:
        return "TECHNICAL_DEFINITION"
    if _QUOTE_RE.search(passage) and _CITATION_RE.search(passage):
        return "PROPER_QUOTATION"
    if match.get("is_self"):
        return "SELF_OVERLAP"
    if match.get("scores", {}).get("exact", 0.0) >= 1.0 or match.get("score", 0.0) >= 0.92:
        return "DIRECT_COPYING"
    if match.get("score", 0.0) >= 0.55:
        return "PARAPHRASED_OVERLAP"
    return "UNCERTAIN"
