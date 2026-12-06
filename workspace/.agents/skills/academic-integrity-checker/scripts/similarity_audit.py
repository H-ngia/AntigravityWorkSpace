"""Similarity and Plagiarism Audit Module.
Performs local corpus N-gram shingling, Jaccard matching, and boilerplate filtering.
Distinguishes legitimate citations, standard engineering nomenclature,
suspicious unquoted verbatim overlaps, and self-plagiarism.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple

_script_dir = Path(__file__).resolve().parent
if str(_script_dir) not in sys.path:
    sys.path.insert(0, str(_script_dir))

try:
    from .utils import parse_sections, split_sentences
except (ImportError, ValueError):
    from utils import parse_sections, split_sentences


STANDARD_TECHNICAL_BOILERPLATE = {
    "computational fluid dynamics",
    "blade element momentum theory",
    "navier-stokes equations",
    "reynolds-averaged navier-stokes",
    "finite volume method",
    "k-omega sst turbulence model",
    "boundary layer mesh",
    "grid convergence index",
    "wageningen b-series",
    "propeller open water",
    "advance coefficient",
    "thrust coefficient",
    "torque coefficient",
    "open water efficiency",
    "blade area ratio",
    "pitch diameter ratio",
    "angle of attack",
    "lift and drag coefficients",
    "ittc-1957 friction line",
    "shear stress transport",
    "prism layer mesh",
    "polyhedral mesh",
    "sliding mesh technique",
    "multiple reference frame",
    "non-dimensional wall distance",
    "mass and momentum conservation",
    "continuity equation",
}


def tokenize_words(text: str) -> List[str]:
    """Tokenize text into lowercase alphanumeric words."""
    return re.findall(r"\b[a-zA-Z0-9_\u00C0-\u024F\u1EA0-\u1EF9]+\b", text.lower())


def get_ngrams(words: List[str], n: int = 5) -> Set[Tuple[str, ...]]:
    """Extract sliding window N-grams from a list of words."""
    if len(words) < n:
        return set()
    return {tuple(words[i : i + n]) for i in range(len(words) - n + 1)}


def containment_similarity(set_query: Set[Any], set_corpus: Set[Any]) -> float:
    """Compute containment index: fraction of query N-grams found in the corpus document."""
    if not set_query or not set_corpus:
        return 0.0
    intersection = len(set_query.intersection(set_corpus))
    return intersection / len(set_query) if len(set_query) > 0 else 0.0


def is_boilerplate(sentence: str) -> bool:
    """Check if a sentence consists predominantly of standard engineering boilerplate."""
    lower = sentence.lower()
    matches = sum(1 for phrase in STANDARD_TECHNICAL_BOILERPLATE if phrase in lower)
    return matches >= 2


def is_properly_quoted_or_cited(sentence: str) -> bool:
    """Check if a sentence contains quotation marks or citations."""
    has_quotes = bool(re.search(r'["“][^"”]{10,}["”]', sentence))
    has_citation = bool(re.search(r"\[\d+\]|\([A-Z][a-zA-Z\s]+,\s*\d{4}\)", sentence))
    return has_quotes or has_citation


class SimilarityAuditor:
    """Audits manuscripts for text overlap, suspicious unquoted content, and self-plagiarism."""

    def __init__(self, corpus_dirs: Optional[List[Path]] = None):
        self.corpus_dirs = corpus_dirs or []
        # Stores path -> (normalized_text, precomputed_ngrams)
        self._corpus_cache: Dict[str, Tuple[str, Set[Tuple[str, ...]]]] = {}
        self._loaded = False

    def load_corpus(self):
        """Index local documents from corpus_dirs for fast similarity comparison."""
        if self._loaded:
            return
        for cdir in self.corpus_dirs:
            if not cdir.exists():
                continue
            for ext in ("*.md", "*.txt"):
                for fpath in cdir.rglob(ext):
                    try:
                        # Skip files > 500KB or hidden files
                        if fpath.name.startswith(".") or fpath.stat().st_size > 500 * 1024:
                            continue
                        text = fpath.read_text(encoding="utf-8", errors="replace")
                        if len(text.strip()) > 100:
                            words = tokenize_words(text)
                            ngrams = get_ngrams(words, n=6)
                            self._corpus_cache[str(fpath)] = (text.lower(), ngrams)
                    except Exception:
                        pass
        self._loaded = True

    def audit(self, manuscript_text: str, current_file_path: Optional[str] = None) -> List[Dict[str, Any]]:
        """Run similarity audit on manuscript text.
        Returns a list of structured findings.
        """
        self.load_corpus()
        findings: List[Dict[str, Any]] = []
        sections = parse_sections(manuscript_text)

        current_fpath_str = str(Path(current_file_path).resolve()) if current_file_path else ""

        finding_id = 1
        for sec_name, sec_content in sections.items():
            if any(term in sec_name.lower() for term in ["reference", "tài liệu tham khảo", "bibliography"]):
                continue

            sentences = split_sentences(sec_content)
            for sentence in sentences:
                words = tokenize_words(sentence)
                if len(words) < 8:
                    continue

                sent_ngrams = get_ngrams(words, n=6)
                if not sent_ngrams:
                    continue

                sentence_lower = sentence.lower()
                matched_source = None
                max_jaccard = 0.0

                for corpus_path, (c_text_lower, c_ngrams) in self._corpus_cache.items():
                    # Skip comparing with the manuscript file itself
                    if current_fpath_str and Path(corpus_path).resolve() == Path(current_fpath_str):
                        continue

                    # Direct substring check for verbatim sentences
                    if len(sentence_lower) > 30 and sentence_lower in c_text_lower:
                        max_jaccard = 1.0
                        matched_source = Path(corpus_path).name
                        break

                    # N-gram containment check
                    if sent_ngrams and c_ngrams:
                        c_val = containment_similarity(sent_ngrams, c_ngrams)
                        if c_val > max_jaccard and c_val >= 0.50:
                            max_jaccard = c_val
                            matched_source = Path(corpus_path).name

                # Categorize finding
                if max_jaccard >= 0.40 and matched_source:
                    quoted_or_cited = is_properly_quoted_or_cited(sentence)
                    boilerplate = is_boilerplate(sentence)

                    if boilerplate:
                        risk = "Low"
                        category = "Standard Nomenclature"
                        rec = "Thuật ngữ kỹ thuật tiêu chuẩn phổ biến; không yêu cầu chỉnh sửa."
                    elif quoted_or_cited:
                        risk = "Low"
                        category = "Legitimate Cited Overlap"
                        rec = "Đoạn văn có trích dẫn hợp lệ; bảo đảm dẫn nguồn chính xác."
                    elif "test" in matched_source.lower() or "report" in matched_source.lower() or "document" in matched_source.lower():
                        risk = "Medium"
                        category = "Potential Self-Plagiarism / Text Reuse"
                        rec = f"Phát hiện trùng khớp với tài liệu nội bộ ({matched_source}). Cần trích dẫn rõ công trình trước hoặc diễn đạt lại."
                    else:
                        risk = "High"
                        category = "Suspicious Verbatim Overlap"
                        rec = f"Trùng lặp nguyên văn không dẫn nguồn với {matched_source}. Bắt buộc viết lại bằng ngôn ngữ độc lập hoặc đặt trong ngoặc kép kèm trích dẫn."

                    snippet = sentence[:120] + "..." if len(sentence) > 120 else sentence
                    findings.append({
                        "id": f"SIM-{finding_id:03d}",
                        "section": sec_name,
                        "snippet": snippet,
                        "matched_source": f"{matched_source} (Overlap: {max_jaccard*100:.0f}%)",
                        "category": category,
                        "risk": risk,
                        "recommendation": rec,
                    })
                    finding_id += 1

        return findings
