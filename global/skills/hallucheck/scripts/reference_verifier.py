"""STEP 3 (Tier 1-5) & STEP 4 — Reference Existence & Citation Context Verifier.
Orchestrates 5-tier reference verification (DOI Handle, Crossref, OpenAlex, Semantic
Scholar, Publisher Check, and Local Full-text) and conducts 3-dimensional Citation
Context Verification (source_exists, source_relevant, supports_claim).
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple

try:
    from .claim_registry import extract_text_from_source
    from .doi_checker import check_publisher_url, is_valid_doi_syntax, normalize_doi, resolve_doi_handle
    from .metadata_matcher import (
        compare_metadata_fields,
        fetch_crossref_by_doi,
        fetch_openalex_by_doi,
        search_scholarly_databases,
    )
except (ImportError, ValueError):
    from claim_registry import extract_text_from_source
    from doi_checker import check_publisher_url, is_valid_doi_syntax, normalize_doi, resolve_doi_handle
    from metadata_matcher import (
        compare_metadata_fields,
        fetch_crossref_by_doi,
        fetch_openalex_by_doi,
        search_scholarly_databases,
    )


STOPWORDS = {
    "the", "and", "for", "with", "that", "this", "from", "using", "based", "into",
    "over", "under", "between", "through", "analysis", "study", "method", "model",
    "approach", "results", "data", "system", "reduce", "reduces", "reduced",
    "increase", "increases", "increased", "improve", "improves", "improved",
    "show", "shows", "showed", "effect", "effects", "của", "các", "trong", "cho",
    "với", "được", "một", "những", "trên", "này", "phương", "pháp", "nghiên", "cứu",
}


def _extract_domain_tokens(text: str) -> set[str]:
    tokens = set(re.findall(r"[a-zA-ZÀ-ỹ0-9\-]{3,}", (text or "").lower()))
    return {t for t in tokens if t not in STOPWORDS}


def load_local_evidence_corpus(evidence_paths: Optional[List[str | Path]] = None) -> Dict[str, str]:
    """Load full-text from local PDF/DOCX/MD/TXT evidence files provided by user."""
    corpus: Dict[str, str] = {}
    if not evidence_paths:
        return corpus
    for ep in evidence_paths:
        p = Path(ep)
        if not p.exists():
            continue
        if p.is_dir():
            for child in p.rglob("*"):
                if child.is_file() and child.suffix.lower() in (".pdf", ".md", ".txt", ".docx"):
                    try:
                        txt, _, _ = extract_text_from_source(child)
                        corpus[str(child)] = txt
                    except Exception:
                        pass
        else:
            try:
                txt, _, _ = extract_text_from_source(p)
                corpus[str(p)] = txt
            except Exception:
                pass
    return corpus


def verify_single_reference(
    ref: Dict[str, Any],
    online: bool = True,
    local_corpus: Optional[Dict[str, str]] = None,
    custom_resolver: Optional[Callable[[Dict[str, Any]], Optional[Dict[str, Any]]]] = None,
) -> Dict[str, Any]:
    """Execute 5-tier verification on a single reference dictionary."""
    claimed = ref["claimed_metadata"]
    doi = claimed.get("doi")
    tier_reached = 0
    doi_resolves: Optional[bool] = None
    sources_checked: List[str] = []
    resolved: Optional[Dict[str, Any]] = None
    handle_info: Optional[Dict[str, Any]] = None

    # Allow dependency injection for deterministic unit testing
    if custom_resolver is not None:
        mock_res = custom_resolver(ref)
        if mock_res is not None:
            resolved = mock_res.get("resolved_metadata")
            doi_resolves = mock_res.get("doi_resolves")
            tier_reached = mock_res.get("tier_reached", 2)
            sources_checked = mock_res.get("sources_checked", ["MockResolver"])
    elif online:
        # Tier 1: DOI Handle Check
        if doi:
            norm_doi = normalize_doi(doi)
            sources_checked.append("doi.org/api/handles")
            handle_info = resolve_doi_handle(norm_doi)
            tier_reached = 1
            if not handle_info["syntax_valid"]:
                doi_resolves = False
            elif handle_info["resolves"] is True:
                doi_resolves = True
                # Tier 3: Optional target URL check
                if handle_info.get("target_url"):
                    check_publisher_url(handle_info["target_url"])
                    tier_reached = max(tier_reached, 3)
                    sources_checked.append("PublisherURL")
            elif handle_info["resolves"] is False:
                doi_resolves = False

            # Tier 2: Crossref & OpenAlex by DOI
            sources_checked.append("Crossref")
            cr_meta = fetch_crossref_by_doi(norm_doi)
            oa_meta = fetch_openalex_by_doi(norm_doi)
            if oa_meta:
                sources_checked.append("OpenAlex")
            if cr_meta or oa_meta:
                tier_reached = max(tier_reached, 2)
                resolved = dict(cr_meta or oa_meta or {})
                # Merge abstract or missing fields from OpenAlex
                if oa_meta and not resolved.get("abstract") and oa_meta.get("abstract"):
                    resolved["abstract"] = oa_meta["abstract"]
                if doi_resolves is None:
                    doi_resolves = True
                if resolved.get("abstract"):
                    tier_reached = 5

        # Tier 4: Search scholarly databases when DOI is absent OR failed to find record
        if not resolved and (claimed.get("title") or ref.get("raw_text")):
            sources_checked.extend(["OpenAlex Search", "Crossref Search", "Semantic Scholar"])
            found = search_scholarly_databases(
                title=claimed.get("title"),
                authors=claimed.get("authors"),
                year=str(claimed.get("year")) if claimed.get("year") else None,
                raw_text=ref.get("raw_text"),
            )
            if found:
                resolved = found
                tier_reached = 5 if found.get("abstract") else 4

    # Tier 5: Check local corpus if full-text matches
    if local_corpus and (claimed.get("title") or doi):
        for fpath, ftext in local_corpus.items():
            title_cand = (claimed.get("title") or "").lower()
            if (doi and doi.lower() in ftext.lower()) or (len(title_cand) > 15 and title_cand in ftext.lower()):
                sources_checked.append(f"LocalFile:{Path(fpath).name}")
                tier_reached = 5
                if not resolved:
                    resolved = {
                        "source": f"LocalFile:{Path(fpath).name}",
                        "title": claimed.get("title"),
                        "authors": claimed.get("authors"),
                        "year": claimed.get("year"),
                        "journal": claimed.get("journal"),
                        "full_text": ftext,
                    }
                else:
                    resolved["full_text"] = ftext
                break

    # Multi-source records tracking (Tier A/B/C)
    source_records: List[Dict[str, Any]] = []
    evidence_urls: List[str] = []
    if handle_info and handle_info.get("target_url"):
        evidence_urls.append(handle_info["target_url"])
    if resolved:
        if resolved.get("url"):
            evidence_urls.append(resolved["url"])
        source_records.append({
            "source": resolved.get("source", "Primary"),
            "doi": resolved.get("doi"),
            "url": resolved.get("url"),
            "title": resolved.get("title"),
            "year": resolved.get("year"),
        })

    # Evaluate verification status and field mismatches
    field_comparison: Dict[str, Any] = {}
    status = "UNVERIFIABLE"
    ref_v2_status = "UNVERIFIABLE"
    confidence = "LOW"

    missing_core = sum(1 for k in ("title", "authors", "year") if not claimed.get(k))
    if ref.get("is_duplicate"):
        ref_v2_status = "DUPLICATE_REFERENCE"

    if doi and doi_resolves is False:
        # DOI explicitly returned 404 or invalid syntax
        if resolved and compare_metadata_fields(claimed, resolved).get("title_match"):
            status = "PARTIALLY_VERIFIED"
            ref_v2_status = "DOI_NOT_FOUND"
            confidence = "MEDIUM"
        else:
            status = "FABRICATED"
            ref_v2_status = "FABRICATED_REFERENCE"
            confidence = "HIGH"
            field_comparison = {
                "title_match": None,
                "author_match": None,
                "year_match": None,
                "journal_match": None,
                "mismatches": ["DOI_404_OR_INVALID"],
            }
    elif resolved:
        field_comparison = compare_metadata_fields(claimed, resolved)
        mismatches = field_comparison.get("mismatches", [])
        if "TITLE_MISMATCH" in mismatches:
            status = "CONTRADICTED"
            ref_v2_status = "DOI_MISMATCH" if doi else "METADATA_MISMATCH"
            confidence = "HIGH"
        elif "AUTHOR_MISMATCH" in mismatches:
            status = "CONTRADICTED"
            ref_v2_status = "METADATA_MISMATCH"
            confidence = "HIGH"
        elif mismatches:
            status = "PARTIALLY_VERIFIED"
            ref_v2_status = "VERIFIED_PARTIAL_MATCH"
            confidence = "MEDIUM"
        else:
            status = "VERIFIED"
            ref_v2_status = "VERIFIED_MATCH"
            confidence = "HIGH"
    else:
        # No resolved metadata found
        if not online and custom_resolver is None:
            status = "UNVERIFIABLE"
            ref_v2_status = "INSUFFICIENT_METADATA" if missing_core >= 2 and not doi else "UNVERIFIABLE"
            confidence = "LOW"
        elif not doi:
            raw_low = ref.get("raw_text", "").lower()
            fake_indicators = ["imaginary", "fakejournal", "placeholder", "doi.org/10.9999", "journal of test"]
            if any(ind in raw_low for ind in fake_indicators):
                status = "FABRICATED"
                ref_v2_status = "FABRICATED_REFERENCE"
                confidence = "HIGH"
            elif missing_core >= 2:
                status = "UNVERIFIABLE"
                ref_v2_status = "INSUFFICIENT_METADATA"
                confidence = "LOW"
            else:
                status = "UNVERIFIABLE"
                ref_v2_status = "REFERENCE_NOT_FOUND" if online else "UNVERIFIABLE"
                confidence = "MEDIUM" if online else "LOW"
        else:
            status = "UNVERIFIABLE"
            ref_v2_status = "DOI_NOT_FOUND" if doi_resolves is False else "UNVERIFIABLE"
            confidence = "LOW"

    if ref.get("is_duplicate") and ref_v2_status in ("VERIFIED_MATCH", "UNVERIFIABLE"):
        ref_v2_status = "DUPLICATE_REFERENCE"

    resolved_doi = (resolved.get("doi") if resolved else None) or (normalize_doi(doi) if doi and doi_resolves else None)
    if resolved_doi and f"https://doi.org/{resolved_doi}" not in evidence_urls:
        evidence_urls.append(f"https://doi.org/{resolved_doi}")

    discrepancies = list(field_comparison.get("mismatches", []))
    ref["reference_id"] = ref["ref_id"]
    ref["resolved_doi"] = resolved_doi
    ref["verified_metadata"] = resolved or {}
    ref["source_records"] = source_records
    ref["metadata_discrepancies"] = discrepancies
    ref["reference_status"] = ref_v2_status
    ref["confidence"] = confidence
    ref["evidence_urls"] = list(dict.fromkeys(evidence_urls))

    ref["existence_verification"] = {
        "tier_reached": tier_reached,
        "doi_resolves": doi_resolves,
        "status": status,
        "resolved_metadata": resolved or {},
        "field_comparison": field_comparison,
        "sources_checked": list(dict.fromkeys(sources_checked)),
    }
    return ref


def _extract_numbers_with_context(text: str) -> List[Tuple[str, str]]:
    """Extract numerical values (e.g. 5.2%, 0.3%, 1075 N) with surrounding 25-char context."""
    matches = []
    for m in re.finditer(r"(\d+(?:\.\d+)?)\s*(%|mm|m/s|rpm|n\b|pa|kn|m\b)?", text, re.IGNORECASE):
        val = m.group(0).strip()
        if not val or (len(val) == 4 and val.startswith(("19", "20"))):
            continue
        start = max(0, m.start() - 25)
        end = min(len(text), m.end() + 25)
        matches.append((val.lower(), text[start:end].lower()))
    return matches


def verify_citation_context(
    claim: Dict[str, Any],
    marker: str,
    ref: Optional[Dict[str, Any]],
    cit_idx: int,
) -> Dict[str, Any]:
    """STEP 4: Verify whether a cited reference actually exists, is relevant, and supports the claim."""
    cid = f"CIT-{cit_idx:03d}"

    # Case 1: Orphan citation (marker has no entry in References)
    if ref is None:
        return {
            "citation_id": cid,
            "in_text_marker": marker,
            "claim_id": claim["claim_id"],
            "ref_id": None,
            "source_exists": "False",
            "source_relevant": "Unknown",
            "supports_claim": "False",
            "context_status": "UNSUPPORTED",
            "evidence_snippet": "",
            "evidence_location": "Bibliography / References",
            "explanation": f"Trích dẫn {marker} xuất hiện tại {claim['location']} nhưng không tìm thấy trong danh mục References.",
        }

    ex = ref["existence_verification"]
    ref_status = ex["status"]
    resolved = ex.get("resolved_metadata") or {}

    if ref_status == "FABRICATED":
        return {
            "citation_id": cid,
            "in_text_marker": marker,
            "claim_id": claim["claim_id"],
            "ref_id": ref["ref_id"],
            "source_exists": "False",
            "source_relevant": "False",
            "supports_claim": "False",
            "context_status": "UNSUPPORTED",
            "evidence_snippet": str(ex.get("field_comparison", {})),
            "evidence_location": ", ".join(ex.get("sources_checked", [])),
            "explanation": f"Nguồn {ref['ref_id']} không tồn tại hoặc DOI giả mạo ({ex.get('field_comparison', {}).get('mismatches')}).",
        }

    # Source exists if VERIFIED / PARTIALLY_VERIFIED / CONTRADICTED (mismatch metadata on real DOI)
    if ref_status in ("VERIFIED", "PARTIALLY_VERIFIED", "CONTRADICTED"):
        source_exists = "True"
    else:
        source_exists = "Unknown"

    if source_exists == "Unknown":
        return {
            "citation_id": cid,
            "in_text_marker": marker,
            "claim_id": claim["claim_id"],
            "ref_id": ref["ref_id"],
            "source_exists": "Unknown",
            "source_relevant": "Unknown",
            "supports_claim": "Unknown",
            "context_status": "UNVERIFIABLE",
            "evidence_snippet": "",
            "evidence_location": ", ".join(ex.get("sources_checked", [])) or "Offline/No Match",
            "explanation": f"Chưa xác minh được sự tồn tại và nội dung nguồn {ref['ref_id']} trên các CSDL đã kiểm tra.",
        }

    # Check domain/topic relevance between Claim and Source Title + Abstract/Full-text
    source_text = " ".join(
        str(x) for x in [
            resolved.get("title") or ref["claimed_metadata"].get("title") or "",
            resolved.get("abstract") or "",
            resolved.get("full_text") or "",
        ] if x
    )

    claim_tokens = _extract_domain_tokens(claim["raw_text"])
    source_tokens = _extract_domain_tokens(source_text)
    overlap_tokens = claim_tokens & source_tokens

    # Check if source has any semantic/domain relevance
    # Special care for very short titles without abstracts
    has_rich_text = bool(resolved.get("abstract") or resolved.get("full_text"))
    relevance_ratio = len(overlap_tokens) / max(1, min(len(claim_tokens), 8))

    if not overlap_tokens or (has_rich_text and relevance_ratio < 0.12 and len(overlap_tokens) < 2):
        return {
            "citation_id": cid,
            "in_text_marker": marker,
            "claim_id": claim["claim_id"],
            "ref_id": ref["ref_id"],
            "source_exists": source_exists,
            "source_relevant": "False",
            "supports_claim": "False",
            "context_status": "UNSUPPORTED",
            "evidence_snippet": (resolved.get("title") or "")[:200],
            "evidence_location": resolved.get("source", "Metadata/Abstract"),
            "explanation": f"Nguồn {ref['ref_id']} tồn tại nhưng chủ đề ('{resolved.get('title', '')}') không liên quan tới nội dung claim.",
        }

    # Source is relevant! Now examine whether we have Abstract/Full-text to judge actual support
    evidence_body = resolved.get("full_text") or resolved.get("abstract") or ""
    if not evidence_body:
        return {
            "citation_id": cid,
            "in_text_marker": marker,
            "claim_id": claim["claim_id"],
            "ref_id": ref["ref_id"],
            "source_exists": source_exists,
            "source_relevant": "True",
            "supports_claim": "Unknown",
            "context_status": "UNVERIFIABLE",
            "evidence_snippet": f"Title match: {resolved.get('title', '')}",
            "evidence_location": resolved.get("source", "Metadata only"),
            "explanation": f"Nguồn {ref['ref_id']} tồn tại và cùng chủ đề, nhưng không truy cập được abstract hoặc full-text để xác minh bằng chứng chi tiết.",
        }

    claim_low = claim["raw_text"].lower()
    ev_low = evidence_body.lower()

    # Check for modality/condition MISREPRESENTED:
    # e.g., source explicitly says simulation/CFD/wind-tunnel, claim asserts towing-tank/sea-trial/experimental water test (or vice versa)
    src_is_cfd_only = any(k in ev_low for k in ["computational fluid dynamics", "numerical simulation", "rans", "cfd modelling"]) and not any(
        k in ev_low for k in ["towing tank", "sea trial", "conducted experiments", "measured in water tunnel"]
    )
    clm_claims_exp = any(k in claim_low for k in ["sea trial", "towing tank experiment", "experimental measurement", "đo thực nghiệm ngoài biển", "thử nghiệm bể thử"])

    src_is_air_wind_tunnel = any(k in ev_low for k in ["wind tunnel", "wind-tunnel", "uav", "quadrotor", "aerodynamic"]) and "marine" not in ev_low
    clm_claims_marine_water = any(k in claim_low for k in ["sea-water", "seawater", "cavitation tank", "full-scale ship sea trial"])

    if (src_is_cfd_only and clm_claims_exp) or (src_is_air_wind_tunnel and clm_claims_marine_water):
        return {
            "citation_id": cid,
            "in_text_marker": marker,
            "claim_id": claim["claim_id"],
            "ref_id": ref["ref_id"],
            "source_exists": source_exists,
            "source_relevant": "True",
            "supports_claim": "False",
            "context_status": "MISREPRESENTED",
            "evidence_snippet": evidence_body[:240],
            "evidence_location": f"{resolved.get('source', 'Source')} (Abstract/Full-text)",
            "explanation": "Diễn giải sai điều kiện nghiên cứu của nguồn: nguồn thực hiện mô phỏng số hoặc thử nghiệm khí động/môi trường khác nhưng claim trình bày thành thực nghiệm thủy động/biển.",
        }

    # Check for CONTRADICTED: opposite quantitative direction or explicitly contradictory numbers
    opp_pairs = [
        (["increase", "increases", "increased", "higher", "improves", "tăng", "cải thiện"], ["decrease", "decreases", "decreased", "reduces", "reduced", "lower", "degrades", "giảm", "suy giảm"]),
    ]
    for pos_words, neg_words in opp_pairs:
        c_pos = any(re.search(rf"\b{w}\b", claim_low) for w in pos_words)
        c_neg = any(re.search(rf"\b{w}\b", claim_low) for w in neg_words)
        e_pos = any(re.search(rf"\b{w}\b", ev_low) for w in pos_words)
        e_neg = any(re.search(rf"\b{w}\b", ev_low) for w in neg_words)
        if (c_pos and not c_neg and e_neg and not e_pos) or (c_neg and not c_pos and e_pos and not e_neg):
            return {
                "citation_id": cid,
                "in_text_marker": marker,
                "claim_id": claim["claim_id"],
                "ref_id": ref["ref_id"],
                "source_exists": source_exists,
                "source_relevant": "True",
                "supports_claim": "Contradicts",
                "context_status": "CONTRADICTED",
                "evidence_snippet": evidence_body[:240],
                "evidence_location": f"{resolved.get('source', 'Source')} (Abstract/Full-text)",
                "explanation": "Kết luận về chiều hướng biến thiên trong claim trái ngược trực tiếp với nội dung nguồn đã kiểm tra.",
            }

    # Check numerical claims against evidence body
    c_nums = _extract_numbers_with_context(claim_low)
    e_nums = _extract_numbers_with_context(ev_low)
    if c_nums:
        c_vals = {v for v, _ in c_nums if "%" in v or len(v) >= 2}
        e_vals = {v for v, _ in e_nums}
        if c_vals and (not e_vals or c_vals.isdisjoint(e_vals)):
            # Check if both discuss error / discrepancy / efficiency percentage
            if e_vals and any(k in claim_low for k in ["error", "discrepancy", "efficiency", "sai số", "hiệu suất"]) and any(
                k in ev_low for k in ["error", "discrepancy", "efficiency", "sai số", "hiệu suất"]
            ):
                c_pct = [float(re.findall(r"\d+(?:\.\d+)?", x)[0]) for x in c_vals if "%" in x]
                e_pct = [float(re.findall(r"\d+(?:\.\d+)?", x)[0]) for x in e_vals if "%" in x]
                if c_pct and e_pct and all(abs(cp - ep) > 1.5 for cp in c_pct for ep in e_pct):
                    return {
                        "citation_id": cid,
                        "in_text_marker": marker,
                        "claim_id": claim["claim_id"],
                        "ref_id": ref["ref_id"],
                        "source_exists": source_exists,
                        "source_relevant": "True",
                        "supports_claim": "Contradicts",
                        "context_status": "CONTRADICTED",
                        "evidence_snippet": evidence_body[:240],
                        "evidence_location": f"{resolved.get('source', 'Source')} (Abstract/Full-text)",
                        "explanation": f"Sai lệch số liệu định lượng: claim nêu {c_pct}%, trong khi nguồn ghi nhận {e_pct}%.",
                    }

            return {
                "citation_id": cid,
                "in_text_marker": marker,
                "claim_id": claim["claim_id"],
                "ref_id": ref["ref_id"],
                "source_exists": source_exists,
                "source_relevant": "True",
                "supports_claim": "Partially",
                "context_status": "PARTIALLY_SUPPORTED",
                "evidence_snippet": evidence_body[:240],
                "evidence_location": f"{resolved.get('source', 'Source')} (Abstract/Full-text)",
                "explanation": f"Nguồn đề cập cùng phương pháp/chủ đề (từ khóa khớp: {sorted(overlap_tokens)[:5]}), nhưng số liệu cụ thể {sorted(c_vals)} chưa được xác nhận trong đoạn trích hiện có.",
            }

    # If strong keyword overlap + numerical alignment (or non-numerical methodological claim covered in text)
    if len(overlap_tokens) >= 3 or (c_nums and any(v in ev_low for v, _ in c_nums)):
        return {
            "citation_id": cid,
            "in_text_marker": marker,
            "claim_id": claim["claim_id"],
            "ref_id": ref["ref_id"],
            "source_exists": source_exists,
            "source_relevant": "True",
            "supports_claim": "True",
            "context_status": "FULLY_SUPPORTED",
            "evidence_snippet": evidence_body[:240],
            "evidence_location": f"{resolved.get('source', 'Source')} (Abstract/Full-text)",
            "explanation": f"Bằng chứng từ nguồn khớp trực tiếp với nội dung claim (từ khóa chung: {sorted(overlap_tokens)[:6]}).",
        }

    return {
        "citation_id": cid,
        "in_text_marker": marker,
        "claim_id": claim["claim_id"],
        "ref_id": ref["ref_id"],
        "source_exists": source_exists,
        "source_relevant": "True",
        "supports_claim": "Partially",
        "context_status": "PARTIALLY_SUPPORTED",
        "evidence_snippet": evidence_body[:240],
        "evidence_location": f"{resolved.get('source', 'Source')} (Abstract/Full-text)",
        "explanation": "Nguồn liên quan và hỗ trợ bối cảnh chung, nhưng cần đối chiếu thêm bảng/trang chi tiết trong full-text.",
    }
