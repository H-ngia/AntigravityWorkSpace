"""Claim-Level Evidence Retrieval & Grounding Module for `/hallucheck` v2.0.0.
Retrieves and anchors evidence snippets to exact verified locations (Page, Section,
Table, Figure, Equation, or Abstract), never inventing quotations or locations.
"""

from __future__ import annotations

import re
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Tuple

try:
    from .reference_verifier import _extract_domain_tokens
except (ImportError, ValueError):
    from reference_verifier import _extract_domain_tokens


def _locate_best_snippet(
    body: str,
    claim_text: str,
    is_full_text: bool = True,
) -> Tuple[str, str, str]:
    """Find best matching passage inside full_text or abstract without fabricating quotes.
    Returns (snippet, page_or_section, element_location).
    """
    if not body or not body.strip():
        return "", "Not Found", "None"

    claim_tokens = _extract_domain_tokens(claim_text)
    # Track page & section markers while scanning paragraphs/chunks
    lines = body.splitlines()
    chunks: List[Tuple[str, str, str]] = []
    cur_page_sec = "Full-Text" if is_full_text else "Abstract"

    buf: List[str] = []
    for ln in lines:
        s = ln.strip()
        pm = re.search(r"<!--\s*Page\s+(\d+)\s*-->", s)
        hm = re.match(r"^(#{1,4}\s+.+|\d+(?:\.\d+)?\.\s+[A-ZÀ-Ỹ][^\n]{2,60}|Section\s+\d+(?:\.\d+)?[^\n]{0,40})$", s)
        if pm:
            if buf:
                chunks.append((" ".join(buf), cur_page_sec, "Prose"))
                buf = []
            cur_page_sec = f"Page {pm.group(1)}"
            continue
        if hm and is_full_text:
            if buf:
                chunks.append((" ".join(buf), cur_page_sec, "Prose"))
                buf = []
            cur_page_sec = hm.group(1).lstrip("# ").strip()
            continue
        if not s and buf:
            txt = " ".join(buf)
            el = "Prose"
            m_el = re.search(r"\b(Table\s+\d+|Figure\s+\d+|Fig\.\s*\d+|Eq\.\s*\(?\d+\)?)", txt, re.IGNORECASE)
            if m_el:
                el = m_el.group(1)
            chunks.append((txt, cur_page_sec, el))
            buf = []
        elif s:
            buf.append(s)

    if buf:
        txt = " ".join(buf)
        el = "Prose"
        m_el = re.search(r"\b(Table\s+\d+|Figure\s+\d+|Fig\.\s*\d+|Eq\.\s*\(?\d+\)?)", txt, re.IGNORECASE)
        if m_el:
            el = m_el.group(1)
        chunks.append((txt, cur_page_sec if is_full_text else "Abstract", el))

    if not chunks:
        chunks = [(body.strip(), "Abstract" if not is_full_text else "Full-Text", "Prose")]

    # Score chunks by token overlap + shared numerical values
    c_nums = set(re.findall(r"\d+(?:\.\d+)?", claim_text))
    best_score = -1
    best_tuple = chunks[0]
    for txt, psec, el in chunks:
        t_toks = _extract_domain_tokens(txt)
        overlap = len(claim_tokens & t_toks)
        t_nums = set(re.findall(r"\d+(?:\.\d+)?", txt))
        num_bonus = len(c_nums & t_nums) * 2
        score = overlap + num_bonus
        if score > best_score:
            best_score = score
            best_tuple = (txt, psec, el)

    snippet, psec, el = best_tuple
    if not is_full_text:
        psec = "Abstract"
    return snippet[:320].strip(), psec, el


def retrieve_evidence_for_pair(
    claim: Dict[str, Any],
    ref: Optional[Dict[str, Any]],
    ev_idx: int,
    support_status: str = "UNVERIFIABLE",
) -> Dict[str, Any]:
    """Construct a traceable `evidence.schema.json` record for a (claim, ref) pair."""
    access_date = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    ev_id = f"EVD-{ev_idx:03d}"

    if ref is None:
        return {
            "evidence_id": ev_id,
            "claim_id": claim["claim_id"],
            "reference_id": None,
            "source_url": None,
            "doi": None,
            "source_title": None,
            "source_author": None,
            "source_publication_date": None,
            "source_access_date": access_date,
            "evidence_text": "",
            "page_or_section": "Not Found in Bibliography",
            "element_location": "None",
            "evidence_level": "none",
            "retrieval_method": "Bibliography Cross-Check",
            "verification_status": support_status,
        }

    ex = ref.get("existence_verification", {})
    resolved = ex.get("resolved_metadata") or {}
    claimed = ref.get("claimed_metadata", {})

    title = resolved.get("title") or claimed.get("title")
    authors = resolved.get("authors") or claimed.get("authors") or []
    author_str = "; ".join(authors[:3]) if authors else None
    pub_year = str(resolved.get("year") or claimed.get("year") or "") or None
    doi = resolved.get("doi") or claimed.get("doi")
    url = resolved.get("url") or (f"https://doi.org/{doi}" if doi else None)
    retrieval_src = resolved.get("source") or (", ".join(ex.get("sources_checked", [])) or "Unavailable")

    full_text = resolved.get("full_text") or ""
    abstract = resolved.get("abstract") or ""

    if full_text:
        snippet, psec, el = _locate_best_snippet(full_text, claim.get("claim_text") or claim.get("raw_text", ""), is_full_text=True)
        level = "full_text"
        method = f"Full-Text Retrieval ({retrieval_src})"
    elif abstract:
        snippet, psec, el = _locate_best_snippet(abstract, claim.get("claim_text") or claim.get("raw_text", ""), is_full_text=False)
        level = "abstract_only"
        method = f"Abstract Retrieval ({retrieval_src})"
    elif resolved:
        snippet = f"Metadata record: {title or ''} ({pub_year or '?'})"
        psec = "Metadata Record Only"
        el = "Bibliographic"
        level = "metadata_only"
        method = f"Metadata API ({retrieval_src})"
    else:
        snippet = ""
        psec = "Unavailable"
        el = "None"
        level = "none"
        method = f"Lookup Attempted ({retrieval_src})"

    return {
        "evidence_id": ev_id,
        "claim_id": claim["claim_id"],
        "reference_id": ref["ref_id"],
        "source_url": url,
        "doi": doi,
        "source_title": title,
        "source_author": author_str,
        "source_publication_date": pub_year,
        "source_access_date": access_date,
        "evidence_text": snippet,
        "page_or_section": psec,
        "element_location": el,
        "evidence_level": level,
        "retrieval_method": method,
        "verification_status": support_status,
    }


def retrieve_evidence_batch(
    linked_pairs: List[tuple],
) -> List[Dict[str, Any]]:
    """Retrieve grounded evidence records for all linked (claim, marker, ref) tuples."""
    records: List[Dict[str, Any]] = []
    for idx, (clm, _marker, ref) in enumerate(linked_pairs, start=1):
        records.append(retrieve_evidence_for_pair(clm, ref, idx))
    return records
