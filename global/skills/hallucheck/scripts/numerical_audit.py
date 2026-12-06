"""Numerical Integrity & Independent Recomputation Engine for `/hallucheck` v2.0.0.
Independently recomputes hydrodynamic formulas (eta_0, J), unit conversions
(RPM->rps, mm->m), percentages, and relative errors without fabricating inputs.
"""

from __future__ import annotations

import math
import re
from typing import Any, Dict, List, Optional


def _to_float(val: str) -> Optional[float]:
    try:
        return float(val.replace(",", "").strip())
    except Exception:
        return None


def _recompute_eta0(text: str) -> Optional[Dict[str, Any]]:
    mj = re.search(r"\bJ\s*=\s*(\d+(?:\.\d+)?)", text)
    mkt = re.search(r"\bK_?T\s*=\s*(\d+(?:\.\d+)?)", text)
    mkq = re.search(r"\bK_?Q\s*=\s*(\d+(?:\.\d+)?)", text)
    meta = re.search(r"(?:\\eta_?0|eta_?0|η_?0)\s*=\s*(\d+(?:\.\d+)?)", text)
    if not (mj and mkt and mkq and meta):
        return None
    j_v, kt_v, kq_v, eta_v = _to_float(mj.group(1)), _to_float(mkt.group(1)), _to_float(mkq.group(1)), _to_float(meta.group(1))
    if None in (j_v, kt_v, kq_v, eta_v) or kq_v <= 0:
        return None
    expected = (j_v / (2.0 * math.pi)) * (kt_v / kq_v)
    diff = abs(eta_v - expected)
    tol = max(0.015, 0.03 * expected)
    return {
        "formula_used": "eta_0 = (J / (2 * pi)) * (K_T / K_Q)",
        "original_reported_value": f"eta_0 = {eta_v:.4f}",
        "recomputed_value": f"{expected:.4f}",
        "input_data": f"J={j_v}, K_T={kt_v}, K_Q={kq_v}",
        "units": "dimensionless",
        "difference": round(diff, 5),
        "tolerance": round(tol, 5),
        "assessment": "PASS" if diff <= tol else "FAIL",
        "status": "VERIFIED" if diff <= tol else "CONTRADICTED",
    }


def _recompute_advance_ratio(text: str) -> Optional[Dict[str, Any]]:
    """Recompute J = V / (n * D) when V (m/s), n (rps or RPM), and D (m or mm) are all given."""
    mj = re.search(r"\bJ\s*=\s*(\d+(?:\.\d+)?)", text)
    mv = re.search(r"\bV(?:_?A|_?inf)?\s*=\s*(\d+(?:\.\d+)?)\s*m/s", text, re.IGNORECASE)
    md = re.search(r"\bD\s*=\s*(\d+(?:\.\d+)?)\s*(mm|m)\b", text, re.IGNORECASE)
    mn_rps = re.search(r"\bn\s*=\s*(\d+(?:\.\d+)?)\s*(?:rps|rev/s|1/s|Hz)\b", text, re.IGNORECASE)
    mrpm = re.search(r"(\d+(?:\.\d+)?)\s*RPM\b", text, re.IGNORECASE)

    if not (mj and mv and md and (mn_rps or mrpm)):
        return None

    j_rep = _to_float(mj.group(1))
    v_val = _to_float(mv.group(1))
    d_val = _to_float(md.group(1))
    d_unit = md.group(2).lower()
    if None in (j_rep, v_val, d_val) or d_val <= 0:
        return None
    d_m = d_val / 1000.0 if d_unit == "mm" else d_val

    if mn_rps:
        n_rps = _to_float(mn_rps.group(1))
        n_src = f"n={n_rps} rps"
    else:
        rpm_val = _to_float(mrpm.group(1))
        if rpm_val is None or rpm_val <= 0:
            return None
        n_rps = rpm_val / 60.0
        n_src = f"{rpm_val} RPM ({n_rps:.3f} rps)"

    if not n_rps or n_rps <= 0:
        return None

    expected_j = v_val / (n_rps * d_m)
    diff = abs(j_rep - expected_j)
    tol = max(0.01, 0.02 * expected_j)

    unit_note = ""
    if diff > tol:
        if d_unit == "mm" and abs(j_rep - v_val / (n_rps * d_val)) <= 0.02:
            unit_note = " (Suspected mm-to-m unit conversion omission for D)"
        elif mrpm and abs(j_rep - v_val / (float(mrpm.group(1)) * d_m)) <= 0.02:
            unit_note = " (Suspected RPM-to-rps conversion omission for n)"

    return {
        "formula_used": f"J = V / (n * D){unit_note}",
        "original_reported_value": f"J = {j_rep:.4f}",
        "recomputed_value": f"{expected_j:.4f}",
        "input_data": f"V={v_val} m/s, {n_src}, D={d_m} m",
        "units": "dimensionless",
        "difference": round(diff, 5),
        "tolerance": round(tol, 5),
        "assessment": "PASS" if diff <= tol else "FAIL",
        "status": "VERIFIED" if diff <= tol else "CONTRADICTED",
    }


def _recompute_percentage_diff(text: str) -> Optional[Dict[str, Any]]:
    """Verify explicit percentage reduction/increase/relative error when both A, B and % are stated."""
    m = re.search(
        r"(?:reduc|decreas|increas|improv|sav|drop)\w*\s+from\s+(\d+(?:\.\d+)?)\s*(?:[a-zA-Z%/]+)?\s+to\s+(\d+(?:\.\d+)?)\s*(?:[a-zA-Z%/]+)?[^.]{0,30}?\(\s*(\d+(?:\.\d+)?)\s*%\s*\)",
        text,
        re.IGNORECASE,
    )
    if not m:
        return None
    a_v, b_v, p_rep = _to_float(m.group(1)), _to_float(m.group(2)), _to_float(m.group(3))
    if None in (a_v, b_v, p_rep) or a_v == 0:
        return None
    expected_pct = abs(a_v - b_v) / abs(a_v) * 100.0
    diff = abs(p_rep - expected_pct)
    tol = 1.0  # 1 percentage point rounding tolerance
    return {
        "formula_used": "|X_initial - X_final| / X_initial * 100%",
        "original_reported_value": f"{p_rep:.2f}%",
        "recomputed_value": f"{expected_pct:.2f}%",
        "input_data": f"X_initial={a_v}, X_final={b_v}",
        "units": "%",
        "difference": round(diff, 3),
        "tolerance": tol,
        "assessment": "PASS" if diff <= tol else "FAIL",
        "status": "VERIFIED" if diff <= tol else "CONTRADICTED",
    }


def audit_numerical_integrity(
    claims: List[Dict[str, Any]],
    parsed_doc: Dict[str, Any],
) -> Dict[str, Any]:
    """Run independent numerical recomputations across prose claims and tables."""
    recomputations: List[Dict[str, Any]] = []
    findings: List[Dict[str, Any]] = []
    calc_idx = 1

    para_lookup: Dict[tuple, str] = {}
    for sec in parsed_doc.get("sections", []):
        sec_n = sec.get("section", "")
        for p in sec.get("paragraphs", []):
            para_lookup[(sec_n, p.get("paragraph_index"))] = p.get("text", "")

    # Check claims
    for clm in claims:
        txt = clm.get("claim_text") or clm.get("raw_text", "")
        loc = clm["location"]
        doc_loc = clm.get("document_location") or {}
        para_txt = para_lookup.get((loc, doc_loc.get("paragraph")), txt)
        for fn in (_recompute_eta0, _recompute_advance_ratio, _recompute_percentage_diff):
            res = fn(txt)
            if (
                res is None
                and fn is _recompute_eta0
                and re.search(r"(?:\\eta_?0|eta_?0|η_?0)\s*=", txt)
                and re.search(r"\bK_?T\s*=", txt)
                and re.search(r"\bK_?Q\s*=", txt)
                and not re.search(r"\bJ\s*=", txt)
                and para_txt != txt
            ):
                res = _recompute_eta0(f"{txt}\n{para_txt}")
            if res is None:
                continue
            cid = f"CALC-{calc_idx:03d}"
            calc_idx += 1
            rec = {"calc_id": cid, "related_id": clm["claim_id"], "location": loc, **res}
            recomputations.append(rec)
            if res["assessment"] == "FAIL":
                findings.append({
                    "related_id": clm["claim_id"],
                    "location": loc,
                    "original_text": txt[:150],
                    "issue_description": f"Sai lệch tính toán số học ({res['formula_used']}): báo cáo {res['original_reported_value']}, tính lại từ dữ liệu đầu vào bằng {res['recomputed_value']}.",
                    "error_type": "numerical_inconsistency",
                    "severity": "HIGH",
                    "status": "CONTRADICTED",
                    "evidence": f"{cid} inputs ({res['input_data']}): reported={res['original_reported_value']} vs recomputed={res['recomputed_value']} (diff={res['difference']} > tol={res['tolerance']}).",
                    "source_checked": res["formula_used"],
                    "verification_method": "Independent Arithmetic Recomputation",
                    "confidence": "HIGH",
                    "suggested_correction": f"Kiểm tra lại giá trị đầu vào hoặc sửa kết quả tính toán thành {res['recomputed_value']}.",
                })
                clm["verification_status"] = "CONTRADICTED"
                clm["evidence"].append(findings[-1]["evidence"])
            elif clm["verification_status"] == "UNVERIFIABLE":
                clm["verification_status"] = "VERIFIED"
                clm["evidence"].append(f"{cid}: Verified {res['formula_used']} -> {res['recomputed_value']}")

    # Check structured table rows cleanly
    for tbl in parsed_doc.get("tables", []):
        headers = tbl.get("headers", [])
        for r_idx, row in enumerate(tbl.get("rows", []), start=1):
            row_expr = ", ".join(
                f"{headers[i].strip()} = {row[i].strip()}"
                for i in range(min(len(headers), len(row)))
            )
            res = _recompute_eta0(row_expr)
            if res:
                cid = f"CALC-{calc_idx:03d}"
                calc_idx += 1
                loc = f"{tbl['table_id']} ({tbl['section']}, Row {r_idx})"
                rec = {"calc_id": cid, "related_id": tbl["table_id"], "location": loc, **res}
                recomputations.append(rec)
                if res["assessment"] == "FAIL":
                    findings.append({
                        "related_id": tbl["table_id"],
                        "location": loc,
                        "original_text": row_expr[:150],
                        "issue_description": f"Bảng {tbl['table_id']} hàng {r_idx} có sai lệch thủy động lực học: {res['original_reported_value']} vs tính lại {res['recomputed_value']}.",
                        "error_type": "numerical_inconsistency",
                        "severity": "HIGH",
                        "status": "CONTRADICTED",
                        "evidence": f"{cid} [{loc}]: {res['input_data']} -> expected {res['recomputed_value']}.",
                        "source_checked": res["formula_used"],
                        "verification_method": "Table Row Arithmetic Recomputation",
                        "confidence": "HIGH",
                        "suggested_correction": f"Hiệu chỉnh giá trị tại hàng {r_idx} thành {res['recomputed_value']}.",
                    })

    return {
        "recomputations": recomputations,
        "findings": findings,
    }
