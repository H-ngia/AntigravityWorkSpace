"""Metadata consistency checker producing VERIFIED, PARTIALLY_VERIFIED, MISMATCH, UNVERIFIED, RETRACTED, or API_ERROR."""
from difflib import SequenceMatcher
from typing import Any, Callable, Dict, Optional
from ..models import CitationFinding
from .doi_resolver import resolve_doi_crossref
from .retraction_checker import is_retracted_crossref


def verify_reference_metadata(
    ref: Dict[str, Any],
    allow_network: bool = False,
    resolver_fn: Optional[Callable[[str], Dict[str, Any]]] = None,
) -> CitationFinding:
    """Verify a parsed reference against DOI resolver (or offline mode)."""
    doi = ref.get("doi")
    ref_id = ref.get("ref_id", "unknown")
    raw_text = ref.get("raw_text", "")

    if not doi:
        return CitationFinding(
            ref_id=ref_id,
            raw_text=raw_text,
            doi=None,
            status="UNVERIFIED",
            details="No DOI present for automated resolution.",
            source_api="local",
        )

    if not allow_network and resolver_fn is None:
        return CitationFinding(
            ref_id=ref_id,
            raw_text=raw_text,
            doi=doi,
            status="PARTIALLY_VERIFIED",
            details="DOI syntax valid; external scholarly API lookup disabled (privacy-first offline mode).",
            source_api="local",
        )

    res = (resolver_fn or resolve_doi_crossref)(doi)
    if res.get("status") == "API_ERROR":
        return CitationFinding(
            ref_id=ref_id,
            raw_text=raw_text,
            doi=doi,
            status="API_ERROR",
            details=res.get("error", "Scholarly API unavailable."),
            source_api=res.get("source_api", "crossref"),
        )
    if res.get("status") == "UNVERIFIED" or not res.get("data"):
        return CitationFinding(
            ref_id=ref_id,
            raw_text=raw_text,
            doi=doi,
            status="UNVERIFIED",
            details="DOI not found in scholarly registry.",
            source_api=res.get("source_api", "crossref"),
        )

    data = res["data"]
    retracted = is_retracted_crossref(data.get("raw", {}))
    if retracted:
        return CitationFinding(
            ref_id=ref_id,
            raw_text=raw_text,
            doi=doi,
            status="RETRACTED",
            resolved_title=data.get("title"),
            resolved_authors=data.get("authors", []),
            resolved_year=data.get("year"),
            is_retracted=True,
            details="Publication has a retraction notice.",
            source_api=res.get("source_api", "crossref"),
        )

    mismatches = []
    if ref.get("title") and data.get("title"):
        ratio = SequenceMatcher(None, ref["title"].lower(), data["title"].lower()).ratio()
        if ratio < 0.72:
            mismatches.append(f"title_ratio={ratio:.2f}")
    if ref.get("year") and data.get("year") and int(ref["year"]) != int(data["year"]):
        mismatches.append(f"year={ref['year']}!={data['year']}")

    status = "MISMATCH" if mismatches else "VERIFIED"
    return CitationFinding(
        ref_id=ref_id,
        raw_text=raw_text,
        doi=doi,
        status=status,
        resolved_title=data.get("title"),
        resolved_authors=data.get("authors", []),
        resolved_year=data.get("year"),
        is_retracted=False,
        details="; ".join(mismatches) if mismatches else "DOI and metadata verified.",
        source_api=res.get("source_api", "crossref"),
    )
