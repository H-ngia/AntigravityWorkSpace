"""Master Orchestrator for `/hallucheck` v2.0.0.
Coordinates QUICK, FULL, and DEEP audit modes across Document Parsing,
Claim Registry, Multi-Source Reference Verification, Evidence Retrieval,
8-Status Citation Context Analysis, Evidence Matrix Generation,
Contradiction Detection, Numerical Recomputation, 4-Axis Equation & CFD
13-Point Integrity Audits, Hallucination Taxonomy (A-G), and Audit DB.
"""

from __future__ import annotations

import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional

try:
    import yaml
except ImportError:
    yaml = None

try:
    from . import __schema_version__, __version__
    from .audit_database import save_audit
    from .citation_context import verify_citation_context_v2
    from .citation_parser import cross_reference_citations
    from .claim_extractor import extract_claims
    from .contradiction_detector import detect_contradictions
    from .document_parser import parse_document
    from .equation_audit import audit_cfd_13_point_integrity, audit_equations_four_axes
    from .evidence_matcher import build_evidence_matrix
    from .evidence_retriever import retrieve_evidence_for_pair
    from .hallucination_detector import audit_equations_and_numbers, detect_ai_hallucination_patterns
    from .numerical_audit import audit_numerical_integrity
    from .reference_parser import parse_references
    from .reference_verifier import load_local_evidence_corpus, verify_single_reference
    from .report_generator import write_all_reports
except (ImportError, ValueError):
    from __init__ import __schema_version__, __version__
    from audit_database import save_audit
    from citation_context import verify_citation_context_v2
    from citation_parser import cross_reference_citations
    from claim_extractor import extract_claims
    from contradiction_detector import detect_contradictions
    from document_parser import parse_document
    from equation_audit import audit_cfd_13_point_integrity, audit_equations_four_axes
    from evidence_matcher import build_evidence_matrix
    from evidence_retriever import retrieve_evidence_for_pair
    from hallucination_detector import audit_equations_and_numbers, detect_ai_hallucination_patterns
    from numerical_audit import audit_numerical_integrity
    from reference_parser import parse_references
    from reference_verifier import load_local_evidence_corpus, verify_single_reference
    from report_generator import write_all_reports


CONFIG_DIR = Path(__file__).resolve().parent.parent / "config"

TAXONOMY_CATEGORIES = (
    "A_Reference",
    "B_Citation",
    "C_Content",
    "D_Numerical",
    "E_Mathematical",
    "F_Methodological",
    "G_Interpretation",
)


def classify_hallucination_taxonomy(error_type: str) -> str:
    """Map an error_type code into the 7 PART VIII Hallucination Taxonomy categories."""
    mapping = {
        "fabricated_reference": "A_Reference",
        "doi_points_to_different_paper": "A_Reference",
        "author_mismatch": "A_Reference",
        "journal_mismatch": "A_Reference",
        "year_mismatch": "A_Reference",
        "duplicate_reference": "A_Reference",
        "incomplete_metadata": "A_Reference",
        "orphan_citation": "B_Citation",
        "irrelevant_or_unsupported_citation": "B_Citation",
        "citation_misrepresented": "B_Citation",
        "citation_contradicted": "B_Citation",
        "citation_partially_supported": "B_Citation",
        "citation_misuse_detected": "B_Citation",
        "overgeneralization": "C_Content",
        "author_misattribution": "C_Content",
        "unwarranted_causal_leap": "C_Content",
        "direct_contradiction": "C_Content",
        "scope_inconsistency": "C_Content",
        "ungrounded_numerical_claim": "D_Numerical",
        "spurious_precision_hallucination": "D_Numerical",
        "numerical_inconsistency": "D_Numerical",
        "equation_dimensional_error": "E_Mathematical",
        "equation_error": "E_Mathematical",
        "missing_variable_definition": "E_Mathematical",
        "cfd_verification_validation_confusion": "F_Methodological",
        "unsupported_validation_claim": "F_Methodological",
        "missing_mesh_independence_disclosure": "F_Methodological",
        "methodological_inconsistency": "F_Methodological",
        "simulation_as_experiment_confusion": "G_Interpretation",
        "uncited_reference": "B_Citation",
    }
    return mapping.get(error_type, "C_Content")


def load_yaml_config(filename: str) -> Dict[str, Any]:
    path = CONFIG_DIR / filename
    if yaml and path.exists():
        try:
            data = yaml.safe_load(path.read_text(encoding="utf-8"))
            if isinstance(data, dict):
                return data
        except Exception:
            pass
    return {}


def _determine_final_status(counts_by_severity: Dict[str, int], unverified_count: int) -> str:
    if counts_by_severity.get("CRITICAL", 0) > 0:
        return "CRITICAL_INTEGRITY_FAILURE"
    if counts_by_severity.get("HIGH", 0) > 0:
        return "REQUIRES_MAJOR_CORRECTION"
    if counts_by_severity.get("MEDIUM", 0) > 0 or unverified_count > 0:
        return "REQUIRES_VERIFICATION"
    if counts_by_severity.get("LOW", 0) > 0 or counts_by_severity.get("INFO", 0) > 0:
        return "PASS_WITH_RESERVATIONS"
    return "PASS_VERIFIED"


def _build_section_i_conclusion(
    counts_by_severity: Dict[str, int],
    unverified_count: int,
    verified_refs: int,
    total_refs: int,
) -> str:
    """Build strictly defensible PART XII Section I audit conclusion (never overclaims)."""
    crit = counts_by_severity.get("CRITICAL", 0)
    high = counts_by_severity.get("HIGH", 0)
    med = counts_by_severity.get("MEDIUM", 0)
    if crit == 0 and high == 0:
        return (
            f"No critical unsupported claims were detected within the scope of the verification performed. "
            f"{unverified_count} claims remain unverifiable ({verified_refs}/{total_refs} references verified; {med} medium warnings)."
        )
    return (
        f"Verification detected {crit} critical and {high} high-severity integrity/support issues "
        f"({med} medium warnings; {verified_refs}/{total_refs} references verified). "
        f"{unverified_count} claims remain unverifiable within accessible sources and require manual author review before submission."
    )


def run_audit(
    source: str | Path,
    is_raw_text: bool = False,
    mode: str = "FULL",
    section_filter: Optional[str] = None,
    online: bool = True,
    evidence_paths: Optional[List[str | Path]] = None,
    custom_resolver: Optional[Callable[[Dict[str, Any]], Optional[Dict[str, Any]]]] = None,
    json_out: Optional[Path] = None,
    md_out: Optional[Path] = None,
    matrix_md_out: Optional[Path] = None,
    html_out: Optional[Path] = None,
    docx_out: Optional[Path] = None,
    save_db: bool = False,
    db_dir: Optional[Path | str] = None,
) -> Dict[str, Any]:
    """Execute `/hallucheck` v2.0.0 audit across QUICK, FULL, DEEP, or focused modes."""
    load_yaml_config("default.yaml")
    mode_norm = (mode or "FULL").strip().lower()
    if mode_norm not in ("quick", "full", "deep", "references", "citations", "equations", "prompt"):
        mode_norm = "full"

    run_ref = mode_norm in ("quick", "full", "deep", "references", "citations", "prompt")
    run_ctx = mode_norm in ("full", "deep", "citations", "prompt")
    run_ev_matrix = mode_norm in ("full", "deep", "citations")
    run_contradictions = mode_norm in ("full", "deep")
    run_num_eq = mode_norm in ("quick", "full", "deep", "equations", "prompt")
    run_cfd_full = mode_norm in ("full", "deep")

    # STEP 0: Parse document into structured sections, paragraphs, tables, figures, equations
    parsed_doc = parse_document(source, is_raw_text=is_raw_text, section_filter=section_filter)
    raw_text = parsed_doc["raw_text"]
    doc_type = parsed_doc["document_type"]
    sha256_hash = parsed_doc["sha256"]
    target_label = parsed_doc["target_source"]
    local_corpus = load_local_evidence_corpus(evidence_paths)

    now = datetime.now(timezone.utc)
    audit_id = f"HCHK-{now.strftime('%Y%m%d')}-{uuid.uuid4().hex[:6].upper()}"

    # STEP 1: Claim Extraction
    claims = extract_claims(parsed_doc, section_filter=section_filter)

    # STEP 2: Reference Extraction & Structural Cross-Referencing
    references = parse_references(raw_text, doc_type=doc_type)
    xref = cross_reference_citations(claims, references, doc_type=doc_type)

    raw_findings: List[Dict[str, Any]] = []

    if mode_norm != "equations":
        for orph in xref["orphan_citations"]:
            raw_findings.append({
                "related_id": orph["claim_id"],
                "location": orph["location"],
                "original_text": orph["marker"],
                "issue_description": f"Trích dẫn mồ côi {orph['marker']} xuất hiện trong bài nhưng không có trong danh mục References.",
                "error_type": "orphan_citation",
                "severity": "HIGH",
                "status": "UNSUPPORTED",
                "evidence": f"In-text marker {orph['marker']} absent from extracted {len(references)} references.",
                "source_checked": "Document Bibliography",
                "verification_method": "STEP 2 Citation-Reference Cross-Check",
                "confidence": "HIGH",
                "suggested_correction": f"Bổ sung tài liệu tham khảo tương ứng cho {orph['marker']} hoặc chỉnh sửa số thứ tự trích dẫn.",
            })

        for unc in xref["uncited_references"]:
            raw_findings.append({
                "related_id": unc["ref_id"],
                "location": "References",
                "original_text": unc["raw_text"][:140],
                "issue_description": f"Tài liệu {unc['ref_id']} có trong References nhưng không được trích dẫn trong nội dung đã kiểm tra.",
                "error_type": "uncited_reference",
                "severity": "LOW",
                "status": "NOT_APPLICABLE",
                "evidence": f"Marker '{unc['claimed_metadata'].get('marker')}' never referenced in body claims.",
                "source_checked": "Document Body Claims",
                "verification_method": "STEP 2 Citation-Reference Cross-Check",
                "confidence": "HIGH",
                "suggested_correction": "Trích dẫn tài liệu vào vị trí phù hợp hoặc loại bỏ khỏi danh mục References.",
            })

        for dup_id, orig_id in xref["duplicate_references"]:
            raw_findings.append({
                "related_id": dup_id,
                "location": "References",
                "original_text": dup_id,
                "issue_description": f"Tài liệu {dup_id} bị trùng lặp với {orig_id} trong danh mục References.",
                "error_type": "duplicate_reference",
                "severity": "LOW",
                "status": "CONTRADICTED",
                "evidence": f"Duplicate DOI or normalized title+year matched {orig_id}.",
                "source_checked": "Document Bibliography",
                "verification_method": "STEP 2 Duplicate Check",
                "confidence": "HIGH",
                "suggested_correction": f"Hợp nhất {dup_id} và {orig_id} thành một mục duy nhất.",
            })

        for inc in xref["incomplete_references"]:
            raw_findings.append({
                "related_id": inc["ref_id"],
                "location": "References",
                "original_text": inc["raw_text"][:140],
                "issue_description": f"Tài liệu {inc['ref_id']} thiếu trường metadata quan trọng: {', '.join(inc['missing_fields'])}.",
                "error_type": "incomplete_metadata",
                "severity": "LOW",
                "status": "PARTIALLY_VERIFIED",
                "evidence": f"Missing fields: {inc['missing_fields']}",
                "source_checked": "Extracted Reference Fields",
                "verification_method": "STEP 2 Metadata Completeness Check",
                "confidence": "HIGH",
                "suggested_correction": f"Bổ sung đầy đủ các trường ({', '.join(inc['missing_fields'])}) theo chuẩn trích dẫn.",
            })

    # STEP 3: Multi-Source Reference Existence Verification
    if run_ref:
        for ref in references:
            verify_single_reference(
                ref,
                online=online,
                local_corpus=local_corpus,
                custom_resolver=custom_resolver,
            )
            ev = ref["existence_verification"]
            cm = ref["claimed_metadata"]
            fc = ev.get("field_comparison", {})
            mismatches = fc.get("mismatches", [])
            resolved = ev.get("resolved_metadata") or {}

            if ev["status"] == "FABRICATED":
                raw_findings.append({
                    "related_id": ref["ref_id"],
                    "location": "References",
                    "original_text": ref["raw_text"][:150],
                    "issue_description": f"Tài liệu {ref['ref_id']} có dấu hiệu giả mạo hoặc DOI không tồn tại ({', '.join(mismatches) or 'Not found'}).",
                    "error_type": "fabricated_reference",
                    "severity": "CRITICAL",
                    "status": "FABRICATED",
                    "evidence": f"Checked {ev['sources_checked']}; doi_resolves={ev['doi_resolves']}; mismatches={mismatches}.",
                    "source_checked": ", ".join(ev["sources_checked"]) or "CrossRef/Handle",
                    "verification_method": "Multi-Source Reference Existence Verification",
                    "confidence": "HIGH",
                    "suggested_correction": "Xác minh lại bài báo gốc, sửa đúng DOI hoặc xóa bỏ tài liệu giả mạo.",
                })
            elif "TITLE_MISMATCH" in mismatches:
                raw_findings.append({
                    "related_id": ref["ref_id"],
                    "location": "References",
                    "original_text": f"DOI {cm.get('doi')} -> Claimed: {cm.get('title')}",
                    "issue_description": f"DOI {cm.get('doi')} trỏ đến bài báo khác ('{resolved.get('title')}').",
                    "error_type": "doi_points_to_different_paper",
                    "severity": "CRITICAL",
                    "status": "CONTRADICTED",
                    "evidence": f"Title similarity={fc.get('title_similarity')}; Resolved title='{resolved.get('title')}'.",
                    "source_checked": resolved.get("source", "Crossref/OpenAlex"),
                    "verification_method": "Multi-Source Metadata Comparison",
                    "confidence": "HIGH",
                    "suggested_correction": f"Thay thế bằng DOI chính xác cho bài '{cm.get('title')}' hoặc chỉnh sửa lại tên bài báo.",
                })
            else:
                if "AUTHOR_MISMATCH" in mismatches:
                    raw_findings.append({
                        "related_id": ref["ref_id"],
                        "location": "References",
                        "original_text": f"Authors: {cm.get('authors')}",
                        "issue_description": f"Tiêu đề khớp nhưng danh sách tác giả sai khác với bản ghi chính thức ({resolved.get('authors')[:4]}).",
                        "error_type": "author_mismatch",
                        "severity": "HIGH",
                        "status": "CONTRADICTED",
                        "evidence": f"Claimed authors={cm.get('authors')} vs Resolved={resolved.get('authors')[:4]}.",
                        "source_checked": resolved.get("source", "Crossref/OpenAlex"),
                        "verification_method": "Multi-Source Author Match",
                        "confidence": "HIGH",
                        "suggested_correction": "Cập nhật chính xác tên các tác giả theo dữ liệu Crossref/nhà xuất bản.",
                    })
                if "JOURNAL_MISMATCH" in mismatches:
                    raw_findings.append({
                        "related_id": ref["ref_id"],
                        "location": "References",
                        "original_text": f"Journal: {cm.get('journal')}",
                        "issue_description": f"Tên tạp chí/hội nghị khai báo ('{cm.get('journal')}') không khớp với bản ghi '{resolved.get('journal')}'.",
                        "error_type": "journal_mismatch",
                        "severity": "MEDIUM",
                        "status": "PARTIALLY_VERIFIED",
                        "evidence": f"Claimed journal='{cm.get('journal')}' vs Resolved='{resolved.get('journal')}'.",
                        "source_checked": resolved.get("source", "Crossref/OpenAlex"),
                        "verification_method": "Multi-Source Journal Match",
                        "confidence": "HIGH",
                        "suggested_correction": f"Hiệu chỉnh tên tạp chí thành '{resolved.get('journal')}'.",
                    })
                if "YEAR_MISMATCH" in mismatches:
                    raw_findings.append({
                        "related_id": ref["ref_id"],
                        "location": "References",
                        "original_text": f"Year: {cm.get('year')}",
                        "issue_description": f"Năm xuất bản khai báo ({cm.get('year')}) lệch so với năm chính thức ({resolved.get('year')}).",
                        "error_type": "year_mismatch",
                        "severity": "MEDIUM",
                        "status": "PARTIALLY_VERIFIED",
                        "evidence": f"Claimed year={cm.get('year')} vs Resolved year={resolved.get('year')}.",
                        "source_checked": resolved.get("source", "Crossref/OpenAlex"),
                        "verification_method": "Multi-Source Year Match",
                        "confidence": "HIGH",
                        "suggested_correction": f"Cập nhật năm xuất bản đúng thành {resolved.get('year')}.",
                    })

    # STEP 4: Evidence Retrieval & Advanced 8-Status Citation Context Verification
    evidence_records: List[Dict[str, Any]] = []
    citation_audits: List[Dict[str, Any]] = []
    if run_ctx:
        for idx, (clm, marker, matched_ref) in enumerate(xref["linked_pairs"], start=1):
            ev_rec = retrieve_evidence_for_pair(clm, matched_ref, idx)
            evidence_records.append(ev_rec)
            ca = verify_citation_context_v2(clm, marker, matched_ref, ev_rec, idx)
            citation_audits.append(ca)

            cst = ca["context_status"]
            v2_sup = ca.get("support_classification", cst)

            if cst == "FULLY_SUPPORTED":
                clm["verification_status"] = "VERIFIED"
                clm["evidence"].append(f"[{ca['citation_id']}] {ca['evidence_location']}: {ca['evidence_snippet'][:140]}")
            elif cst == "PARTIALLY_SUPPORTED":
                if clm["verification_status"] == "UNVERIFIABLE":
                    clm["verification_status"] = "PARTIALLY_VERIFIED"
                clm["evidence"].append(f"[{ca['citation_id']}] {ca['explanation']}")
                raw_findings.append({
                    "related_id": ca["citation_id"],
                    "location": clm["location"],
                    "original_text": clm["raw_text"],
                    "issue_description": ca["explanation"],
                    "error_type": "citation_partially_supported",
                    "severity": "INFO",
                    "status": "PARTIALLY_VERIFIED",
                    "evidence": ca["evidence_snippet"] or ca["evidence_location"],
                    "source_checked": ca["evidence_location"],
                    "verification_method": f"Citation Context Audit ({v2_sup})",
                    "confidence": "MEDIUM",
                    "suggested_correction": "Đính kèm bản full-text PDF của nguồn để xác minh từng con số chi tiết.",
                })
            elif cst == "MISREPRESENTED":
                clm["verification_status"] = "CONTRADICTED"
                clm["evidence"].append(ca["evidence_snippet"])
                raw_findings.append({
                    "related_id": ca["citation_id"],
                    "location": clm["location"],
                    "original_text": clm["raw_text"],
                    "issue_description": ca["explanation"],
                    "error_type": "citation_misrepresented",
                    "severity": "HIGH",
                    "status": "CONTRADICTED",
                    "evidence": ca["evidence_snippet"],
                    "source_checked": ca["evidence_location"],
                    "verification_method": f"Citation Misuse Verification ({v2_sup})",
                    "confidence": "HIGH",
                    "suggested_correction": "Sửa lại diễn giải cho đúng phạm vi, giả thuyết, mô hình và điều kiện nghiên cứu của nguồn.",
                })
            elif cst == "CONTRADICTED":
                clm["verification_status"] = "CONTRADICTED"
                clm["evidence"].append(ca["evidence_snippet"])
                raw_findings.append({
                    "related_id": ca["citation_id"],
                    "location": clm["location"],
                    "original_text": clm["raw_text"],
                    "issue_description": ca["explanation"],
                    "error_type": "citation_contradicted",
                    "severity": "CRITICAL",
                    "status": "CONTRADICTED",
                    "evidence": ca["evidence_snippet"],
                    "source_checked": ca["evidence_location"],
                    "verification_method": "Citation Polarity & Numeric Alignment",
                    "confidence": "HIGH",
                    "suggested_correction": "Kiểm tra lại kết quả gốc của nguồn; sửa claim hoặc gỡ bỏ trích dẫn sai lệch.",
                })
            elif cst == "UNSUPPORTED" and ca["ref_id"] is not None:
                clm["verification_status"] = "UNSUPPORTED"
                clm["evidence"].append(ca["explanation"])
                raw_findings.append({
                    "related_id": ca["citation_id"],
                    "location": clm["location"],
                    "original_text": clm["raw_text"],
                    "issue_description": ca["explanation"],
                    "error_type": "irrelevant_or_unsupported_citation",
                    "severity": "HIGH",
                    "status": "UNSUPPORTED",
                    "evidence": ca["evidence_snippet"] or ca["explanation"],
                    "source_checked": ca["evidence_location"],
                    "verification_method": "Citation Relevance Verification",
                    "confidence": "HIGH",
                    "suggested_correction": "Thay thế bằng tài liệu chuyên ngành thực sự chứng minh được luận điểm này.",
                })
            elif ca.get("misuse_patterns"):
                raw_findings.append({
                    "related_id": ca["citation_id"],
                    "location": clm["location"],
                    "original_text": clm["raw_text"],
                    "issue_description": f"Phát hiện dấu hiệu sử dụng trích dẫn chưa chuẩn ({v2_sup}): {', '.join(ca['misuse_patterns'])}.",
                    "error_type": "citation_misuse_detected",
                    "severity": "MEDIUM",
                    "status": "PARTIALLY_VERIFIED",
                    "evidence": ca["evidence_snippet"] or ca["evidence_location"],
                    "source_checked": ca["evidence_location"],
                    "verification_method": "Citation Misuse Pattern Detector",
                    "confidence": "HIGH",
                    "suggested_correction": "Thu hẹp phát biểu hoặc gắn đúng trích dẫn cho từng điều kiện riêng biệt.",
                })

    # STEP 5 & 6: Numerical Recomputation, 4-Axis Equation Audit, CFD 13-Point & Hallucinations
    eqn_num_items: List[Dict[str, Any]] = []
    num_recomputations: List[Dict[str, Any]] = []
    eq_audits: List[Dict[str, Any]] = []
    cfd_audit: Dict[str, Any] = {"applicable": False, "checklist": {}, "present_count": 0, "total_points": 13, "findings": []}

    if run_num_eq:
        eq_res = audit_equations_and_numbers(claims, raw_text)
        eqn_num_items = eq_res["items"]
        raw_findings.extend(eq_res["findings"])

        num_res = audit_numerical_integrity(claims, parsed_doc)
        num_recomputations = num_res["recomputations"]
        # Avoid duplicate findings if both legacy check and numerical_audit caught the exact same claim
        existing_pairs = {(f.get("related_id"), f.get("error_type")) for f in raw_findings}
        for nf in num_res["findings"]:
            if (nf.get("related_id"), nf.get("error_type")) not in existing_pairs:
                raw_findings.append(nf)

        eq4 = audit_equations_four_axes(claims, parsed_doc)
        eq_audits = eq4["equation_audits"]
        if len(claims) >= 4:
            raw_findings.extend(eq4["findings"])

    if run_cfd_full:
        cfd_audit = audit_cfd_13_point_integrity(claims, parsed_doc)
        existing_cfd = {(f.get("related_id"), f.get("error_type")) for f in raw_findings}
        for cf in cfd_audit.get("findings", []):
            if len(claims) < 4 and cf["error_type"] == "missing_mesh_independence_disclosure":
                continue
            if cf["error_type"] == "unsupported_validation_claim" and any(
                f.get("related_id") == cf.get("related_id") and f.get("error_type") == "cfd_verification_validation_confusion"
                for f in raw_findings
            ):
                continue
            if (cf.get("related_id"), cf.get("error_type")) not in existing_cfd:
                raw_findings.append(cf)

    if mode_norm in ("quick", "full", "deep", "prompt"):
        hallu_fnds = detect_ai_hallucination_patterns(claims, citation_audits)
        raw_findings.extend(hallu_fnds)

    # Cross-Source & Intra-Document Contradiction Detection
    contradictions: List[Dict[str, Any]] = []
    if run_contradictions:
        con_res = detect_contradictions(claims, parsed_doc, evidence_records=evidence_records, references=references)
        contradictions = con_res["contradictions"]
        existing_con = {(f.get("related_id"), f.get("error_type")) for f in raw_findings}
        for cf in con_res["findings"]:
            if (cf.get("related_id"), cf.get("error_type")) not in existing_con:
                raw_findings.append(cf)

    # Number all findings FND-001... and classify into Taxonomy Categories A-G
    findings: List[Dict[str, Any]] = []
    taxonomy_summary: Dict[str, int] = {k: 0 for k in TAXONOMY_CATEGORIES}
    for idx, f in enumerate(raw_findings, start=1):
        tax = classify_hallucination_taxonomy(f["error_type"])
        taxonomy_summary[tax] = taxonomy_summary.get(tax, 0) + 1
        findings.append({
            "finding_id": f"FND-{idx:03d}",
            "taxonomy_category": tax,
            **f,
        })

    # Aggregate statistics & unverified claims
    counts_by_status: Dict[str, int] = {}
    unverified_claims: List[Dict[str, str]] = []
    for c in claims:
        st = c["verification_status"]
        counts_by_status[st] = counts_by_status.get(st, 0) + 1
        if st == "UNVERIFIABLE":
            reason = (
                "Chưa có trích dẫn hoặc chưa truy cập được full-text/dữ liệu gốc để xác minh."
                if not c["citations"]
                else f"Nguồn trích dẫn ({', '.join(c['citations'])}) mới chỉ xác minh metadata hoặc chưa có full-text."
            )
            unverified_claims.append({"claim_id": c["claim_id"], "reason": reason})

    counts_by_severity: Dict[str, int] = {"CRITICAL": 0, "HIGH": 0, "MEDIUM": 0, "LOW": 0, "INFO": 0}
    for f in findings:
        sv = f["severity"]
        counts_by_severity[sv] = counts_by_severity.get(sv, 0) + 1

    final_status = _determine_final_status(counts_by_severity, len(unverified_claims))

    # Evidence Matrix
    evidence_matrix = build_evidence_matrix(claims, references, citation_audits, evidence_records) if run_ev_matrix else {
        "rows": [],
        "claim_trees": [],
        "summary": {"total_rows": 0, "cited_pairs": len(citation_audits), "uncited_claims": 0},
    }

    # Explicit Limitations & Full-text access disclosure
    verified_refs_count = sum(1 for r in references if r.get("existence_verification", {}).get("status") == "VERIFIED")
    abstract_only_count = sum(1 for e in evidence_records if e.get("evidence_level") == "abstract_only")
    no_ev_count = sum(1 for e in evidence_records if e.get("evidence_level") in ("none", "metadata_only"))

    limitations: List[str] = []
    if not online and custom_resolver is None:
        limitations.append("Running in OFFLINE mode: live APIs (Crossref, DOI Handle, OpenAlex, Semantic Scholar, PubMed) were disabled.")
    if not local_corpus:
        limitations.append("No local full-text PDF/DOCX reference files supplied (`--evidence`); content grounding relied on open abstracts where available.")
    if mode_norm == "deep" and (no_ev_count > 0 or abstract_only_count > 0 or not local_corpus):
        limitations.append(
            f"DEEP MODE Full-Text Disclosure: Full-text access is incomplete ({abstract_only_count} abstract-only, "
            f"{no_ev_count} metadata-only/unavailable); comprehensive claim-by-claim verification across full texts cannot be claimed."
        )
    if mode_norm not in ("full", "deep"):
        limitations.append(f"Specialized mode '{mode_norm.upper()}' executed; some downstream modules were scoped out by configuration.")
    limitations.append("Automated rules and public scholarly APIs surface traceable anomalies; paywalled articles lacking open abstracts verify to Tier A/B metadata only.")

    summary_text = (
        f"Audited {len(claims)} claims, {len(references)} references ({verified_refs_count} verified), "
        f"{len(evidence_records)} evidence records. Found {counts_by_severity['CRITICAL']} CRITICAL, "
        f"{counts_by_severity['HIGH']} HIGH, {counts_by_severity['MEDIUM']} MEDIUM, "
        f"{counts_by_severity['LOW']} LOW, {counts_by_severity['INFO']} INFO."
    )
    conclusion_text = _build_section_i_conclusion(counts_by_severity, len(unverified_claims), verified_refs_count, len(references))

    report: Dict[str, Any] = {
        "schema_version": __schema_version__,
        "tool_version": __version__,
        "audit_id": audit_id,
        "timestamp": now.isoformat(),
        "scope": {
            "target_source": target_label,
            "document_type": doc_type,
            "audit_mode": mode_norm.upper() if not section_filter else f"{mode_norm.upper()} (section: {section_filter})",
            "internet_available": online,
            "local_evidence_files": [Path(k).name for k in local_corpus.keys()],
            "file_sha256": sha256_hash,
        },
        "executive_summary": {
            "total_claims": len(claims),
            "total_references": len(references),
            "total_citations": len(citation_audits),
            "verified_references": verified_refs_count,
            "counts_by_status": counts_by_status,
            "counts_by_severity": counts_by_severity,
            "final_audit_status": final_status,
            "summary_text": summary_text,
        },
        "claims": claims,
        "references": references,
        "citation_audits": citation_audits,
        "evidence_records": evidence_records,
        "evidence_matrix": evidence_matrix,
        "contradictions": contradictions,
        "numerical_recomputations": num_recomputations,
        "equation_audits": eq_audits,
        "cfd_audit": {k: v for k, v in cfd_audit.items() if k != "findings"},
        "hallucination_taxonomy_summary": taxonomy_summary,
        "equation_and_numerical_findings": eqn_num_items,
        "findings": findings,
        "unverified_claims": unverified_claims,
        "limitations": limitations,
        "sections_a_to_i": {
            "section_a_summary": summary_text,
            "section_i_conclusion": conclusion_text,
        },
        "final_audit_status": final_status,
    }

    out_bundle = write_all_reports(
        report,
        json_path=json_out,
        md_path=md_out,
        matrix_md_path=matrix_md_out,
        html_path=html_out,
        docx_path=docx_out,
    )

    db_record = None
    if save_db or db_dir is not None:
        db_record = save_audit(
            report,
            db_dir=db_dir,
            tool_version=__version__,
            audit_config={"mode": mode_norm.upper(), "online": online, "section": section_filter},
        )

    return {"report": report, "db_record": db_record, **out_bundle}


if __name__ == "__main__":
    try:
        from .hallucheck_cli import main as _cli_main
    except (ImportError, ValueError):
        from hallucheck_cli import main as _cli_main
    _cli_main()
