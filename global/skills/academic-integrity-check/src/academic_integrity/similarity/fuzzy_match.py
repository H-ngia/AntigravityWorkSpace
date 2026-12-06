"""Fuzzy string similarity using SequenceMatcher."""
from difflib import SequenceMatcher
from .exact_match import normalize_text


def fuzzy_ratio(a: str, b: str) -> float:
    na = normalize_text(a)
    nb = normalize_text(b)
    if not na or not nb:
        return 0.0
    return SequenceMatcher(None, na, nb).ratio()
