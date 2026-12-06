"""STEP 5 & STEP 6 — AI Hallucination, Equation, Dimensional & Numerical Auditor.
Detects unsupported numerical claims, spurious precision, unwarranted causal leaps,
overgeneralizations, simulation-vs-experiment confusion, author misattribution,
dimensional errors in canonical hydrodynamic equations, numerical inconsistencies
(e.g., J/KT/KQ/eta0 mismatch), and CFD verification vs. validation conflation.
"""

from __future__ import annotations

import math
import re
from typing import Any, Dict, List, Optional


def _parse_float(val: str) -> Optional[float]:
    try:
        return float(val)
    except ValueError:
        return None


def audit_equations_and_numbers(
    claims: List[Dict[str, Any]],
    full_text: str,
) -> Dict[str, Any]:
    """STEP 6: Audit equations, dimensional consistency, numerical consistency, and CFD claims."""
    eqn_num_items: List[Dict[str, Any]] = []
    findings: List[Dict[str, Any]] = []
    eqn_idx = 1
    num_idx = 1

    # Canonical hydrodynamic equation checks
    for clm in claims:
        txt = clm["raw_text"]
        low = txt.lower()
        loc = clm["location"]

        # 1. Check symbolic Thrust Coefficient K_T = T / (rho * n^2 * D^4)
        m_kt_sym = re.search(r"\bK_?T\s*=\s*([^\.,;]+)", txt)
        if m_kt_sym and ("/" in m_kt_sym.group(1) or re.search(r"[a-zA-Z]", m_kt_sym.group(1))):
            expr_part = m_kt_sym.group(1)
            has_d4 = bool(re.search(r"D\s*(?:\^|\*\*|\{)?\s*4", expr_part))
            has_n2 = bool(re.search(r"n\s*(?:\^|\*\*|\{)?\s*2", expr_part))
            has_rho = bool(re.search(r"(?:\\rho|rho|ρ)", expr_part, re.IGNORECASE))
            wrong_d = bool(re.search(r"D\s*(?:\^|\*\*|\{)?\s*[12356]\b|/\s*(?:\\rho|rho|ρ)[^=]*\bn\b[^2\^]*\bD\b", expr_part))
            if (not has_d4 or not has_n2 or not has_rho) or wrong_d:
                item_id = f"EQN-{eqn_idx:03d}"
                eqn_idx += 1
                issue_msg = "Công thức hệ số lực đẩy K_T sai thứ nguyên hoặc thiếu biến chuẩn. Dạng chuẩn: K_T = T / (rho * n^2 * D^4)."
                ev_msg = f"Biểu thức tìm thấy '{txt}'; phân tích ký hiệu: has_rho={has_rho}, has_n^2={has_n2}, has_D^4={has_d4}."
                eqn_num_items.append({
                    "item_id": item_id,
                    "location": loc,
                    "expression": txt[:140],
                    "dimensional_consistency": "FAIL",
                    "symbol_definitions_complete": "UNKNOWN",
                    "text_table_consistency": "NOT_APPLICABLE",
                    "cfd_validation_check": "NOT_APPLICABLE",
                    "status": "CONTRADICTED",
                    "issue": issue_msg,
                    "evidence": ev_msg,
                })
                findings.append({
                    "related_id": clm["claim_id"],
                    "location": loc,
                    "original_text": txt,
                    "issue_description": issue_msg,
                    "error_type": "equation_dimensional_error",
                    "severity": "CRITICAL",
                    "status": "CONTRADICTED",
                    "evidence": ev_msg,
                    "source_checked": "ITTC Standard Hydrodynamic Dimensional Analysis",
                    "verification_method": "Symbolic Dimensional Audit",
                    "confidence": "HIGH",
                    "suggested_correction": "Sửa lại thành K_T = T / (\\rho n^2 D^4) với T [N], \\rho [kg/m^3], n [rps], D [m].",
                })
                clm["verification_status"] = "CONTRADICTED"
                clm["evidence"].append(ev_msg)
            else:
                eqn_num_items.append({
                    "item_id": f"EQN-{eqn_idx:03d}",
                    "location": loc,
                    "expression": txt[:140],
                    "dimensional_consistency": "PASS",
                    "symbol_definitions_complete": "PASS",
                    "text_table_consistency": "NOT_APPLICABLE",
                    "cfd_validation_check": "NOT_APPLICABLE",
                    "status": "VERIFIED",
                    "issue": "None",
                    "evidence": "Matches K_T = T / (rho * n^2 * D^4) [dimensionless].",
                })
                eqn_idx += 1
                clm["verification_status"] = "VERIFIED"
                clm["evidence"].append("Matches canonical dimensional definition K_T = T / (rho * n^2 * D^4).")

        # 2. Check symbolic Torque Coefficient K_Q = Q / (rho * n^2 * D^5)
        m_kq_sym = re.search(r"\bK_?Q\s*=\s*([^\.,;]+)", txt)
        if m_kq_sym and ("/" in m_kq_sym.group(1) or re.search(r"[a-zA-Z]", m_kq_sym.group(1))):
            expr_part = m_kq_sym.group(1)
            has_d5 = bool(re.search(r"D\s*(?:\^|\*\*|\{)?\s*5", expr_part))
            has_n2 = bool(re.search(r"n\s*(?:\^|\*\*|\{)?\s*2", expr_part))
            has_rho = bool(re.search(r"(?:\\rho|rho|ρ)", expr_part, re.IGNORECASE))
            if not (has_d5 and has_n2 and has_rho):
                item_id = f"EQN-{eqn_idx:03d}"
                eqn_idx += 1
                issue_msg = "Công thức hệ số mô-men K_Q sai thứ nguyên. Dạng chuẩn: K_Q = Q / (rho * n^2 * D^5)."
                ev_msg = f"Biểu thức tìm thấy '{txt}'; has_rho={has_rho}, has_n^2={has_n2}, has_D^5={has_d5}."
                eqn_num_items.append({
                    "item_id": item_id,
                    "location": loc,
                    "expression": txt[:140],
                    "dimensional_consistency": "FAIL",
                    "symbol_definitions_complete": "UNKNOWN",
                    "text_table_consistency": "NOT_APPLICABLE",
                    "cfd_validation_check": "NOT_APPLICABLE",
                    "status": "CONTRADICTED",
                    "issue": issue_msg,
                    "evidence": ev_msg,
                })
                findings.append({
                    "related_id": clm["claim_id"],
                    "location": loc,
                    "original_text": txt,
                    "issue_description": issue_msg,
                    "error_type": "equation_dimensional_error",
                    "severity": "CRITICAL",
                    "status": "CONTRADICTED",
                    "evidence": ev_msg,
                    "source_checked": "ITTC Standard Hydrodynamic Dimensional Analysis",
                    "verification_method": "Symbolic Dimensional Audit",
                    "confidence": "HIGH",
                    "suggested_correction": "Sửa lại thành K_Q = Q / (\\rho n^2 D^5).",
                })
                clm["verification_status"] = "CONTRADICTED"
                clm["evidence"].append(ev_msg)
            else:
                eqn_num_items.append({
                    "item_id": f"EQN-{eqn_idx:03d}",
                    "location": loc,
                    "expression": txt[:140],
                    "dimensional_consistency": "PASS",
                    "symbol_definitions_complete": "PASS",
                    "text_table_consistency": "NOT_APPLICABLE",
                    "cfd_validation_check": "NOT_APPLICABLE",
                    "status": "VERIFIED",
                    "issue": "None",
                    "evidence": "Matches K_Q = Q / (rho * n^2 * D^5) [dimensionless].",
                })
                eqn_idx += 1
                clm["verification_status"] = "VERIFIED"

        # 3. Check symbolic Open Water Efficiency eta_0 = (J / 2pi) * (K_T / K_Q)
        m_eta_sym = re.search(r"(?:\\eta_?0|eta_?0|η_?0)\s*=\s*([^\.,;]+)", txt)
        if m_eta_sym and ("/" in m_eta_sym.group(1) or re.search(r"[a-zA-Z]", m_eta_sym.group(1))):
            expr_part = m_eta_sym.group(1)
            has_2pi = bool(re.search(r"2\s*\*?\s*(?:\\pi|pi|π)", expr_part, re.IGNORECASE))
            has_kt_over_kq = bool(re.search(r"K_?T.*K_?Q", expr_part))
            if not (has_2pi and has_kt_over_kq):
                item_id = f"EQN-{eqn_idx:03d}"
                eqn_idx += 1
                issue_msg = "Công thức hiệu suất thủy động nước tự do eta_0 sai hệ số 2*pi hoặc tỷ số K_T / K_Q. Dạng chuẩn: eta_0 = (J / 2*pi) * (K_T / K_Q)."
                ev_msg = f"Biểu thức tìm thấy '{txt}'; has_2pi={has_2pi}, has_KT_over_KQ={has_kt_over_kq}."
                eqn_num_items.append({
                    "item_id": item_id,
                    "location": loc,
                    "expression": txt[:140],
                    "dimensional_consistency": "FAIL",
                    "symbol_definitions_complete": "UNKNOWN",
                    "text_table_consistency": "NOT_APPLICABLE",
                    "cfd_validation_check": "NOT_APPLICABLE",
                    "status": "CONTRADICTED",
                    "issue": issue_msg,
                    "evidence": ev_msg,
                })
                findings.append({
                    "related_id": clm["claim_id"],
                    "location": loc,
                    "original_text": txt,
                    "issue_description": issue_msg,
                    "error_type": "equation_error",
                    "severity": "CRITICAL",
                    "status": "CONTRADICTED",
                    "evidence": ev_msg,
                    "source_checked": "ITTC Open-Water Propeller Efficiency Identity",
                    "verification_method": "Symbolic Formula Verification",
                    "confidence": "HIGH",
                    "suggested_correction": "Sửa lại thành \\eta_0 = \\frac{J}{2\\pi}\\frac{K_T}{K_Q}.",
                })
                clm["verification_status"] = "CONTRADICTED"
                clm["evidence"].append(ev_msg)
            else:
                eqn_num_items.append({
                    "item_id": f"EQN-{eqn_idx:03d}",
                    "location": loc,
                    "expression": txt[:140],
                    "dimensional_consistency": "PASS",
                    "symbol_definitions_complete": "PASS",
                    "text_table_consistency": "NOT_APPLICABLE",
                    "cfd_validation_check": "NOT_APPLICABLE",
                    "status": "VERIFIED",
                    "issue": "None",
                    "evidence": "Matches eta_0 = (J / (2*pi)) * (K_T / K_Q).",
                })
                eqn_idx += 1
                clm["verification_status"] = "VERIFIED"

        # 4. Numerical consistency check when J, K_T, K_Q, eta_0 appear with values in the same sentence/row
        m_j = re.search(r"\bJ\s*=\s*(\d+(?:\.\d+)?)", txt)
        m_kt = re.search(r"\bK_?T\s*=\s*(\d+(?:\.\d+)?)", txt)
        m_kq = re.search(r"\bK_?Q\s*=\s*(\d+(?:\.\d+)?)", txt)
        m_eta = re.search(r"(?:eta_?0|eta0|η_?0|η0)\s*=\s*(\d+(?:\.\d+)?)", txt, re.IGNORECASE)
        if m_j and m_kt and m_kq and m_eta:
            j_val = _parse_float(m_j.group(1))
            kt_val = _parse_float(m_kt.group(1))
            kq_val = _parse_float(m_kq.group(1))
            eta_claimed = _parse_float(m_eta.group(1))
            if j_val is not None and kt_val is not None and kq_val and eta_claimed is not None:
                eta_calc = (j_val * kt_val) / (2.0 * math.pi * kq_val)
                rel_diff = abs(eta_claimed - eta_calc) / max(eta_calc, 1e-9)
                item_id = f"NUM-{num_idx:03d}"
                num_idx += 1
                if rel_diff > 0.025:
                    ev_msg = (
                        f"Phép tính đối chứng: eta_0_calc = ({j_val} * {kt_val}) / (2*pi * {kq_val}) = "
                        f"{eta_calc:.4f}, sai lệch {rel_diff * 100:.2f}% so với giá trị khai báo {eta_claimed:.4f}."
                    )
                    eqn_num_items.append({
                        "item_id": item_id,
                        "location": loc,
                        "expression": f"J={j_val}, KT={kt_val}, KQ={kq_val}, eta0={eta_claimed}",
                        "dimensional_consistency": "PASS",
                        "symbol_definitions_complete": "PASS",
                        "text_table_consistency": "FAIL",
                        "cfd_validation_check": "NOT_APPLICABLE",
                        "status": "CONTRADICTED",
                        "issue": "Bất nhất số học nghiêm trọng giữa J, K_T, K_Q và hiệu suất eta_0.",
                        "evidence": ev_msg,
                    })
                    findings.append({
                        "related_id": clm["claim_id"],
                        "location": loc,
                        "original_text": txt,
                        "issue_description": "Giá trị hiệu suất eta_0 mâu thuẫn với công thức thủy động lực học từ J, K_T, K_Q đã nêu.",
                        "error_type": "numerical_inconsistency",
                        "severity": "CRITICAL",
                        "status": "CONTRADICTED",
                        "evidence": ev_msg,
                        "source_checked": "Propeller Identity: eta_0 = (J * K_T) / (2 * pi * K_Q)",
                        "verification_method": "Exact Arithmetic Re-computation",
                        "confidence": "HIGH",
                        "suggested_correction": f"Kiểm tra lại bảng số liệu; với J={j_val}, K_T={kt_val}, K_Q={kq_val} thì eta_0 phải xấp xỉ {eta_calc:.4f}.",
                    })
                    clm["verification_status"] = "CONTRADICTED"
                    clm["evidence"].append(ev_msg)
                else:
                    eqn_num_items.append({
                        "item_id": item_id,
                        "location": loc,
                        "expression": f"J={j_val}, KT={kt_val}, KQ={kq_val}, eta0={eta_claimed}",
                        "dimensional_consistency": "PASS",
                        "symbol_definitions_complete": "PASS",
                        "text_table_consistency": "PASS",
                        "cfd_validation_check": "NOT_APPLICABLE",
                        "status": "VERIFIED",
                        "issue": "None",
                        "evidence": f"eta_0_calc = {eta_calc:.4f} matches claimed {eta_claimed:.4f} (diff {rel_diff*100:.2f}%).",
                    })
                    clm["verification_status"] = "VERIFIED"

        # 5. CFD Verification vs. Validation conflation check
        mentions_residual = bool(re.search(r"\bresiduals?\b.*(?:10\^?[-−][4567]|1e-[4567]|below\s+10)", low))
        claims_phys_acc_from_res = bool(re.search(r"(?:confirm|prove|validate|guarantee|chứng minh|xác nhận)\w*\s+(?:physical\s+accuracy|experimental\s+agreement|độ chính xác vật lý|độ chính xác thực tế)", low))
        if mentions_residual and claims_phys_acc_from_res:
            item_id = f"NUM-{num_idx:03d}"
            num_idx += 1
            ev_msg = "Phát biểu suy diễn độ chính xác vật lý/thực nghiệm trực tiếp từ tiêu chuẩn hội tụ residual của bộ giải."
            eqn_num_items.append({
                "item_id": item_id,
                "location": loc,
                "expression": txt[:120],
                "dimensional_consistency": "NOT_APPLICABLE",
                "symbol_definitions_complete": "NOT_APPLICABLE",
                "text_table_consistency": "NOT_APPLICABLE",
                "cfd_validation_check": "FAIL",
                "status": "CONTRADICTED",
                "issue": "Nhầm lẫn giữa CFD Verification (hội tụ số/residual) và Validation (đối chứng thực nghiệm).",
                "evidence": ev_msg,
            })
            findings.append({
                "related_id": clm["claim_id"],
                "location": loc,
                "original_text": txt,
                "issue_description": "Nhầm lẫn CFD Verification với Validation: residual thấp chỉ chứng minh hội tụ lặp số học, không chứng minh mô hình đúng với thực nghiệm vật lý.",
                "error_type": "cfd_verification_validation_confusion",
                "severity": "HIGH",
                "status": "CONTRADICTED",
                "evidence": ev_msg,
                "source_checked": "ASME V&V 20 / ITTC 7.5-03-01-01",
                "verification_method": "CFD Methodology Audit",
                "confidence": "HIGH",
                "suggested_correction": "Tách riêng phần hội tụ lặp/lưới (Verification & GCI) và phần đối chiếu dữ liệu bể thử/hầm gió (Validation).",
            })
            clm["verification_status"] = "CONTRADICTED"
            clm["evidence"].append(ev_msg)

    # 6. Check conflicting diameter values across the whole text
    dia_mentions = re.findall(r"\b(?:diameter|đường kính|D)\s*=\s*(\d+(?:\.\d+)?)\s*(mm|m)\b", full_text, re.IGNORECASE)
    if len(dia_mentions) >= 2:
        norm_mm = {
            round(float(val) * (1000.0 if unit.lower() == "m" else 1.0), 2)
            for val, unit in dia_mentions
        }
        if len(norm_mm) > 1 and not any(k in full_text.lower() for k in ["benchmark", "case", "five propellers", "20keliptic"]):
            # Note potential parameter inconsistency only when single propeller expected
            item_id = f"NUM-{num_idx:03d}"
            num_idx += 1
            eqn_num_items.append({
                "item_id": item_id,
                "location": "Document-wide",
                "expression": f"Diameter values: {sorted(norm_mm)} mm",
                "dimensional_consistency": "PASS",
                "symbol_definitions_complete": "PASS",
                "text_table_consistency": "WARNING",
                "cfd_validation_check": "NOT_APPLICABLE",
                "status": "PARTIALLY_VERIFIED",
                "issue": f"Xuất hiện nhiều giá trị đường kính D khác nhau ({sorted(norm_mm)} mm); cần kiểm tra xem có thuộc các case khác nhau hay bất nhất.",
                "evidence": f"Regex extracted diameter mentions: {dia_mentions}",
            })

    return {"items": eqn_num_items, "findings": findings}


def detect_ai_hallucination_patterns(
    claims: List[Dict[str, Any]],
    citation_audits: List[Dict[str, Any]],
) -> List[Dict[str, Any]]:
    """STEP 5: Detect AI hallucination heuristics across decomposed claims."""
    findings: List[Dict[str, Any]] = []
    cit_by_claim: Dict[str, List[Dict[str, Any]]] = {}
    for ca in citation_audits:
        cit_by_claim.setdefault(ca["claim_id"], []).append(ca)

    for clm in claims:
        txt = clm["raw_text"]
        low = txt.lower()
        cid = clm["claim_id"]
        loc = clm["location"]
        has_cits = bool(clm.get("citations"))

        # Check 1: Spurious precision in unreferenced comparative/numerical claim (e.g., 47.8392% without table/figure/citation)
        spurious_m = re.search(r"\b\d+\.\d{3,}\s*%", txt)
        if spurious_m and not has_cits and not re.search(r"\b(?:table|fig\.?|figure|bảng|hình)\s*\d+", low):
            findings.append({
                "related_id": cid,
                "location": loc,
                "original_text": txt,
                "issue_description": f"Con số có độ chính xác cao bất thường ({spurious_m.group(0)}) nhưng không dẫn nguồn, không trỏ Bảng/Hình và không có dữ liệu thô.",
                "error_type": "spurious_precision_hallucination",
                "severity": "MEDIUM",
                "status": "UNSUPPORTED",
                "evidence": f"Phát hiện số thập phân >=3 chữ số '{spurious_m.group(0)}' trong {cid} với citations=[] và không tham chiếu Bảng/Hình.",
                "source_checked": "Claim & Local Table Cross-Check",
                "verification_method": "Spurious Precision Heuristic",
                "confidence": "MEDIUM",
                "suggested_correction": "Bổ sung nguồn trích dẫn, tham chiếu bảng dữ liệu thực tế hoặc làm tròn theo đúng độ phân giải phép đo.",
            })
            if clm["verification_status"] == "UNVERIFIABLE":
                clm["verification_status"] = "UNSUPPORTED"

        # Check 2: Ungrounded specific numerical/experimental claim without citation or local table/equation
        if clm["category"] in ("experimental_result", "numerical", "comparative") and not has_cits:
            has_local_ref = bool(re.search(r"\b(?:table|fig\.?|figure|eq\.?|section|bảng|hình|mục)\s*\d+|\bthis study\b|\bnghiên cứu này\b|\bpropcon\b", low))
            has_pct_or_num = bool(re.search(r"\d+(?:\.\d+)?\s*(?:%|times|x\b|hours?|days?)", low))
            if has_pct_or_num and not has_local_ref and clm["verification_status"] == "UNVERIFIABLE":
                findings.append({
                    "related_id": cid,
                    "location": loc,
                    "original_text": txt,
                    "issue_description": "Khẳng định định lượng/so sánh nêu con số cụ thể nhưng không có trích dẫn tài liệu hay tham chiếu bảng kết quả nội tại.",
                    "error_type": "ungrounded_numerical_claim",
                    "severity": "MEDIUM",
                    "status": "UNSUPPORTED",
                    "evidence": f"Claim {cid} (category={clm['category']}) chứa số liệu định lượng nhưng không có citation hay tham chiếu Table/Figure.",
                    "source_checked": "Claim Citation Registry",
                    "verification_method": "Grounded Evidence Check",
                    "confidence": "MEDIUM",
                    "suggested_correction": "Bổ sung trích dẫn nguồn gốc số liệu hoặc dẫn chiếu tới Bảng/Hình chứng minh trong bài.",
                })
                clm["verification_status"] = "UNSUPPORTED"

        # Check 3: Unwarranted causal leap / correlation-to-causation
        if re.search(r"\b(?:therefore\s+proves|proves\s+that|directly\s+causes|chứng\s+tỏ\s+chắc\s+chắn\s+rằng)\b", low) and not has_cits:
            if clm["category"] in ("conclusion", "comparative", "scientific", "factual", "numerical", "experimental_result", "cfd_simulation_result", "engineering"):
                findings.append({
                    "related_id": cid,
                    "location": loc,
                    "original_text": txt,
                    "issue_description": "Suy diễn nhân quả hoặc khẳng định chứng minh tuyệt đối thiếu bằng chứng kiểm soát biến.",
                    "error_type": "unwarranted_causal_leap",
                    "severity": "MEDIUM",
                    "status": "UNSUPPORTED",
                    "evidence": f"Claim {cid} sử dụng động từ khẳng định nhân quả mạnh mà không kèm chứng minh thực nghiệm/trích dẫn.",
                    "source_checked": "Causal Logic Heuristic",
                    "verification_method": "Linguistic & Evidence Audit",
                    "confidence": "MEDIUM",
                    "suggested_correction": "Chuyển sang diễn đạt khách quan tương ứng với tương quan quan sát được hoặc bổ sung chứng minh nhân quả.",
                })

        # Check 4: Overgeneralization beyond experimental scope
        if re.search(r"\b(?:all\s+marine\s+propellers|every\s+operating\s+condition|universally\s+optimal|mọi\s+loại\s+chân\s+vịt|mọi\s+điều\s+kiện\s+vận\s+hành)\b", low):
            findings.append({
                "related_id": cid,
                "location": loc,
                "original_text": txt,
                "issue_description": "Kết luận khái quát hóa vượt quá phạm vi mẫu kiểm chứng thực nghiệm (Overgeneralization).",
                "error_type": "overgeneralization",
                "severity": "MEDIUM",
                "status": "UNSUPPORTED",
                "evidence": f"Phát hiện cụm từ bao quát tuyệt đối trong {cid}: '{txt[:120]}'",
                "source_checked": "Scope Consistency Check",
                "verification_method": "Scope & Conclusion Audit",
                "confidence": "HIGH",
                "suggested_correction": "Giới hạn kết luận đúng vào các mẫu hình học và dải hệ số tiến đã kiểm thử.",
            })
            if clm["verification_status"] == "UNVERIFIABLE":
                clm["verification_status"] = "UNSUPPORTED"

        # Check 5: Simulation-as-experiment confusion
        if re.search(r"\b(?:cfd|numerical\s+simulation|rans)\b", low) and re.search(r"\b(?:experimental\s+proof|measured\s+experimental|thực\s+nghiệm\s+đo\s+được)\b", low):
            if "compared against experimental" not in low and "comparing cfd" not in low and "đối chiếu" not in low:
                findings.append({
                    "related_id": cid,
                    "location": loc,
                    "original_text": txt,
                    "issue_description": "Có dấu hiệu trộn lẫn kết quả mô phỏng số (CFD) với kết quả đo thực nghiệm.",
                    "error_type": "simulation_as_experiment_confusion",
                    "severity": "HIGH",
                    "status": "CONTRADICTED",
                    "evidence": f"Claim {cid} đồng thời nhắc tới CFD và khẳng định tính chất đo đạc thực nghiệm trong cùng nhận định.",
                    "source_checked": "Methodology Distinction Check",
                    "verification_method": "CFD vs EFD Boundary Audit",
                    "confidence": "MEDIUM",
                    "suggested_correction": "Phân định rõ đâu là giá trị tính toán CFD và đâu là giá trị đo đạc thực nghiệm tham chiếu.",
                })

        # Check 6: Author attribution sanity for classic naval/aerodynamics milestones
        if "bemt" in low and any(wrong in low for wrong in ["einstein", "navier", "bernoulli formulated bemt"]):
            findings.append({
                "related_id": cid,
                "location": loc,
                "original_text": txt,
                "issue_description": "Gán nhầm tác giả sáng lập phương pháp BEMT.",
                "error_type": "author_misattribution",
                "severity": "HIGH",
                "status": "CONTRADICTED",
                "evidence": "BEMT kinh điển do Glauert (1935) và Goldstein (1929) hệ thống hóa, không phải các tác giả bị gán nhầm.",
                "source_checked": "Classical Propeller Theory Literature",
                "verification_method": "Historical Attribution Check",
                "confidence": "HIGH",
                "suggested_correction": "Sửa lại quy chiếu tác giả chuẩn xác (Glauert, 1935; Goldstein, 1929).",
            })
            clm["verification_status"] = "CONTRADICTED"

    return findings
