"""Pattern repetition & transition-phrase analysis (non-conclusive review signals)."""
import re
from typing import Any, Dict, List

_REPETITIVE_TRANSITIONS = (
    "moreover,",
    "furthermore,",
    "additionally,",
    "in conclusion,",
    "it is worth noting that",
    "delve into",
    "tapestry",
    "underscores the importance",
)


def analyze_patterns(text: str) -> Dict[str, Any]:
    low = text.lower()
    hits = [p for p in _REPETITIVE_TRANSITIONS if p in low]
    sentences = [s.strip() for s in re.split(r"[.!?]+", text) if s.strip()]
    starts = [s.split()[0].lower() for s in sentences if s.split()]
    repeated_starts = len(starts) - len(set(starts)) if len(starts) >= 3 else 0
    return {
        "formulaic_transitions": hits,
        "repeated_sentence_starts": repeated_starts,
    }
