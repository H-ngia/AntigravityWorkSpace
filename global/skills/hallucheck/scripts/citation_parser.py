"""STEP 2 — Reference & Citation Extraction Module.
Parses in-text citations and bibliography entries from Markdown, Word, PDF, LaTeX,
plain text, and BibTeX (.bib) files. Detects orphan citations, uncited references,
duplicates, and missing bibliographic fields.
"""

from __future__ import annotations

import re
from typing import Any, Dict, List, Optional, Set, Tuple

try:
    from .claim_registry import split_into_sections
except (ImportError, ValueError):
    from claim_registry import split_into_sections


DOI_REGEX = re.compile(r"(?:https?://(?:dx\.)?doi\.org/)?(10\.\d{4,9}/[-._;()/:A-Za-z0-9]+)")
URL_REGEX = re.compile(r"https?://[^\s\)\]>\"']+")
YEAR_REGEX = re.compile(r"\b(18\d\d|19\d\d|20\d\d)\b")


def _clean_doi(raw_doi: Optional[str]) -> Optional[str]:
    if not raw_doi:
        return None
    d = raw_doi.strip().rstrip(".,;)]}")
    d = re.sub(r"^https?://(?:dx\.)?doi\.org/", "", d, flags=re.IGNORECASE)
    return d


def _parse_authors_from_raw(prefix_text: str) -> List[str]:
    """Extract author names from the leading segment of a reference entry."""
    cleaned = prefix_text.strip().rstrip(",.;:")
    if not cleaned:
        return []
    # Remove trailing year like "(2023)"
    cleaned = re.sub(r"\(\s*\d{4}[a-z]?\s*\)", "", cleaned).strip().rstrip(",.;:")
    # Split on ", and ", " and ", " & ", ";"
    parts = re.split(r"\s+(?:and|&)\s+|;\s*", cleaned)
    authors: List[str] = []
    for p in parts:
        # Handle "Last, F. M., Last2, F. M." pattern
        sub = re.findall(r"[A-ZÀ-Ỹ][A-Za-zÀ-ỹ\-']+(?:\s+[A-ZÀ-Ỹ][A-Za-zÀ-ỹ\-']+)*,\s*(?:[A-Z]\.?\s*)+", p)
        if sub:
            authors.extend(s.strip() for s in sub)
        else:
            p_clean = p.strip().rstrip(",")
            if p_clean and p_clean.lower() not in ("et al", "et al."):
                authors.append(p_clean)
    return [a for a in authors if len(a) >= 2]


def _parse_single_reference_text(raw: str, marker: Optional[str], ref_idx: int) -> Dict[str, Any]:
    """Parse a single bibliographic entry into structured claimed_metadata."""
    doi_m = DOI_REGEX.search(raw)
    doi = _clean_doi(doi_m.group(1)) if doi_m else None

    url_m = URL_REGEX.search(raw)
    url = url_m.group(0).rstrip(".,;)") if url_m else None

    # Year
    year_m = YEAR_REGEX.search(raw)
    year = year_m.group(1) if year_m else None

    # Quoted title
    title: Optional[str] = None
    q_m = re.search(r'["“]([^"”]{6,})["”]', raw)
    prefix_for_authors = ""
    remainder_after_title = ""

    if q_m:
        title = q_m.group(1).strip().rstrip(".,")
        prefix_for_authors = raw[: q_m.start()].strip()
        remainder_after_title = raw[q_m.end() :].strip()
    else:
        # Try splitting by period or year "(2023)."
        y_paren = re.search(r"\(\s*(?:18|19|20)\d{2}[a-z]?\s*\)\.?\s*", raw)
        if y_paren:
            prefix_for_authors = raw[: y_paren.start()].strip()
            after_y = raw[y_paren.end() :].strip()
            parts = [p.strip() for p in after_y.split(".") if p.strip()]
            if parts:
                title = parts[0]
                remainder_after_title = ". ".join(parts[1:])
        else:
            parts = [p.strip() for p in raw.split(".") if p.strip()]
            if len(parts) >= 2:
                prefix_for_authors = parts[0]
                title = parts[1]
                remainder_after_title = ". ".join(parts[2:])
            elif parts:
                title = parts[0]

    authors = _parse_authors_from_raw(prefix_for_authors)

    # Volume, issue, pages
    vol_m = re.search(r"\b(?:vol\.?|v\.?)\s*(\d+)\b", raw, re.IGNORECASE)
    volume = vol_m.group(1) if vol_m else None
    if not volume:
        # Pattern like "18, 100349" or "585(7825)"
        vp = re.search(r",\s*(\d{1,4})\s*\((\d{1,5})\)", remainder_after_title)
        if vp:
            volume, issue = vp.group(1), vp.group(2)
        else:
            issue = None
    else:
        iss_m = re.search(r"\b(?:no\.?|issue)\s*(\d+)\b", raw, re.IGNORECASE)
        issue = iss_m.group(1) if iss_m else None

    pages_m = re.search(r"\b(?:pp\.?|pages?)\s*(\d+\s*[-–]\s*\d+|\d+)\b", raw, re.IGNORECASE)
    pages = pages_m.group(1).replace("–", "-") if pages_m else None

    # Journal guess: italicized *Journal Name* or first segment in remainder
    journal: Optional[str] = None
    ital_m = re.search(r"\*([^*]{3,80})\*", remainder_after_title or raw)
    if ital_m:
        cand = ital_m.group(1).strip().rstrip(",.")
        if cand != title:
            journal = cand
    if not journal and remainder_after_title:
        rem_clean = re.sub(r"https?://\S+", "", remainder_after_title).strip()
        rem_clean = re.sub(r"\b(?:vol\.?|pp\.?|no\.?|doi:?)\b.*$", "", rem_clean, flags=re.IGNORECASE).strip()
        segs = [s.strip() for s in re.split(r"[,;.]", rem_clean) if len(s.strip()) > 3 and not s.strip().isdigit()]
        if segs:
            journal = segs[0]

    return {
        "ref_id": f"REF-{ref_idx:03d}",
        "raw_text": raw.strip(),
        "claimed_metadata": {
            "marker": marker,
            "doi": doi,
            "url": url,
            "title": title,
            "authors": authors,
            "journal": journal,
            "year": year,
            "volume": volume,
            "issue": issue,
            "pages": pages,
        },
        "existence_verification": {
            "tier_reached": 0,
            "doi_resolves": None,
            "status": "UNVERIFIABLE",
            "resolved_metadata": {},
            "field_comparison": {},
            "sources_checked": [],
        },
        "is_cited_in_text": False,
        "is_duplicate": False,
    }


def parse_bibtex(bib_text: str) -> List[Dict[str, Any]]:
    """Parse BibTeX (.bib) entries purely in Python without external dependencies."""
    refs: List[Dict[str, Any]] = []
    # Split on @type{key,
    entries = re.split(r"(?=@[A-Za-z]+\s*\{)", bib_text)
    idx = 1
    for ent in entries:
        ent = ent.strip()
        if not ent.startswith("@"):
            continue
        header_m = re.match(r"@([A-Za-z]+)\s*\{\s*([^,\s]+)\s*,", ent)
        if not header_m:
            continue
        entry_type = header_m.group(1).lower()
        cite_key = header_m.group(2).strip()

        def _get_field(fname: str) -> Optional[str]:
            # Match field = {value} or "value" or bare number
            pat = re.compile(
                rf"\b{fname}\s*=\s*(?:\{{((?:[^{{}}]|\{{[^{{}}]*\}})*)\}}|\"([^\"]*)\"|(\d+))",
                re.IGNORECASE | re.DOTALL,
            )
            m = pat.search(ent)
            if not m:
                return None
            val = m.group(1) or m.group(2) or m.group(3) or ""
            val = re.sub(r"\s+", " ", val).strip().strip("{}")
            return val or None

        raw_authors = _get_field("author") or ""
        authors = [a.strip() for a in re.split(r"\s+and\s+", raw_authors) if a.strip()]
        title = _get_field("title")
        journal = _get_field("journal") or _get_field("booktitle") or _get_field("publisher")
        year = _get_field("year")
        volume = _get_field("volume")
        issue = _get_field("number")
        pages = _get_field("pages")
        doi = _clean_doi(_get_field("doi"))
        url = _get_field("url")

        refs.append({
            "ref_id": f"REF-{idx:03d}",
            "raw_text": ent,
            "claimed_metadata": {
                "marker": cite_key,
                "entry_type": entry_type,
                "doi": doi,
                "url": url,
                "title": title,
                "authors": authors,
                "journal": journal,
                "year": year,
                "volume": volume,
                "issue": issue,
                "pages": pages,
            },
            "existence_verification": {
                "tier_reached": 0,
                "doi_resolves": None,
                "status": "UNVERIFIABLE",
                "resolved_metadata": {},
                "field_comparison": {},
                "sources_checked": [],
            },
            "is_cited_in_text": False,
            "is_duplicate": False,
        })
        idx += 1

    return refs


def extract_bibliography(text: str, doc_type: str = "markdown") -> List[Dict[str, Any]]:
    """Extract all bibliographic references from a document or .bib text."""
    if doc_type == "bibtex" or text.lstrip().startswith("@"):
        bib_refs = parse_bibtex(text)
        if bib_refs:
            return bib_refs

    sections = split_into_sections(text)
    ref_blocks = [
        body for name, body in sections
        if any(k in name.lower() for k in ["reference", "bibliography", "tài liệu tham khảo", "literature cited"])
    ]
    if not ref_blocks:
        return []

    ref_text = "\n".join(ref_blocks)
    entries: List[Tuple[Optional[str], str]] = []
    cur_marker: Optional[str] = None
    cur_lines: List[str] = []

    for line in ref_text.splitlines():
        s = line.strip()
        if not s:
            if cur_lines:
                entries.append((cur_marker, " ".join(cur_lines)))
                cur_marker, cur_lines = None, []
            continue
        m_br = re.match(r"^\[(\d+)\]\s*(.+)$", s)
        m_dot = re.match(r"^(\d+)\.\s+(.+)$", s)
        if m_br:
            if cur_lines:
                entries.append((cur_marker, " ".join(cur_lines)))
            cur_marker = m_br.group(1)
            cur_lines = [m_br.group(2)]
        elif m_dot:
            if cur_lines:
                entries.append((cur_marker, " ".join(cur_lines)))
            cur_marker = m_dot.group(1)
            cur_lines = [m_dot.group(2)]
        else:
            cur_lines.append(s)

    if cur_lines:
        entries.append((cur_marker, " ".join(cur_lines)))

    return [
        _parse_single_reference_text(raw, marker, idx)
        for idx, (marker, raw) in enumerate(entries, start=1)
        if len(raw.strip()) > 5
    ]


def cross_reference_citations(
    claims: List[Dict[str, Any]],
    references: List[Dict[str, Any]],
    doc_type: str = "markdown",
) -> Dict[str, Any]:
    """Link in-text citation markers in claims to extracted references.
    Detects orphan citations, uncited references, duplicates, and incomplete metadata.
    """
    marker_map: Dict[str, Dict[str, Any]] = {}
    for ref in references:
        m = ref["claimed_metadata"].get("marker")
        if m:
            marker_map[str(m).strip()] = ref

    # Detect duplicate references
    seen_dois: Dict[str, str] = {}
    seen_titles: Dict[str, str] = {}
    duplicates: List[Tuple[str, str]] = []

    for ref in references:
        meta = ref["claimed_metadata"]
        doi = (meta.get("doi") or "").lower().strip()
        title_norm = re.sub(r"[^a-z0-9]", "", (meta.get("title") or "").lower())
        year = str(meta.get("year") or "")
        if doi:
            if doi in seen_dois:
                ref["is_duplicate"] = True
                duplicates.append((ref["ref_id"], seen_dois[doi]))
            else:
                seen_dois[doi] = ref["ref_id"]
        elif title_norm and len(title_norm) > 15:
            key = f"{title_norm}_{year}"
            if key in seen_titles:
                ref["is_duplicate"] = True
                duplicates.append((ref["ref_id"], seen_titles[key]))
            else:
                seen_titles[key] = ref["ref_id"]

    # Match in-text citations to references
    orphan_citations: List[Dict[str, str]] = []
    linked_pairs: List[Tuple[Dict[str, Any], str, Optional[Dict[str, Any]]]] = []

    for clm in claims:
        for cit in clm.get("citations", []):
            matched_ref: Optional[Dict[str, Any]] = None
            cit_clean = cit.strip("[]()")

            if cit_clean in marker_map:
                matched_ref = marker_map[cit_clean]
            else:
                # Try matching author + year
                ay_parts = re.findall(r"[A-Za-zÀ-ỹ\-]{3,}|\d{4}", cit_clean)
                surnames = [p.lower() for p in ay_parts if not p.isdigit() and p.lower() not in ("et", "al", "and")]
                years = [p for p in ay_parts if p.isdigit()]
                for ref in references:
                    raw_low = ref["raw_text"].lower()
                    if surnames and any(sn in raw_low for sn in surnames):
                        if not years or any(y in raw_low for y in years):
                            matched_ref = ref
                            break

            if matched_ref:
                matched_ref["is_cited_in_text"] = True
                linked_pairs.append((clm, cit, matched_ref))
            else:
                orphan_citations.append({
                    "claim_id": clm["claim_id"],
                    "location": clm["location"],
                    "marker": cit,
                })
                linked_pairs.append((clm, cit, None))

    uncited_references: List[Dict[str, Any]] = []
    if doc_type != "bibtex":
        for ref in references:
            if not ref["is_cited_in_text"]:
                uncited_references.append(ref)

    incomplete_references: List[Dict[str, Any]] = []
    for ref in references:
        meta = ref["claimed_metadata"]
        missing_fields = []
        if not meta.get("title"):
            missing_fields.append("title")
        if not meta.get("authors"):
            missing_fields.append("authors")
        if not meta.get("year"):
            missing_fields.append("year")
        if not meta.get("journal") and not meta.get("doi") and not meta.get("url"):
            missing_fields.append("journal/doi")
        if missing_fields:
            incomplete_references.append({
                "ref_id": ref["ref_id"],
                "missing_fields": missing_fields,
                "raw_text": ref["raw_text"],
            })

    return {
        "linked_pairs": linked_pairs,
        "orphan_citations": orphan_citations,
        "uncited_references": uncited_references,
        "duplicate_references": duplicates,
        "incomplete_references": incomplete_references,
    }
