"""Four-Axis Equation Integrity & 13-Point CFD Research Audit for `/hallucheck` v2.0.0.
Separates Mathematical Correctness, Attribution, Physical Validity, and Case Applicability,
and performs explicit CFD methodology auditing without fabricating missing metrics.
"""

from __future__ import annotations

import re
from typing import Any, Dict, List


CFD_CHECKLIST_ITEMS = [
    ("geometry_definition", r"\b(?:geometry|diameter|blade|naca|foil|stl|step|iges|chord)\b"),
    ("computational_domain", r"\b(?:domain|upstream|downstream|far[- ]field|radius|cylinder)\b"),
    ("boundary_conditions", r"\b(?:boundary condition|velocity[- ]inlet|pressure[- ]outlet|wall|mrf|sliding mesh|periodic)\b"),
    ("mesh_methodology", r"\b(?:mesh|grid|poly[- ]hexcore|polyhedral|tetrahedral|prism|y\+|y plus|boundary layer)\b"),
    ("mesh_independence", r"\b(?:mesh independence|grid independence|gci|grid convergence|coarse.*fine|refinement study)\b"),
    ("solver_settings", r"\b(?:solver|fluent|openfoam|simple|piso|coupled|steady|transient|unsteady|second[- ]order)\b"),
    ("turbulence_model", r"\b(?:turbulence model|k-omega|k-epsilon|sst|rans|les|des|spalart[- ]allmaras)\b"),
    ("physical_models", r"\b(?:density|viscosity|rho|cavitation|multiphase|vof|schnerr|zwart|incompressible)\b"),
    ("convergence_criteria", r"\b(?:residual|convergence|converged|iterations?|10\^?-\d)\b"),
    ("experimental_validation", r"\b(?:towing tank|wind[- ]tunnel|wind tunnel|experimental (?:data|measurement|measurements|result|results|campaign|test|tests|study|benchmark|validation)|measured (?:data|thrust|torque|values)|lovibond|14x47sf|open-water test|bể thử|hầm gió)\b"),
    ("numerical_uncertainty", r"\b(?:uncertainty|discretization error|gci|error bar|standard deviation)\b"),
    ("limitations_stated", r"\b(?:limitation|restriction|assumption|inviscid|steady[- ]state assumption)\b"),
    ("result_interpretation", r"\b(?:thrust|torque|efficiency|k_?t|k_?q|eta_?0|pressure distribution)\b"),
]


def audit_equations_four_axes(
    claims: List[Dict[str, Any]],
    parsed_doc: Dict[str, Any],
) -> Dict[str, Any]:
    """Evaluate extracted equations across the 4 independent PART VII Section 9 axes."""
    eq_audits: List[Dict[str, Any]] = []
    findings: List[Dict[str, Any]] = []
    full_low = (parsed_doc.get("raw_text") or "").lower()

    symbol_defs = {
        "T": any(p in full_low for p in ["thrust", "lực đẩy"]),
        "Q": any(p in full_low for p in ["torque", "mô-men", "moment"]),
        "rho": any(p in full_low for p in ["density", "khối lượng riêng", "rho", "\\rho", "seawater"]),
        "n": any(p in full_low for p in ["rotational speed", "rps", "rev/s", "rpm", "tốc độ quay"]),
        "D": any(p in full_low for p in ["diameter", "đường kính"]),
        "J": any(p in full_low for p in ["advance coefficient", "advance ratio", "hệ số tiến"]),
        "K_T": any(p in full_low for p in ["thrust coefficient", "hệ số lực đẩy"]),
        "K_Q": any(p in full_low for p in ["torque coefficient", "hệ số mô-men"]),
    }

    eq_list = parsed_doc.get("equations", [])
    for idx, eq in enumerate(eq_list, start=1):
        expr = eq["expression"]
        sec = eq["section"]
        low_expr = expr.lower()

        # Check dimensional/math correctness on canonical equations
        math_ok = "VERIFIED"
        issue_notes: List[str] = []

        if re.search(r"\bK_?T\s*=", expr) and ("/" in expr or re.search(r"[a-zA-Z]", expr.split("=", 1)[1])):
            has_d4 = bool(re.search(r"D\s*(?:\^|\*\*|\{)?\s*4", expr))
            has_n2 = bool(re.search(r"n\s*(?:\^|\*\*|\{)?\s*2", expr))
            has_rho = bool(re.search(r"(?:\\rho|rho|ρ)", expr, re.IGNORECASE))
            if not (has_d4 and has_n2 and has_rho):
                math_ok = "CONTRADICTED"
                issue_notes.append("Dimensional mismatch in K_T equation.")

        if re.search(r"\bK_?Q\s*=", expr) and ("/" in expr or re.search(r"[a-zA-Z]", expr.split("=", 1)[1])):
            has_d5 = bool(re.search(r"D\s*(?:\^|\*\*|\{)?\s*5", expr))
            has_n2 = bool(re.search(r"n\s*(?:\^|\*\*|\{)?\s*2", expr))
            has_rho = bool(re.search(r"(?:\\rho|rho|ρ)", expr, re.IGNORECASE))
            if not (has_d5 and has_n2 and has_rho):
                math_ok = "CONTRADICTED"
                issue_notes.append("Dimensional mismatch in K_Q equation.")

        if re.search(r"(?:\\eta_?0|eta_?0|η_?0)\s*=", expr) and ("/" in expr or re.search(r"[a-zA-Z]", expr.split("=", 1)[1])):
            has_2pi = bool(re.search(r"2\s*\*?\s*(?:\\pi|pi|π)", expr, re.IGNORECASE))
            has_kt_kq = bool(re.search(r"K_?T.*K_?Q", expr))
            if not (has_2pi and has_kt_kq):
                math_ok = "CONTRADICTED"
                issue_notes.append("Open-water efficiency formula missing 2*pi or K_T/K_Q factor.")

        # Variable definition check
        vars_in_eq = [s for s in ("T", "Q", "rho", "n", "D", "J", "K_T", "K_Q") if re.search(rf"\b{s}\b|\\{s}", expr)]
        missing_syms = [s for s in vars_in_eq if not symbol_defs.get(s, False)]

        # Attribution & Physical Validity & Applicability
        attribution = "UNVERIFIED"
        for clm in claims:
            c_txt = clm.get("claim_text") or clm.get("raw_text", "")
            if expr[:20] in c_txt or clm["location"] == sec:
                if clm.get("citations"):
                    attribution = "ATTRIBUTED" if clm["verification_status"] != "CONTRADICTED" else "MISATTRIBUTED"
                if re.search(r"\bbernoulli\b.*\b1935\b|\bbernoulli\b.*\bbemt\b", c_txt.lower()):
                    attribution = "MISATTRIBUTED"

        phys_valid = "VALID" if math_ok == "VERIFIED" else "INVALID_DIMENSIONS"
        applicability = "APPLICABLE_WITH_STATED_ASSUMPTIONS"
        if "inviscid" in low_expr or ("potential" in full_low and "viscous drag dominated" in full_low):
            applicability = "CHECK_VISCOUS_APPLICABILITY"

        if missing_syms:
            issue_notes.append(f"Symbols potentially undefined in text: {missing_syms}")

        eq_audits.append({
            "equation_id": f"EQA-{idx:03d}",
            "section": sec,
            "expression": expr,
            "mathematical_correctness": math_ok,
            "correct_attribution": attribution,
            "physical_validity": phys_valid,
            "applicability_to_case": applicability,
            "missing_symbol_definitions": missing_syms,
            "notes": "; ".join(issue_notes) if issue_notes else "All 4 axes nominal.",
        })

        if missing_syms and len(vars_in_eq) >= 2:
            findings.append({
                "related_id": f"EQA-{idx:03d}",
                "location": sec,
                "original_text": expr[:140],
                "issue_description": f"Biến toán học {missing_syms} xuất hiện trong phương trình nhưng chưa thấy định nghĩa/đơn vị rõ ràng trong văn bản.",
                "error_type": "missing_variable_definition",
                "severity": "LOW",
                "status": "PARTIALLY_VERIFIED",
                "evidence": f"Checked full document nomenclature for symbols {vars_in_eq}; missing={missing_syms}.",
                "source_checked": "Document Nomenclature & Symbol Registry",
                "verification_method": "4-Axis Equation Audit (Symbol Definitions)",
                "confidence": "MEDIUM",
                "suggested_correction": f"Bổ sung định nghĩa và đơn vị SI chuẩn cho các ký hiệu: {', '.join(missing_syms)}.",
            })

    return {
        "equation_audits": eq_audits,
        "findings": findings,
    }


def audit_cfd_13_point_integrity(
    claims: List[Dict[str, Any]],
    parsed_doc: Dict[str, Any],
) -> Dict[str, Any]:
    """Perform the 13-point CFD & Engineering Research Integrity Audit when CFD content is present."""
    raw_text = parsed_doc.get("raw_text") or ""
    low = raw_text.lower()

    is_cfd_doc = bool(re.search(r"\b(?:cfd|rans|fluent|openfoam|poly[- ]hexcore|mesh|turbulence model|residual)\b", low))
    if not is_cfd_doc:
        return {
            "applicable": False,
            "checklist": {},
            "present_count": 0,
            "total_points": len(CFD_CHECKLIST_ITEMS),
            "findings": [],
        }

    checklist: Dict[str, str] = {}
    for key, pat in CFD_CHECKLIST_ITEMS:
        checklist[key] = "PRESENT" if re.search(pat, low) else "MISSING"

    findings: List[Dict[str, Any]] = []

    # Flag unsupported validation claims (validation asserted but no experimental comparison mentioned)
    if checklist["experimental_validation"] == "MISSING":
        for clm in claims:
            c_txt = (clm.get("claim_text") or clm.get("raw_text", ""))
            if re.search(r"\b(?:validated|physical accuracy|agrees with experiment|experimental agreement)\b", c_txt.lower()):
                findings.append({
                    "related_id": clm["claim_id"],
                    "location": clm["location"],
                    "original_text": c_txt[:150],
                    "issue_description": "Tài liệu tuyên bố CFD đã được validate/đối chứng thực nghiệm nhưng không nêu dữ liệu hay nguồn đo thực nghiệm đối chứng.",
                    "error_type": "unsupported_validation_claim",
                    "severity": "HIGH",
                    "status": "UNSUPPORTED",
                    "evidence": "CFD 13-Point Audit detected validation claim while `experimental_validation` checklist item is MISSING.",
                    "source_checked": "ASME V&V 20 / ITTC 7.5-03-01-01",
                    "verification_method": "CFD 13-Point Integrity Audit",
                    "confidence": "HIGH",
                    "suggested_correction": "Bổ sung số liệu đo thực nghiệm đối chứng (bể thử/hầm gió) và sai số tương đối, hoặc hạ phát biểu xuống mức 'Verification'.",
                })
                clm["verification_status"] = "UNSUPPORTED"

    # Flag missing mesh independence study on quantitative CFD result documents
    if checklist["mesh_methodology"] == "PRESENT" and checklist["mesh_independence"] == "MISSING" and checklist["result_interpretation"] == "PRESENT":
        findings.append({
            "related_id": "CFD-MESH-INDEP",
            "location": "CFD Methodology",
            "original_text": "Mesh / Grid Independence Study",
            "issue_description": "Báo cáo CFD trình bày kết quả lực/hiệu suất nhưng chưa đề cập nghiên cứu độc lập lưới (Mesh/Grid Independence hoặc GCI).",
            "error_type": "missing_mesh_independence_disclosure",
            "severity": "LOW",
            "status": "PARTIALLY_VERIFIED",
            "evidence": "13-Point CFD Audit: `mesh_methodology=PRESENT`, `result_interpretation=PRESENT`, `mesh_independence=MISSING`.",
            "source_checked": "ITTC CFD Uncertainty Checklist",
            "verification_method": "CFD 13-Point Integrity Audit",
            "confidence": "HIGH",
            "suggested_correction": "Bổ sung bảng/mô tả kiểm tra độc lập lưới (coarse/medium/fine hoặc GCI).",
        })

    present_count = sum(1 for v in checklist.values() if v == "PRESENT")
    return {
        "applicable": True,
        "checklist": checklist,
        "present_count": present_count,
        "total_points": len(CFD_CHECKLIST_ITEMS),
        "findings": findings,
    }
