"""STEP 9 — Multi-Format Report Generator Module.
Generates schema-validated JSON, 13-section Markdown, interactive HTML,
and optional DOCX audit reports from structured audit results.
"""

from __future__ import annotations

import html
import json
from pathlib import Path
from typing import Any, Dict, List, Optional

try:
    from .evidence_matcher import (
        render_evidence_matrix_html,
        render_evidence_matrix_markdown,
        render_evidence_matrix_table_markdown,
        render_evidence_matrix_tree_text,
    )
    from .schema_validator import validate_report_dict
except (ImportError, ValueError):
    from evidence_matcher import (
        render_evidence_matrix_html,
        render_evidence_matrix_markdown,
        render_evidence_matrix_table_markdown,
        render_evidence_matrix_tree_text,
    )
    from schema_validator import validate_report_dict


TEMPLATES_DIR = Path(__file__).resolve().parent.parent / "templates"


def _esc_md(text: Any) -> str:
    return str(text if text is not None else "").replace("|", "\\|").replace("\n", " ").strip()


def _shorten(text: str, max_len: int = 130) -> str:
    s = str(text or "").strip()
    return s[:max_len] + "..." if len(s) > max_len else s


def build_markdown_report(report: Dict[str, Any]) -> str:
    """Render the mandatory 13-section Markdown Audit Report."""
    ex = report["executive_summary"]
    sc = report["scope"]
    refs = report["references"]
    cits = report["citation_audits"]
    eqns = report["equation_and_numerical_findings"]
    fnds = report["findings"]
    unv = report["unverified_claims"]
    lims = report["limitations"]
    final_status = report["final_audit_status"]

    # 1. Executive Summary
    exec_lines = [
        f"- **Mã kiểm toán (Audit ID):** `{report['audit_id']}`",
        f"- **Tổng số Claims đã tách (STEP 1):** {ex['total_claims']}",
        f"- **Tổng số References đã trích xuất (STEP 2):** {ex['total_references']}",
        f"- **Tổng số lượt kiểm tra ngữ cảnh Citation (STEP 4):** {ex['total_citations']}",
        f"- **Thống kê theo Status:** `{json.dumps(ex['counts_by_status'], ensure_ascii=False)}`",
        f"- **Thống kê theo Severity:** `{json.dumps(ex['counts_by_severity'], ensure_ascii=False)}`",
        f"- **Trạng thái kết luận:** **`{final_status}`**",
        f"- **Tóm tắt:** {ex['summary_text']}",
    ]

    # 2. Scope
    scope_lines = [
        f"- **Nguồn kiểm tra:** `{sc['target_source']}`",
        f"- **Loại tài liệu:** `{sc['document_type']}`",
        f"- **Chế độ kiểm toán:** `{sc['audit_mode']}`",
        f"- **Kết nối Internet / Open APIs:** `{sc['internet_available']}`",
        f"- **Mã toàn vẹn SHA-256:** `{sc['file_sha256']}`",
        f"- **Tài liệu đối chứng cục bộ:** {', '.join(sc['local_evidence_files']) if sc['local_evidence_files'] else 'Không có'}",
    ]

    # 3. Audit Methodology
    meth_lines = [
        "- Thực hiện đầy đủ quy trình kiểm toán 9 bước (**STEP 0 → STEP 9**) của `/hallucheck`:",
        "  1. **STEP 1:** Phân rã nội dung thành các đơn vị Claim nguyên tử (`CLM-xxx`) thuộc 16 phân loại.",
        "  2. **STEP 2:** Trích xuất in-text citations & bibliography, kiểm tra mồ côi/trùng lặp/thiếu trường.",
        "  3. **STEP 3:** Xác minh Reference 5 tầng (Tier 1 DOI Handle → Tier 2 Crossref/OpenAlex → Tier 3 Publisher URL → Tier 4 Multi-DB Search → Tier 5 Abstract/Local Full-text).",
        "  4. **STEP 4:** Kiểm tra ngữ cảnh trích dẫn tách biệt 3 chiều (*Nguồn tồn tại?* | *Liên quan?* | *Hỗ trợ claim?*).",
        "  5. **STEP 5 & 6:** Quét AI Hallucination heuristics, kiểm toán thứ nguyên phương trình, nhất quán số học và ranh giới CFD Verification vs. Validation.",
        "  6. **STEP 7-9:** Thu thập bằng chứng truy vết, xếp hạng Severity và xuất báo cáo chuẩn JSON Schema v1.0.0.",
    ]

    # 4. Reference Verification
    if not refs:
        ref_block = "*Không có danh mục tài liệu tham khảo (References) trong phạm vi kiểm tra.*"
    else:
        r_rows = [
            "| Ref ID | Marker | DOI | Title (Claimed) | Tier | DOI Resolves | Mismatches | Status |",
            "| :--- | :--- | :--- | :--- | :---: | :---: | :--- | :--- |",
        ]
        for r in refs:
            cm = r["claimed_metadata"]
            ev = r["existence_verification"]
            mm = ", ".join(ev.get("field_comparison", {}).get("mismatches", [])) or "None"
            r_rows.append(
                f"| {r['ref_id']} | {_esc_md(cm.get('marker') or '-')} | {_esc_md(cm.get('doi') or 'No DOI')} | "
                f"{_esc_md(_shorten(cm.get('title') or '-', 65))} | Tier {ev.get('tier_reached', 0)} | "
                f"{ev.get('doi_resolves')} | {_esc_md(mm)} | **{ev['status']}** |"
            )
        ref_block = "\n".join(r_rows)

    # 5. Citation Integrity
    if not cits:
        cit_block = "*Không có trích dẫn nội văn (in-text citation) nào trong phạm vi kiểm tra.*"
    else:
        c_rows = [
            "| Citation ID | Marker | Claim ID | Ref ID | Nguồn thật? | Liên quan? | Hỗ trợ Claim? | Context Status | Giải thích |",
            "| :--- | :--- | :--- | :--- | :---: | :---: | :---: | :--- | :--- |",
        ]
        for c in cits:
            c_rows.append(
                f"| {c['citation_id']} | {_esc_md(c['in_text_marker'])} | {c['claim_id']} | {c['ref_id'] or 'NONE'} | "
                f"{c['source_exists']} | {c['source_relevant']} | {c['supports_claim']} | "
                f"**{c['context_status']}** | {_esc_md(_shorten(c['explanation'], 110))} |"
            )
        cit_block = "\n".join(c_rows)

    # 6. Hallucination Findings
    hallu_fnds = [f for f in fnds if f["error_type"] in (
        "spurious_precision_hallucination", "ungrounded_numerical_claim",
        "unwarranted_causal_leap", "overgeneralization",
        "simulation_as_experiment_confusion", "author_misattribution",
        "fabricated_reference", "doi_points_to_different_paper",
    )]
    if not hallu_fnds:
        hallu_block = "*Không phát hiện mẫu hallucination rõ ràng nào thuộc nhóm kiểm tra tự động (vẫn cần đối chiếu full-text ở mục Unverified Claims nếu có).*"
    else:
        h_rows = [
            "| Finding ID | Related | Location | Error Type | Severity | Issue | Confidence |",
            "| :--- | :--- | :--- | :--- | :---: | :--- | :---: |",
        ]
        for f in hallu_fnds:
            h_rows.append(
                f"| {f['finding_id']} | {f['related_id']} | {_esc_md(f['location'])} | `{f['error_type']}` | "
                f"**{f['severity']}** | {_esc_md(_shorten(f['issue_description'], 110))} | {f['confidence']} |"
            )
        hallu_block = "\n".join(h_rows)

    # 7. Equation and Numerical Findings
    if not eqns:
        eqn_block = "*Không có phương trình hoặc bộ số liệu đối chứng thủy động lực học nào phát hiện lỗi trong phạm vi kiểm tra.*"
    else:
        e_rows = [
            "| Item ID | Location | Expression | Dim. Check | Num./Table Check | CFD V&V | Status | Issue |",
            "| :--- | :--- | :--- | :---: | :---: | :---: | :--- | :--- |",
        ]
        for e in eqns:
            e_rows.append(
                f"| {e['item_id']} | {_esc_md(e['location'])} | `{_esc_md(_shorten(e['expression'], 60))}` | "
                f"{e['dimensional_consistency']} | {e['text_table_consistency']} | {e['cfd_validation_check']} | "
                f"**{e['status']}** | {_esc_md(_shorten(e['issue'], 95))} |"
            )
        eqn_block = "\n".join(e_rows)

    # 8. Evidence Table (all 12 required fields per finding)
    if not fnds:
        ev_block = "*Không ghi nhận finding lỗi/cảnh báo nào.*"
    else:
        ev_rows = [
            "| ID | Vị trí | Nội dung gốc | Vấn đề | Loại lỗi | Severity | Evidence | Nguồn | Phương pháp | Confidence | Đề xuất sửa | Status |",
            "| :--- | :--- | :--- | :--- | :--- | :---: | :--- | :--- | :--- | :---: | :--- | :--- |",
        ]
        for f in fnds:
            ev_rows.append(
                f"| {f['finding_id']} | {_esc_md(f['location'])} | {_esc_md(_shorten(f['original_text'], 60))} | "
                f"{_esc_md(_shorten(f['issue_description'], 80))} | `{f['error_type']}` | **{f['severity']}** | "
                f"{_esc_md(_shorten(f['evidence'], 85))} | {_esc_md(f['source_checked'])} | "
                f"{_esc_md(f['verification_method'])} | {f['confidence']} | "
                f"{_esc_md(_shorten(f['suggested_correction'], 80))} | **{f['status']}** |"
            )
        ev_block = "\n".join(ev_rows)

    # 9. Severity Assessment
    sev_counts = ex["counts_by_severity"]
    sev_lines = [
        f"- **CRITICAL:** {sev_counts.get('CRITICAL', 0)}",
        f"- **HIGH:** {sev_counts.get('HIGH', 0)}",
        f"- **MEDIUM:** {sev_counts.get('MEDIUM', 0)}",
        f"- **LOW:** {sev_counts.get('LOW', 0)}",
        f"- **INFO:** {sev_counts.get('INFO', 0)}",
    ]

    # 10. Recommended Corrections
    rec_lines: List[str] = []
    for sev_level in ("CRITICAL", "HIGH", "MEDIUM", "LOW", "INFO"):
        grp = [f for f in fnds if f["severity"] == sev_level]
        if grp:
            rec_lines.append(f"### Mức độ {sev_level}")
            for f in grp:
                rec_lines.append(f"- **[{f['finding_id']} | {f['related_id']}]** ({f['location']}): {f['suggested_correction']}")
    if not rec_lines:
        rec_lines.append("- *(Không có hành động sửa chữa bắt buộc nào)*")

    # 11. Unverified Claims
    if not unv:
        unv_block = "*Tất cả các claim trong phạm vi kiểm tra đã được xử lý.*"
    else:
        u_rows = [
            "| Claim ID | Lý do chưa thể xác minh |",
            "| :--- | :--- |",
        ]
        for u in unv[:60]:
            u_rows.append(f"| {u['claim_id']} | {_esc_md(u['reason'])} |")
        if len(unv) > 60:
            u_rows.append(f"| ... | Còn {len(unv) - 60} claim khác trong file JSON chi tiết |")
        unv_block = "\n".join(u_rows)

    # 12. Limitations
    lim_block = "\n".join(f"- {l}" for l in lims) if lims else "- Không có giới hạn đặc biệt."

    # 13. Final Audit Status
    sec_i_conclusion = (report.get("sections_a_to_i") or {}).get("section_i_conclusion") or (
        f"Audited {ex['total_claims']} claims; {len(unv)} claims remain unverifiable within accessible sources."
    )
    final_block = (
        f"- **FINAL AUDIT STATUS:** **`{final_status}`**\n"
        f"- **Section I Conclusion:** {sec_i_conclusion}\n"
        f"- **Mandatory Scholarly Notice (Principle 15):** Verification reflects currently accessible sources and deterministic rules; "
        f"no automated check guarantees complete absence of errors or hallucinations."
    )

    # Render Sections A-I for v2 template
    verified_refs = sum(1 for r in refs if r.get("existence_verification", {}).get("status") == "VERIFIED")
    sev_c = ex["counts_by_severity"]
    tax = report.get("hallucination_taxonomy_summary") or {}
    section_a = (
        f"- **Total claims:** {ex['total_claims']} | **Total references:** {ex['total_references']} "
        f"(**Verified:** {verified_refs})\n"
        f"- **Severity breakdown:** CRITICAL={sev_c.get('CRITICAL', 0)}, HIGH={sev_c.get('HIGH', 0)}, "
        f"MEDIUM={sev_c.get('MEDIUM', 0)}, LOW={sev_c.get('LOW', 0)}, INFO={sev_c.get('INFO', 0)}\n"
        f"- **Taxonomy (A–G):** `{json.dumps(tax, ensure_ascii=False)}`\n"
        f"- **Unverifiable claims:** {len(unv)}\n"
        f"- **Summary:** {ex['summary_text']}"
    )
    section_b = ref_block

    claim_rows = [
        "| Claim ID | Section | Type | Status | Citations | Claim Excerpt |",
        "| :--- | :--- | :--- | :--- | :--- | :--- |",
    ]
    for clm in report.get("claims", [])[:80]:
        ctype = clm.get("claim_type") or clm.get("category")
        ctext = _esc_md(_shorten(clm.get("claim_text") or clm.get("raw_text", ""), 80))
        claim_rows.append(
            f"| {clm['claim_id']} | {_esc_md(clm['location'])} | `{ctype}` | **{clm['verification_status']}** | "
            f"{_esc_md(', '.join(clm.get('citations', [])) or 'None')} | {ctext} |"
        )
    section_c = "\n".join(claim_rows) if len(claim_rows) > 2 else "*No claims extracted.*"

    ev_matrix = report.get("evidence_matrix") or {"rows": [], "claim_trees": []}
    section_d = (
        render_evidence_matrix_table_markdown(ev_matrix)
        + "\n\n```text\n"
        + render_evidence_matrix_tree_text(ev_matrix)
        + "\n```"
    )

    # Section E: Numerical Recomputations + 4-Axis Equation + CFD 13-Point
    recomps = report.get("numerical_recomputations") or []
    eq_audits = report.get("equation_audits") or []
    cfd_aud = report.get("cfd_audit") or {}
    sec_e_parts: List[str] = [eqn_block]
    if recomps:
        rc_rows = [
            "| Calc ID | Location | Formula | Reported | Recomputed | Diff | Assessment |",
            "| :--- | :--- | :--- | :--- | :--- | :---: | :--- |",
        ]
        for rc in recomps:
            rc_rows.append(
                f"| {rc['calc_id']} | {_esc_md(rc['location'])} | `{_esc_md(rc['formula_used'])}` | "
                f"{_esc_md(rc['original_reported_value'])} | {_esc_md(rc['recomputed_value'])} | "
                f"{rc['difference']} | **{rc['assessment']}** |"
            )
        sec_e_parts.append("### Independent Numerical Recomputation\n" + "\n".join(rc_rows))
    if eq_audits:
        ea_rows = [
            "| Eq ID | Section | Math | Attribution | Physical | Applicability | Notes |",
            "| :--- | :--- | :--- | :--- | :--- | :--- | :--- |",
        ]
        for ea in eq_audits:
            ea_rows.append(
                f"| {ea['equation_id']} | {_esc_md(ea['section'])} | {ea['mathematical_correctness']} | "
                f"{ea['correct_attribution']} | {ea['physical_validity']} | {ea['applicability_to_case']} | "
                f"{_esc_md(_shorten(ea['notes'], 90))} |"
            )
        sec_e_parts.append("### Four-Axis Equation Integrity\n" + "\n".join(ea_rows))
    if cfd_aud.get("applicable"):
        sec_e_parts.append(
            f"### CFD 13-Point Integrity Audit ({cfd_aud.get('present_count', 0)}/{cfd_aud.get('total_points', 13)} present)\n"
            + ", ".join(f"`{k}`={v}" for k, v in (cfd_aud.get("checklist") or {}).items())
        )
    section_e = "\n\n".join(sec_e_parts)

    # Section F: Contradiction Analysis
    cons = report.get("contradictions") or []
    if not cons:
        section_f = "*No intra-document or cross-source contradictions detected.*"
    else:
        con_rows = [
            "| ID | Type | Location A | Location B | Severity | Context Required? | Explanation |",
            "| :--- | :--- | :--- | :--- | :---: | :---: | :--- |",
        ]
        for cn in cons:
            con_rows.append(
                f"| {cn['contradiction_id']} | `{cn['contradiction_type']}` | {_esc_md(cn['location_a'])} | "
                f"{_esc_md(cn['location_b'])} | **{cn['severity']}** | {cn['requires_context']} | "
                f"{_esc_md(_shorten(cn['explanation'], 110))} |"
            )
        section_f = "\n".join(con_rows)

    section_g = "\n".join(rec_lines)
    section_h = lim_block
    section_i = f"- **Final Audit Status:** **`{final_status}`**\n- {sec_i_conclusion}"

    v2_tpl = TEMPLATES_DIR / "audit_report.md"
    if v2_tpl.exists():
        tpl = v2_tpl.read_text(encoding="utf-8")
        return tpl.format(
            audit_id=report["audit_id"],
            timestamp=report["timestamp"],
            schema_version=report["schema_version"],
            audit_mode=sc["audit_mode"],
            final_audit_status=final_status,
            section_a=section_a,
            section_b=section_b,
            section_c=section_c,
            section_d=section_d,
            section_e=section_e,
            section_f=section_f,
            section_g=section_g,
            section_h=section_h,
            section_i=section_i,
            executive_summary_block="\n".join(exec_lines),
            scope_block="\n".join(scope_lines),
            methodology_block="\n".join(meth_lines),
            reference_verification_block=ref_block,
            citation_integrity_block=cit_block,
            hallucination_findings_block=hallu_block,
            equation_numerical_block=eqn_block,
            evidence_table_block=ev_block,
            severity_assessment_block="\n".join(sev_lines),
            recommended_corrections_block="\n".join(rec_lines),
            unverified_claims_block=unv_block,
            limitations_block=lim_block,
            final_status_block=final_block,
        )

    tpl_path = TEMPLATES_DIR / "report.md"
    if tpl_path.exists():
        tpl = tpl_path.read_text(encoding="utf-8")
        return tpl.format(
            audit_id=report["audit_id"],
            timestamp=report["timestamp"],
            schema_version=report["schema_version"],
            final_audit_status=final_status,
            executive_summary_block="\n".join(exec_lines),
            scope_block="\n".join(scope_lines),
            methodology_block="\n".join(meth_lines),
            reference_verification_block=ref_block,
            citation_integrity_block=cit_block,
            hallucination_findings_block=hallu_block,
            equation_numerical_block=eqn_block,
            evidence_table_block=ev_block,
            severity_assessment_block="\n".join(sev_lines),
            recommended_corrections_block="\n".join(rec_lines),
            unverified_claims_block=unv_block,
            limitations_block=lim_block,
            final_status_block=final_block,
        )

    return "\n\n".join(exec_lines + scope_lines + meth_lines)


def build_html_report(report: Dict[str, Any]) -> str:
    """Render interactive HTML report from templates/report.html."""
    ex = report["executive_summary"]
    sc = report["scope"]
    sev = ex["counts_by_severity"]
    sections_html: List[str] = []

    sections_html.append(
        f"""<div class="card">
        <h2>1. Executive Summary &amp; Scope</h2>
        <div class="kpi-grid">
          <div class="kpi"><div class="label">Total Claims</div><div class="value">{ex['total_claims']}</div></div>
          <div class="kpi"><div class="label">References</div><div class="value">{ex['total_references']}</div></div>
          <div class="kpi"><div class="label">Critical</div><div class="value" style="color:var(--critical)">{sev.get('CRITICAL', 0)}</div></div>
          <div class="kpi"><div class="label">High</div><div class="value" style="color:var(--high)">{sev.get('HIGH', 0)}</div></div>
          <div class="kpi"><div class="label">Medium / Low</div><div class="value">{sev.get('MEDIUM', 0) + sev.get('LOW', 0)}</div></div>
        </div>
        <p><strong>Target:</strong> <code>{html.escape(sc['target_source'])}</code> |
           <strong>Type:</strong> <code>{html.escape(sc['document_type'])}</code> |
           <strong>SHA-256:</strong> <code>{html.escape(sc['file_sha256'][:16])}...</code></p>
        <p>{html.escape(ex['summary_text'])}</p>
        </div>"""
    )

    # References table
    ref_trs = ""
    for r in report["references"]:
        cm = r["claimed_metadata"]
        ev = r["existence_verification"]
        st = ev["status"]
        ref_trs += (
            f"<tr><td>{html.escape(r['ref_id'])}</td>"
            f"<td>{html.escape(str(cm.get('marker') or '-'))}</td>"
            f"<td><code>{html.escape(str(cm.get('doi') or 'No DOI'))}</code></td>"
            f"<td>{html.escape(str(cm.get('title') or '-'))}</td>"
            f"<td>Tier {ev.get('tier_reached', 0)}</td>"
            f"<td><span class='badge badge-{st}'>{st}</span></td></tr>"
        )
    sections_html.append(
        f"""<div class="card"><h2>2. Reference Verification (5-Tier Audit)</h2>
        <table><thead><tr><th>ID</th><th>Marker</th><th>DOI</th><th>Claimed Title</th><th>Tier</th><th>Status</th></tr></thead>
        <tbody>{ref_trs or '<tr><td colspan="6">No references found.</td></tr>'}</tbody></table></div>"""
    )

    # Section D: Evidence Matrix (if present)
    if report.get("evidence_matrix") and report["evidence_matrix"].get("rows"):
        sections_html.append(render_evidence_matrix_html(report["evidence_matrix"]))

    # Section E & F: Recomputations & Contradictions
    recomps = report.get("numerical_recomputations") or []
    if recomps:
        rc_trs = "".join(
            f"<tr><td>{html.escape(r['calc_id'])}</td><td>{html.escape(r['location'])}</td>"
            f"<td><code>{html.escape(r['formula_used'])}</code></td><td>{html.escape(r['original_reported_value'])}</td>"
            f"<td>{html.escape(r['recomputed_value'])}</td><td><span class='badge badge-{r['assessment']}'>{r['assessment']}</span></td></tr>"
            for r in recomps
        )
        sections_html.append(
            f"<div class='card'><h2>Section E — Independent Numerical Recomputations</h2>"
            f"<table><thead><tr><th>Calc ID</th><th>Location</th><th>Formula</th><th>Reported</th><th>Recomputed</th><th>Assessment</th></tr></thead>"
            f"<tbody>{rc_trs}</tbody></table></div>"
        )

    cons = report.get("contradictions") or []
    if cons:
        con_trs = "".join(
            f"<tr><td>{html.escape(c['contradiction_id'])}</td><td><code>{html.escape(c['contradiction_type'])}</code></td>"
            f"<td>{html.escape(c['location_a'])} vs {html.escape(c['location_b'])}</td>"
            f"<td><span class='badge badge-{c['severity']}'>{html.escape(c['severity'])}</span></td>"
            f"<td>{html.escape(c['explanation'])}</td></tr>"
            for c in cons
        )
        sections_html.append(
            f"<div class='card'><h2>Section F — Contradiction Analysis</h2>"
            f"<table><thead><tr><th>ID</th><th>Type</th><th>Locations</th><th>Severity</th><th>Explanation</th></tr></thead>"
            f"<tbody>{con_trs}</tbody></table></div>"
        )

    # Findings table
    fnd_trs = ""
    for f in report["findings"]:
        sv = f["severity"]
        st = f["status"]
        tax = f.get("taxonomy_category", "-")
        fnd_trs += (
            f"<tr><td>{html.escape(f['finding_id'])}</td>"
            f"<td><code>{html.escape(tax)}</code></td>"
            f"<td>{html.escape(f['location'])}</td>"
            f"<td><code>{html.escape(f['error_type'])}</code></td>"
            f"<td><span class='badge badge-{sv}'>{sv}</span></td>"
            f"<td>{html.escape(f['issue_description'])}</td>"
            f"<td>{html.escape(f['evidence'])}</td>"
            f"<td>{html.escape(f['suggested_correction'])}</td>"
            f"<td><span class='badge badge-{st}'>{st}</span></td></tr>"
        )
    sec_i_concl = (report.get("sections_a_to_i") or {}).get("section_i_conclusion") or (
        "Automated verification surfaces traceable evidence and anomalies; it does not claim complete absence of hallucinations."
    )
    sections_html.append(
        f"""<div class="card"><h2>3. Findings &amp; Traceable Evidence</h2>
        <table><thead><tr><th>ID</th><th>Taxonomy</th><th>Location</th><th>Type</th><th>Severity</th><th>Issue</th><th>Evidence</th><th>Correction</th><th>Status</th></tr></thead>
        <tbody>{fnd_trs or '<tr><td colspan="9">No findings logged.</td></tr>'}</tbody></table>
        <div class="disclaimer"><strong>Section I Conclusion:</strong> {html.escape(sec_i_concl)}</div>
        </div>"""
    )

    tpl_path = TEMPLATES_DIR / "audit_report.html"
    if not tpl_path.exists():
        tpl_path = TEMPLATES_DIR / "report.html"
    tpl = tpl_path.read_text(encoding="utf-8") if tpl_path.exists() else "<html><body>{{BODY_SECTIONS}}</body></html>"
    return (
        tpl.replace("{{AUDIT_ID}}", html.escape(report["audit_id"]))
        .replace("{{TIMESTAMP}}", html.escape(report["timestamp"]))
        .replace("{{SCHEMA_VERSION}}", html.escape(report["schema_version"]))
        .replace("{{AUDIT_MODE}}", html.escape(str(sc.get("audit_mode", "FULL"))))
        .replace("{{FINAL_STATUS}}", html.escape(report["final_audit_status"]))
        .replace("{{BODY_SECTIONS}}", "\n".join(sections_html))
    )


def export_docx_report(markdown_text: str, output_path: Path) -> Path:
    """Export audit report to a formatted Word (.docx) file using python-docx."""
    import docx
    doc = docx.Document()
    for line in markdown_text.splitlines():
        s = line.strip()
        if not s:
            continue
        if s.startswith("# "):
            doc.add_heading(s[2:].strip(), level=1)
        elif s.startswith("## "):
            doc.add_heading(s[3:].strip(), level=2)
        elif s.startswith("### "):
            doc.add_heading(s[4:].strip(), level=3)
        elif s.startswith("- "):
            doc.add_paragraph(s[2:].strip(), style="List Bullet")
        else:
            doc.add_paragraph(s)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(output_path))
    return output_path


def write_all_reports(
    report: Dict[str, Any],
    json_path: Optional[Path] = None,
    md_path: Optional[Path] = None,
    matrix_md_path: Optional[Path] = None,
    html_path: Optional[Path] = None,
    docx_path: Optional[Path] = None,
) -> Dict[str, Any]:
    """Validate JSON against schema and write requested output formats."""
    valid, errors = validate_report_dict(report)
    if not valid:
        raise ValueError(f"Generated audit report failed schema validation: {errors}")

    md_text = build_markdown_report(report)
    matrix_md_text = render_evidence_matrix_markdown(
        report.get("evidence_matrix") or {"rows": [], "claim_trees": []},
        audit_id=report.get("audit_id", ""),
        target_source=(report.get("scope") or {}).get("target_source", ""),
        audit_mode=(report.get("scope") or {}).get("audit_mode", ""),
        timestamp=report.get("timestamp", ""),
    )
    written: Dict[str, str] = {}

    if json_path:
        json_path.parent.mkdir(parents=True, exist_ok=True)
        json_path.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
        written["json"] = str(json_path)

    if md_path:
        md_path.parent.mkdir(parents=True, exist_ok=True)
        md_path.write_text(md_text, encoding="utf-8")
        written["markdown"] = str(md_path)

    if matrix_md_path:
        matrix_md_path.parent.mkdir(parents=True, exist_ok=True)
        matrix_md_path.write_text(matrix_md_text, encoding="utf-8")
        written["evidence_matrix_markdown"] = str(matrix_md_path)

    if html_path:
        html_path.parent.mkdir(parents=True, exist_ok=True)
        html_path.write_text(build_html_report(report), encoding="utf-8")
        written["html"] = str(html_path)

    if docx_path:
        export_docx_report(md_text, docx_path)
        written["docx"] = str(docx_path)

    return {"schema_valid": valid, "markdown": md_text, "matrix_markdown": matrix_md_text, "written_files": written}
