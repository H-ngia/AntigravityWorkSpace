"""Word N-gram Jaccard and containment similarity."""
import re
from typing import Set


def word_ngrams(text: str, n: int = 5) -> Set[tuple]:
    tokens = re.findall(r"\w+", text.lower())
    if len(tokens) < n:
        return {tuple(tokens)} if tokens else set()
    return {tuple(tokens[i : i + n]) for i in range(len(tokens) - n + 1)}


def ngram_jaccard(a: str, b: str, n: int = 5) -> float:
    sa = word_ngrams(a, n=n)
    sb = word_ngrams(b, n=n)
    if not sa or not sb:
        return 0.0
    return len(sa & sb) / len(sa | sb)


def ngram_containment(query: str, reference: str, n: int = 5) -> float:
    sq = word_ngrams(query, n=n)
    sr = word_ngrams(reference, n=n)
    if not sq:
        return 0.0
    return len(sq & sr) / len(sq)
