"""Advanced Citation Context & Misuse Verification Module for `/hallucheck` v2.0.0.
Evaluates (Claim, Reference, Evidence) tuples using the 8 PART IV support statuses
and detects the 10 citation misuse patterns while preserving v1 output fields.
"""

from __future__ import annotations

import re
from typing import Any, Dict, List, Optional

try:
    from .reference_verifier import _extract_domain_tokens, verify_citation_context as _v1_verify_citation_context
except (ImportError, ValueError):
    from reference_verifier import _extract_domain_tokens, verify_citation_context as _v1_verify_citation_context


V2_SUPPORT_STATUSES = (
    "DIRECT_SUPPORT",
    "PARTIAL_SUPPORT",
    "INDIRECT_SUPPORT",
    "CONTEXT_MISMATCH",
    "MISREPRESENTED",
    "CONTRADICTED",
    "UNSUPPORTED",
    "UNVERIFIABLE",
)


def detect_citation_misuse_patterns(
    claim_text: str,
    evidence_text: str,
    base_result: Dict[str, Any],
    resolved_meta: Dict[str, Any],
) -> List[str]:
    """Detect the 10 citation misuse patterns defined in PART IV 5.1."""
    patterns: List[str] = []
    c_low = (claim_text or "").lower()
    e_low = (evidence_text or "").lower()

    if base_result.get("source_relevant") == "False":
        patterns.append("wrong_sentence_attachment")
        return patterns

    if not e_low:
        return patterns

    # 2. Compound claim where source covers only a subset
    has_compound = bool(re.search(r"\b(?:and also|furthermore|moreover|as well as|while simultaneously)\b|;\s*", c_low))
    if has_compound and base_result.get("context_status") == "PARTIALLY_SUPPORTED":
        patterns.append("partial_compound_clause_support")

    # 3. Operating condition mismatch (Reynolds number, advance coefficient J, RPM, fluid)
    c_conds = set(re.findall(r"\b(?:j\s*=\s*\d+(?:\.\d+)?|\d+\s*rpm|re\s*[=~]\s*[\de.^]+)\b", c_low))
    e_conds = set(re.findall(r"\b(?:j\s*=\s*\d+(?:\.\d+)?|\d+\s*rpm|re\s*[=~]\s*[\de.^]+)\b", e_low))
    if c_conds and e_conds and c_conds.isdisjoint(e_conds):
        patterns.append("operating_condition_mismatch")

    # 4. Numerical range mismatch
    if "sai lệch số liệu" in base_result.get("explanation", "").lower() or base_result.get("context_status") == "CONTRADICTED":
        patterns.append("numerical_range_mismatch")

    # 5. Methodology / model mismatch (e.g. BEMT vs RANS vs Wind tunnel vs Sea trial)
    if (any(k in e_low for k in ["potential flow", "bemt", "panel method"]) and any(k in c_low for k in ["dns", "les", "viscous rans", "sea trial"])) or (
        any(k in e_low for k in ["wind tunnel", "cfd"]) and any(k in c_low for k in ["sea trial", "towing tank experiment"])
    ):
        patterns.append("methodology_model_mismatch")

    # 6. Hypothesis presented as fact
    if any(k in e_low for k in ["may suggest", "hypothesize", "hypothesized", "preliminary hypothesis", "might indicate", "potential"]) and any(
        k in c_low for k in ["proves", "proven fact", "conclusively establishes", "universally true", "confirms definitively"]
    ):
        patterns.append("hypothesis_presented_as_fact")

    # 7. Correlation presented as causation
    if any(k in e_low for k in ["correlates", "correlated with", "associated with", "correlation"]) and any(
        k in c_low for k in ["causes", "directly causes", "proves that", "drives"]
    ):
        patterns.append("correlation_as_causation")

    # 8. Limited result presented as universal
    if any(k in c_low for k in ["all marine propellers", "universally", "in every operating condition", "always", "100%"]) and not any(
        k in e_low for k in ["all marine propellers", "universal"]
    ):
        patterns.append("scope_overgeneralization")

    # 9. Wrong historical attribution
    if re.search(r"\bbernoulli\b.*\bbemt\b|\bbernoulli\b.*1935", c_low):
        patterns.append("secondary_source_misattribution")

    # 10. Conclusion unsupported
    if base_result.get("context_status") in ("UNSUPPORTED", "CONTRADICTED"):
        patterns.append("unsupported_conclusion")

    return list(dict.fromkeys(patterns))


def verify_citation_context_v2(
    claim: Dict[str, Any],
    marker: str,
    ref: Optional[Dict[str, Any]],
    evidence_record: Optional[Dict[str, Any]],
    cit_idx: int,
) -> Dict[str, Any]:
    """Run STEP 4 context check and assign the 8 PART IV statuses + misuse flags."""
    base = _v1_verify_citation_context(claim, marker, ref, cit_idx)
    claim_text = claim.get("claim_text") or claim.get("raw_text", "")
    resolved = (ref or {}).get("existence_verification", {}).get("resolved_metadata") or {}
    ev_text = (evidence_record or {}).get("evidence_text") or base.get("evidence_snippet") or resolved.get("abstract") or ""
    ev_level = (evidence_record or {}).get("evidence_level") or ("full_text" if resolved.get("full_text") else ("abstract_only" if resolved.get("abstract") else "none"))

    misuse = detect_citation_misuse_patterns(claim_text, ev_text, base, resolved)

    # Determine 8-value v2 classification
    v1_status = base["context_status"]
    if v1_status == "CONTRADICTED":
        v2_status = "CONTRADICTED"
    elif v1_status == "MISREPRESENTED":
        v2_status = "MISREPRESENTED"
    elif "wrong_sentence_attachment" in misuse or v1_status == "UNSUPPORTED":
        v2_status = "UNSUPPORTED"
    elif any(p in misuse for p in ("hypothesis_presented_as_fact", "correlation_as_causation")):
        v2_status = "MISREPRESENTED"
        base["context_status"] = "MISREPRESENTED"
        base["explanation"] = f"{base['explanation']} [Misuse detected: {', '.join(misuse)}]"
    elif any(p in misuse for p in ("operating_condition_mismatch", "methodology_model_mismatch", "scope_overgeneralization")):
        v2_status = "CONTEXT_MISMATCH"
        base["context_status"] = "MISREPRESENTED" if "methodology_model_mismatch" in misuse else v1_status
        base["explanation"] = f"{base['explanation']} [Misuse detected: {', '.join(misuse)}]"
    elif v1_status == "UNVERIFIABLE":
        v2_status = "UNVERIFIABLE"
    elif v1_status == "FULLY_SUPPORTED":
        # Indirect check: if overlap is moderate (2-3) or no exact numerical confirmation when abstract-only
        c_toks = _extract_domain_tokens(claim_text)
        e_toks = _extract_domain_tokens(ev_text)
        if ev_level == "abstract_only" and len(c_toks & e_toks) <= 2:
            v2_status = "INDIRECT_SUPPORT"
        else:
            v2_status = "DIRECT_SUPPORT"
    elif v1_status == "PARTIALLY_SUPPORTED":
        v2_status = "PARTIAL_SUPPORT"
    else:
        v2_status = "UNVERIFIABLE"

    if evidence_record is not None:
        evidence_record["verification_status"] = v2_status
        base["evidence_id"] = evidence_record["evidence_id"]
        if evidence_record.get("page_or_section") and evidence_record["page_or_section"] not in ("Unavailable",):
            base["evidence_location"] = f"{evidence_record['retrieval_method']} — {evidence_record['page_or_section']}"
            if evidence_record.get("element_location") and evidence_record["element_location"] not in ("Prose", "None", "Bibliographic"):
                base["evidence_location"] += f" ({evidence_record['element_location']})"

    base["support_classification"] = v2_status
    base["misuse_patterns"] = misuse
    base["evidence_level"] = ev_level
    return base
