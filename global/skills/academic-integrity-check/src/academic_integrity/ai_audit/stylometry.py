"""Stylometric analysis per paragraph (sentence length variance, TTR, punctuation)."""
import math
import re
from typing import Any, Dict, List


def compute_stylometry(text: str) -> Dict[str, Any]:
    sentences = [s.strip() for s in re.split(r"[.!?]+", text) if s.strip()]
    words = re.findall(r"\b\w+\b", text.lower())
    word_count = len(words)
    if not words:
        return {"word_count": 0, "sentence_count": 0, "avg_sentence_len": 0.0, "sentence_len_std": 0.0, "type_token_ratio": 0.0}

    sent_lens = [len(re.findall(r"\b\w+\b", s)) for s in sentences] or [word_count]
    avg_len = sum(sent_lens) / len(sent_lens)
    var = sum((x - avg_len) ** 2 for x in sent_lens) / len(sent_lens)
    std = math.sqrt(var)
    ttr = len(set(words)) / word_count
    return {
        "word_count": word_count,
        "sentence_count": len(sent_lens),
        "avg_sentence_len": round(avg_len, 2),
        "sentence_len_std": round(std, 2),
        "type_token_ratio": round(ttr, 4),
    }
