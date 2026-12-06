"""Claim-Level Registry & Extractor Module for `/hallucheck` v2.0.0.
Extracts meaningful scientific claims without breaking compound meaning,
assigns section/paragraph coordinates and the 13 PART III claim types,
and preserves full backward compatibility with v1.0.0 `claim_registry.py`.
"""

from __future__ import annotations

import re
from typing import Any, Dict, List, Optional

try:
    from .claim_registry import _split_sentences_preserving_math, classify_claim, extract_citation_markers
    from .document_parser import parse_document
except (ImportError, ValueError):
    from claim_registry import _split_sentences_preserving_math, classify_claim, extract_citation_markers
    from document_parser import parse_document


PART3_CLAIM_TYPES = (
    "definition",
    "scientific_fact",
    "historical_claim",
    "methodological_claim",
    "quantitative_claim",
    "comparative_claim",
    "causal_claim",
    "mathematical_claim",
    "experimental_result",
    "simulation_result",
    "engineering_recommendation",
    "interpretation",
    "conclusion",
)


def extract_all_citation_markers(sentence: str) -> List[str]:
    """Extract numeric, author-year, and LaTeX \\cite{key} markers."""
    markers = extract_citation_markers(sentence)
    for m in re.findall(r"\\cite[pt]?\{([^}]+)\}", sentence):
        for k in m.split(","):
            key = k.strip()
            if key:
                marker = f"[{key}]"
                if marker not in markers:
                    markers.append(marker)
    return markers


def map_claim_type(sentence: str, v1_category: str, section_name: str) -> str:
    """Map sentence semantics + v1 category to the 13 canonical PART III claim types."""
    low = sentence.lower()
    if v1_category == "definition":
        return "definition"
    if any(k in low for k in ["was measured", "were measured", "basin test", "sea trial", "towing tank", "wind-tunnel", "wind tunnel"]):
        return "experimental_result"
    is_symbolic_eq = (
        sentence.startswith("$$")
        or "\\begin{equation" in sentence
        or bool(re.search(r"=\s*[^.\n]*(?:/|\*|\^|\\frac|\\rho|\\pi|\b(?:rho|pi)\b)", sentence))
    )
    if (v1_category in ("equation", "mathematical_derivation") and is_symbolic_eq) or (
        v1_category == "mathematical_derivation" and "=" in sentence
    ):
        return "mathematical_claim"
    if v1_category == "experimental_result":
        return "experimental_result"
    if v1_category == "cfd_simulation_result":
        if not re.search(r"\d+(?:\.\d+)?|converg|residual|eta_?0|k_?t|k_?q", low) and re.search(
            r"\b(?:models?|uses?|applies|evaluates?|simulates?)\b", low
        ):
            return "methodological_claim"
        return "simulation_result"
    if v1_category == "historical":
        return "historical_claim"
    if v1_category == "recommendation" or re.search(
        r"\b(?:future work|should\s+(?:be|couple|include|extend|verify|investigate)|recommended|khuyến nghị|hướng phát triển)\b",
        low,
    ):
        return "engineering_recommendation"
    if v1_category == "conclusion":
        return "conclusion"
    if re.search(
        r"\b(?:causes?|leads to|results in|because|due to|proves that|directly drives)\b|"
        r"\b(?:increasing|decreasing|reducing)\b[^.]{1,60}\b(?:increases?|decreases?|reduces?|improves?)\b",
        low,
    ):
        return "causal_claim"
    if v1_category == "comparative":
        return "comparative_claim"
    if (
        v1_category in ("numerical", "equation")
        or re.search(r"\d+(?:\.\d+)?\s*(?:%|mm|m/s|kg/m|rpm|pa|kn|s\b)", low)
        or re.search(r"\b(?:J|K_?T|K_?Q|eta_?0)\s*=\s*\d", sentence)
    ):
        return "quantitative_claim"
    if v1_category == "methodological":
        return "methodological_claim"
    if any(k in low for k in ["suggests", "indicates", "implies", "demonstrates", "shows that", "interprets"]):
        return "interpretation"
    if any(k in section_name.lower() for k in ["discussion", "conclusion", "thảo luận"]):
        return "interpretation"
    return "scientific_fact"


def extract_claims(
    parsed_doc: Dict[str, Any],
    section_filter: Optional[str] = None,
) -> List[Dict[str, Any]]:
    """Extract uniquely identified claims conforming to `claim.schema.json` and v1 schema."""
    claims: List[Dict[str, Any]] = []
    clm_idx = 1

    for sec in parsed_doc.get("sections", []):
        sec_name = sec["section"]
        if any(r in sec_name.lower() for r in ["reference", "bibliography", "tài liệu tham khảo"]):
            continue
        if section_filter and section_filter.lower() not in sec_name.lower():
            continue
        if sec_name.lower() == "keywords":
            continue

        for para in sec.get("paragraphs", []):
            p_text = para["text"]
            p_idx = para["paragraph_index"]
            p_page = para.get("page")

            # Skip pure Markdown pipe-table separator/header blocks for sentence prose
            if re.match(r"^\|.*\|$", p_text.splitlines()[0].strip()) and p_text.count("|") > 4:
                continue

            sentences = _split_sentences_preserving_math(p_text)
            for s_idx, sent in enumerate(sentences, start=1):
                if sent.startswith("<!-- Page") or sent.startswith("[TABLE]") or sent.startswith("[/TABLE]"):
                    continue
                if sent.lower().startswith("keywords:") or len(sent) < 8:
                    continue

                cits = extract_all_citation_markers(sent)
                v1_cat = classify_claim(sent, sec_name, cits)
                claim_type = map_claim_type(sent, v1_cat, sec_name)

                claims.append({
                    "claim_id": f"CLM-{clm_idx:03d}",
                    "document_location": {
                        "section": sec_name,
                        "paragraph": p_idx,
                        "sentence": s_idx,
                        "page": p_page,
                    },
                    "claim_text": sent,
                    "claim_type": claim_type,
                    # v1 compatibility fields
                    "category": v1_cat,
                    "location": sec_name,
                    "raw_text": sent,
                    "citations": cits,
                    "verification_status": "UNVERIFIABLE",
                    "evidence": [],
                    "notes": "",
                })
                clm_idx += 1

    return claims


def extract_claims_from_text(
    text: str,
    section_filter: Optional[str] = None,
) -> List[Dict[str, Any]]:
    """Convenience helper to extract v2+v1 claims directly from raw text."""
    parsed = parse_document(text, is_raw_text=True, section_filter=section_filter)
    return extract_claims(parsed, section_filter=section_filter)
