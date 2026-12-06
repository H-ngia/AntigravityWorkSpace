"""Winnowing document fingerprinting (Schleimer, Wilkerson, Aiken)."""
import hashlib
import re
from typing import Set


def _hash_kgram(kgram: str) -> int:
    return int(hashlib.blake2b(kgram.encode("utf-8"), digest_size=8).hexdigest(), 16)


def winnow_fingerprints(text: str, k: int = 25, window: int = 4) -> Set[int]:
    clean = re.sub(r"\s+", "", text.lower())
    if len(clean) < k:
        return {_hash_kgram(clean)} if clean else set()
    hashes = [_hash_kgram(clean[i : i + k]) for i in range(len(clean) - k + 1)]
    if len(hashes) <= window:
        return {min(hashes)}
    fps: Set[int] = set()
    for i in range(len(hashes) - window + 1):
        fps.add(min(hashes[i : i + window]))
    return fps


def winnow_similarity(a: str, b: str, k: int = 25, window: int = 4) -> float:
    fa = winnow_fingerprints(a, k=k, window=window)
    fb = winnow_fingerprints(b, k=k, window=window)
    if not fa or not fb:
        return 0.0
    return len(fa & fb) / min(len(fa), len(fb))
