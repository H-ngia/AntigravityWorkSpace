"""Enhanced Reference Parser & Normalizer for `/hallucheck` v2.0.0.
Handles Unicode transliteration/diacritics, journal abbreviations, author name ordering,
DOI normalization, volume/issue/pages/publisher extraction, and BibTeX parsing.
"""

from __future__ import annotations

import re
import unicodedata
from typing import Any, Dict, List, Optional

try:
    from .citation_parser import extract_bibliography as _v1_extract_bibliography
    from .doi_checker import normalize_doi
except (ImportError, ValueError):
    from citation_parser import extract_bibliography as _v1_extract_bibliography
    from doi_checker import normalize_doi


JOURNAL_ABBREVIATIONS: Dict[str, str] = {
    "energy convers manag": "energy conversion and management",
    "energy convers manag x": "energy conversion and management x",
    "ocean eng": "ocean engineering",
    "appl ocean res": "applied ocean research",
    "j fluid mech": "journal of fluid mechanics",
    "int j nav archit ocean eng": "international journal of naval architecture and ocean engineering",
    "comput fluids": "computers and fluids",
    "j ship res": "journal of ship research",
    "phys fluids": "physics of fluids",
    "proc inst mech eng": "proceedings of the institution of mechanical engineers",
    "trans sname": "transactions of the society of naval architects and marine engineers",
    "j mar sci technol": "journal of marine science and technology",
    "renew energy": "renewable energy",
    "j wind eng ind aerodyn": "journal of wind engineering and industrial aerodynamics",
}


def fold_unicode(text: str) -> str:
    """Normalize Unicode accents/diacritics and punctuation to ASCII-folded lowercase."""
    if not text:
        return ""
    decomposed = unicodedata.normalize("NFKD", text)
    ascii_only = "".join(ch for ch in decomposed if not unicodedata.combining(ch))
    # Handle special Latin characters not decomposed by NFKD
    ascii_only = ascii_only.replace("đ", "d").replace("Đ", "D").replace("ø", "o").replace("Ø", "O")
    ascii_only = re.sub(r"[^a-zA-Z0-9\s]", " ", ascii_only).lower()
    return re.sub(r"\s+", " ", ascii_only).strip()


def normalize_journal_name(journal: Optional[str]) -> str:
    """Canonicalize journal titles and expand common engineering/scientific abbreviations."""
    if not journal:
        return ""
    folded = fold_unicode(journal.replace("&", " and "))
    if folded in JOURNAL_ABBREVIATIONS:
        return JOURNAL_ABBREVIATIONS[folded]
    # Remove stopwords for structural comparison fallback
    return folded


def normalize_author_name(author: str) -> Dict[str, str]:
    """Normalize author name across `'Last, First M.'` and `'First M. Last'` formats."""
    s = (author or "").strip()
    if not s:
        return {"surname": "", "given_initials": "", "canonical": ""}
    if "," in s:
        last_part, first_part = s.split(",", 1)
        surname = fold_unicode(last_part)
        given_tokens = fold_unicode(first_part).split()
    else:
        tokens = fold_unicode(s).split()
        # Handle trailing initials or surnames: prefer last non-single-letter token if mixed, else last token
        if len(tokens) == 1:
            surname, given_tokens = tokens[0], []
        else:
            surname = tokens[-1]
            given_tokens = tokens[:-1]
    initials = "".join(t[0] for t in given_tokens if t)
    return {
        "surname": surname,
        "given_initials": initials,
        "canonical": f"{surname}_{initials}" if initials else surname,
    }


def extract_publisher_hint(raw_text: str) -> Optional[str]:
    """Extract publisher or institutional imprint hint when visible in bibliographic text."""
    known = [
        "Elsevier", "Springer", "IEEE", "ASME", "AIAA", "SNAME", "Wiley",
        "Taylor & Francis", "SAGE", "Nature", "MDPI", "ITTC", "VNUHCM",
    ]
    for k in known:
        if re.search(rf"\b{re.escape(k)}\b", raw_text, re.IGNORECASE):
            return k
    return None


def parse_references(text: str, doc_type: str = "markdown") -> List[Dict[str, Any]]:
    """Parse bibliographic references and enrich them with normalized v2 fields."""
    refs = _v1_extract_bibliography(text, doc_type=doc_type)
    if not refs and doc_type != "bibtex" and re.match(r"^\s*(?:\[\d+\]|\d+\.\s+[A-Z])", text.strip()):
        refs = _v1_extract_bibliography("# References\n" + text, doc_type=doc_type)
    for ref in refs:
        cm = ref["claimed_metadata"]
        if cm.get("doi"):
            cm["doi"] = normalize_doi(cm["doi"])
        if not cm.get("publisher"):
            pub_hint = extract_publisher_hint(ref["raw_text"])
            if pub_hint:
                cm["publisher"] = pub_hint

        # Populate v2 schema defaults (updated later during verification)
        ref["reference_id"] = ref["ref_id"]
        ref.setdefault("resolved_doi", None)
        ref.setdefault("verified_metadata", {})
        ref.setdefault("source_records", [])
        ref.setdefault("metadata_discrepancies", [])
        ref.setdefault("reference_status", "UNVERIFIABLE")
        ref.setdefault("confidence", "LOW")
        ref.setdefault("evidence_urls", [])
    return refs
