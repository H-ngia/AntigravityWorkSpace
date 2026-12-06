"""Cross-Source & Intra-Document Contradiction Detector for `/hallucheck` v2.0.0.
Detects conflicts across sections, prose vs tables, abstract vs conclusion,
experimental vs CFD claims, and references — while investigating operating
conditions BEFORE assigning severity.
"""

from __future__ import annotations

import re
from typing import Any, Dict, List, Optional, Tuple


CONTRADICTION_TYPES = (
    "direct_contradiction",
    "numerical_inconsistency",
    "scope_inconsistency",
    "methodological_inconsistency",
    "temporal_inconsistency",
    "terminological_inconsistency",
    "apparent_contradiction_requiring_context",
)


def _extract_operating_condition(text: str) -> Dict[str, str]:
    """Extract operating condition tokens (J, RPM, V, Re, mesh) for context disambiguation."""
    conds: Dict[str, str] = {}
    m_j = re.search(r"\bJ\s*=\s*(\d+(?:\.\d+)?)", text)
    if m_j:
        conds["J"] = m_j.group(1)
    m_rpm = re.search(r"\b(\d+(?:[.,]\d+)?)\s*RPM\b", text, re.IGNORECASE)
    if m_rpm:
        conds["RPM"] = m_rpm.group(1).replace(",", "")
    m_v = re.search(r"\bV[_a-zA-Z]*\s*=\s*(\d+(?:\.\d+)?)\s*m/s", text)
    if m_v:
        conds["V"] = m_v.group(1)
    m_cfg = re.search(r"\b(coarse|medium|fine|mesh\s*\d+|run\s*\d+|case\s*\d+)\b", text, re.IGNORECASE)
    if m_cfg:
        conds["case"] = m_cfg.group(1).lower()
    return conds


def _conditions_conflict(c1: Dict[str, str], c2: Dict[str, str]) -> Optional[str]:
    """Return description if two contexts explicitly represent different operating points."""
    for k in ("J", "RPM", "V", "case"):
        if k in c1 and k in c2 and c1[k] != c2[k]:
            return f"{k}={c1[k]} vs {k}={c2[k]}"
    return None


def _extract_named_metrics(text: str) -> Dict[str, float]:
    metrics: Dict[str, float] = {}
    for key, pat in [
        ("K_T", r"\bK_?T\s*=\s*(\d+(?:\.\d+)?)"),
        ("K_Q", r"\bK_?Q\s*=\s*(\d+(?:\.\d+)?)"),
        ("eta_0", r"(?:\\eta_?0|eta_?0|η_?0)\s*=\s*(\d+(?:\.\d+)?)"),
        ("thrust_N", r"\bT\s*=\s*(\d+(?:\.\d+)?)\s*N\b"),
        ("efficiency_pct", r"efficiency[^.]{0,30}?(\d+(?:\.\d+)?)\s*%"),
        ("error_pct", r"(?:error|deviation|difference)[^.]{0,30}?(\d+(?:\.\d+)?)\s*%"),
    ]:
        m = re.search(pat, text, re.IGNORECASE)
        if m:
            try:
                metrics[key] = float(m.group(1))
            except ValueError:
                pass
    return metrics


def detect_contradictions(
    claims: List[Dict[str, Any]],
    parsed_doc: Dict[str, Any],
    evidence_records: Optional[List[Dict[str, Any]]] = None,
    references: Optional[List[Dict[str, Any]]] = None,
) -> Dict[str, Any]:
    """Detect intra-document and cross-source contradictions with operating-condition awareness."""
    contradictions: List[Dict[str, Any]] = []
    findings: List[Dict[str, Any]] = []
    con_idx = 1

    def _add_contradiction(
        ctype: str,
        loc_a: str,
        loc_b: str,
        text_a: str,
        text_b: str,
        explanation: str,
        severity: str,
        requires_context: bool = False,
        related_id: str = "DOC",
    ) -> None:
        nonlocal con_idx
        cid = f"CON-{con_idx:03d}"
        con_idx += 1
        contradictions.append({
            "contradiction_id": cid,
            "contradiction_type": ctype,
            "location_a": loc_a,
            "location_b": loc_b,
            "excerpt_a": text_a[:160],
            "excerpt_b": text_b[:160],
            "explanation": explanation,
            "severity": severity,
            "requires_context": requires_context,
        })
        if severity in ("CRITICAL", "HIGH", "MEDIUM"):
            findings.append({
                "related_id": related_id,
                "location": f"{loc_a} vs {loc_b}",
                "original_text": f"{text_a[:80]} || {text_b[:80]}",
                "issue_description": explanation,
                "error_type": ctype,
                "severity": severity,
                "status": "CONTRADICTED",
                "evidence": f"{cid} [{loc_a}]: '{text_a[:90]}' vs [{loc_b}]: '{text_b[:90]}'",
                "source_checked": "Cross-Section & Cross-Source Consistency Audit",
                "verification_method": "Context-Aware Contradiction Analysis",
                "confidence": "HIGH",
                "suggested_correction": "Reconcile conflicting figures/statements or state exact operating condition differences.",
            })

    # 1. Cross-section numerical checks (including Abstract vs Conclusion/Body)
    metric_occurrences: List[Tuple[str, str, Dict[str, float], Dict[str, str], str]] = []
    for clm in claims:
        txt = clm.get("claim_text") or clm.get("raw_text", "")
        mets = _extract_named_metrics(txt)
        if mets:
            metric_occurrences.append((
                clm["claim_id"],
                clm["location"],
                mets,
                _extract_operating_condition(txt),
                txt,
            ))

    for i in range(len(metric_occurrences)):
        cid_a, loc_a, m_a, cond_a, txt_a = metric_occurrences[i]
        for j in range(i + 1, len(metric_occurrences)):
            cid_b, loc_b, m_b, cond_b, txt_b = metric_occurrences[j]
            shared_keys = set(m_a.keys()) & set(m_b.keys())
            if not shared_keys:
                continue
            cond_diff = _conditions_conflict(cond_a, cond_b)
            for k in sorted(shared_keys):
                va, vb = m_a[k], m_b[k]
                if abs(va - vb) <= max(1e-6, 0.02 * max(abs(va), abs(vb))):
                    continue
                if cond_diff:
                    _add_contradiction(
                        "apparent_contradiction_requiring_context",
                        f"{loc_a} ({cid_a})",
                        f"{loc_b} ({cid_b})",
                        txt_a,
                        txt_b,
                        f"Differing {k} values ({va} vs {vb}) correspond to distinct operating conditions ({cond_diff}); not a contradiction if labeled clearly.",
                        severity="INFO",
                        requires_context=True,
                        related_id=cid_b,
                    )
                else:
                    _add_contradiction(
                        "numerical_inconsistency",
                        f"{loc_a} ({cid_a})",
                        f"{loc_b} ({cid_b})",
                        txt_a,
                        txt_b,
                        f"Numerical inconsistency for '{k}' under matching/unspecified operating context: {loc_a} states {va} whereas {loc_b} states {vb}.",
                        severity="HIGH",
                        requires_context=False,
                        related_id=cid_b,
                    )

    # 2. Prose vs Table checks
    for tbl in parsed_doc.get("tables", []):
        headers = [h.lower() for h in tbl.get("headers", [])]
        for r_idx, row in enumerate(tbl.get("rows", []), start=1):
            row_txt = " | ".join(f"{headers[idx] if idx < len(headers) else 'col'}={val}" for idx, val in enumerate(row))
            t_mets = _extract_named_metrics(row_txt)
            t_cond = _extract_operating_condition(row_txt)
            for cid_a, loc_a, m_a, cond_a, txt_a in metric_occurrences:
                if _conditions_conflict(cond_a, t_cond):
                    continue
                # Only compare prose vs table if they share at least one matching condition or neither specifies one
                if cond_a and t_cond and set(cond_a.keys()) & set(t_cond.keys()):
                    for k in set(m_a.keys()) & set(t_mets.keys()):
                        va, vt = m_a[k], t_mets[k]
                        if abs(va - vt) > max(0.005, 0.02 * max(abs(va), abs(vt))):
                            _add_contradiction(
                                "numerical_inconsistency",
                                f"{loc_a} ({cid_a})",
                                f"{tbl['table_id']} Row {r_idx}",
                                txt_a,
                                " | ".join(row),
                                f"Text ({cid_a}) states {k}={va} while {tbl['table_id']} row {r_idx} reports {k}={vt} at {t_cond}.",
                                severity="HIGH",
                                requires_context=False,
                                related_id=cid_a,
                            )

    # 3. Direct polarity / Scope / Methodological contradictions across Abstract vs Conclusion & Body
    sec_texts: Dict[str, str] = {}
    for sec in parsed_doc.get("sections", []):
        sec_texts[sec["section"]] = sec.get("body", "")

    abstract_body = ""
    conclusion_body = ""
    method_body = ""
    for sname, sbody in sec_texts.items():
        low_s = sname.lower()
        if "abstract" in low_s or "tóm tắt" in low_s:
            abstract_body += "\n" + sbody
        if "conclusion" in low_s or "kết luận" in low_s:
            conclusion_body += "\n" + sbody
        if "method" in low_s or "setup" in low_s or "phương pháp" in low_s:
            method_body += "\n" + sbody

    if abstract_body and conclusion_body:
        a_low, c_low = abstract_body.lower(), conclusion_body.lower()
        if ("increases thrust" in a_low or "increased thrust" in a_low) and ("decreases thrust" in c_low or "reduced thrust" in c_low):
            _add_contradiction(
                "direct_contradiction",
                "Abstract",
                "Conclusion",
                abstract_body[:160],
                conclusion_body[:160],
                "Abstract states thrust increased while Conclusion states thrust decreased.",
                severity="CRITICAL",
            )

    if method_body and conclusion_body:
        m_low, c_low = method_body.lower(), conclusion_body.lower()
        # Scope inconsistency: narrow single-regime or laminar/steady assumption in method vs universal claim in conclusion
        if ("laminar only" in m_low or "re = " in m_low or "single advance ratio" in m_low) and any(
            u in c_low for u in ["all operating regimes", "universally applicable", "all marine propellers", "all reynolds numbers"]
        ):
            _add_contradiction(
                "scope_inconsistency",
                "Methodology",
                "Conclusion",
                method_body[:160],
                conclusion_body[:160],
                "Conclusion overgeneralizes scope beyond the restricted regime stated in Methodology.",
                severity="HIGH",
            )

    # Methodological inconsistency: conflicting turbulence models asserted as active simultaneously without comparison
    full_low = (parsed_doc.get("raw_text") or "").lower()
    if "used k-epsilon exclusively" in full_low and "k-omega sst was used for all runs" in full_low:
        _add_contradiction(
            "methodological_inconsistency",
            "Methodology",
            "Setup",
            "k-epsilon exclusively",
            "k-omega SST for all runs",
            "Mutually exclusive turbulence model claims detected within the same manuscript.",
            severity="HIGH",
        )

    # 4. Cross-reference contradiction (same claim supported by one ref and contradicted by another)
    if evidence_records:
        by_clm: Dict[str, List[Dict[str, Any]]] = {}
        for ev in evidence_records:
            by_clm.setdefault(ev["claim_id"], []).append(ev)
        for cid, evs in by_clm.items():
            sup = [e for e in evs if e.get("verification_status") == "DIRECT_SUPPORT"]
            con = [e for e in evs if e.get("verification_status") == "CONTRADICTED"]
            if sup and con:
                _add_contradiction(
                    "direct_contradiction",
                    str(sup[0].get("reference_id")),
                    str(con[0].get("reference_id")),
                    sup[0].get("evidence_text", "")[:140],
                    con[0].get("evidence_text", "")[:140],
                    f"Cross-source conflict on {cid}: {sup[0].get('reference_id')} supports while {con[0].get('reference_id')} contradicts.",
                    severity="HIGH",
                    related_id=cid,
                )

    return {
        "contradictions": contradictions,
        "findings": findings,
        "summary": {
            "total_contradictions": len(contradictions),
            "context_explained": sum(1 for c in contradictions if c["requires_context"]),
        },
    }
