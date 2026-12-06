"""Report Generator Module.
Produces standardized, publication-grade academic manuscript integrity audit reports
following the mandatory 7-section structure defined in PROPCON Academic Integrity Guidelines.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional


def generate_markdown_report(
    manuscript_name: str,
    audit_scope: str,
    tools_used: List[str],
    limitations: List[str],
    sim_findings: List[Dict[str, Any]],
    ai_findings: List[Dict[str, Any]],
    cit_findings: List[Dict[str, Any]],
    tech_findings: List[Dict[str, Any]],
) -> str:
    """Generate the full 7-section MANUSCRIPT INTEGRITY AUDIT report in Markdown."""
    lines: List[str] = []

    # Title
    lines.append("# MANUSCRIPT INTEGRITY AUDIT")
    lines.append("")

    # Section 1: Executive Summary
    lines.append("## 1. Executive Summary")
    lines.append(f"- **Tệp được kiểm tra (Target Manuscript):** `{manuscript_name}`")
    lines.append(f"- **Phạm vi kiểm tra (Audit Scope):** {audit_scope}")
    lines.append(f"- **Các công cụ được sử dụng (Tools & Engines):** {', '.join(tools_used)}")
    lines.append("- **Các giới hạn kiểm tra (Audit Limitations):**")
    for lim in limitations:
        lines.append(f"  * {lim}")
    lines.append("")

    # Section 2: Plagiarism / Similarity Findings
    lines.append("## 2. Plagiarism / Similarity Findings")
    if not sim_findings:
        lines.append("*Không phát hiện đoạn văn trùng lặp nguyên văn đáng nghi nào trong phạm vi cơ sở dữ liệu đối chiếu hiện có.*")
    else:
        lines.append("| ID | Section | Đoạn cần kiểm tra | Nguồn đối chiếu | Risk | Recommendation |")
        lines.append("| :--- | :--- | :--- | :--- | :--- | :--- |")
        for f in sim_findings:
            snippet = f["snippet"].replace("|", "\\|").replace("\n", " ")
            source = f["matched_source"].replace("|", "\\|")
            rec = f["recommendation"].replace("|", "\\|")
            lines.append(f"| {f['id']} | {f['section']} | {snippet} | {source} | **{f['risk']}** | {rec} |")
    lines.append("")
    lines.append("> [!NOTE]")
    lines.append("> Đây là kết quả kiểm tra sơ bộ dựa trên cơ sở dữ liệu tài liệu cục bộ và thuật toán n-gram shingles, không phải báo cáo chính thức của Turnitin hoặc iThenticate.")
    lines.append("")

    # Section 3: AI-Writing Findings
    lines.append("## 3. AI-Writing Findings")
    if not ai_findings:
        lines.append("*Không phát hiện các mẫu hình văn phong máy móc hoặc dấu hiệu AI-writing vượt ngưỡng cảnh báo.*")
    else:
        lines.append("| ID | Section | Đoạn đáng chú ý | Lý do | Confidence | Recommendation |")
        lines.append("| :--- | :--- | :--- | :--- | :--- | :--- |")
        for f in ai_findings:
            snippet = f["snippet"].replace("|", "\\|").replace("\n", " ")
            reason = f["reason"].replace("|", "\\|")
            rec = f["recommendation"].replace("|", "\\|")
            lines.append(f"| {f['id']} | {f['section']} | {snippet} | {reason} | **{f['confidence']}** | {rec} |")
    lines.append("")
    lines.append("> [!IMPORTANT]")
    lines.append("> Mức độ 'Confidence' ở đây phản ánh độ khớp mẫu hình phong cách học (Stylometric heuristics), tuyệt đối KHÔNG phải là xác suất xác định tác giả con người hay máy móc.")
    lines.append("")

    # Section 4: Citation & Reference Findings
    lines.append("## 4. Citation & Reference Findings")
    if not cit_findings:
        lines.append("*Toàn bộ trích dẫn trong thân bài và danh mục References đã được đối chiếu khớp 100%, không phát hiện trích dẫn mồ côi hoặc DOI lỗi.*")
    else:
        lines.append("| ID | Citation/Reference | Vấn đề | Verification Status | Action |")
        lines.append("| :--- | :--- | :--- | :--- | :--- |")
        for f in cit_findings:
            cite_ref = f["citation_reference"].replace("|", "\\|").replace("\n", " ")
            issue = f["issue"].replace("|", "\\|")
            status = f["verification_status"].replace("|", "\\|")
            action = f["action"].replace("|", "\\|")
            lines.append(f"| {f['id']} | {cite_ref} | {issue} | **{status}** | {action} |")
    lines.append("")

    # Section 5: Technical Authenticity Findings
    lines.append("## 5. Technical Authenticity Findings")
    if not tech_findings:
        lines.append("*Toàn bộ thuật toán, công thức toán học, thông số mô hình và tuyên bố kỹ thuật đều khớp chính xác với mã nguồn và benchmark trong repository PROPCON.*")
    else:
        lines.append("| ID | Claim/Formula/Method | Evidence | Issue | Severity | Action |")
        lines.append("| :--- | :--- | :--- | :--- | :--- | :--- |")
        for f in tech_findings:
            claim = f["claim"].replace("|", "\\|").replace("\n", " ")
            evidence = f["evidence"].replace("|", "\\|")
            issue = f["issue"].replace("|", "\\|")
            action = f["action"].replace("|", "\\|")
            lines.append(f"| {f['id']} | {claim} | {evidence} | {issue} | **{f['severity']}** | {action} |")
    lines.append("")

    # Section 6: Priority Action List
    lines.append("## 6. Priority Action List")
    critical_actions = []
    major_actions = []
    minor_actions = []
    optional_actions = []

    # Plagiarism actions
    for f in sim_findings:
        if f["risk"] == "High":
            critical_actions.append(f"[{f['id']}] Viết lại đoạn văn trùng lặp nguyên văn tại mục '{f['section']}'.")
        elif f["risk"] == "Medium":
            major_actions.append(f"[{f['id']}] Trích dẫn rõ công trình trước hoặc tái cấu trúc đoạn văn tại mục '{f['section']}'.")

    # AI-Writing actions
    for f in ai_findings:
        if f["confidence"] == "High":
            major_actions.append(f"[{f['id']}] Khắc phục văn phong máy móc / bổ sung số liệu thực nghiệm tại '{f['section']}': {f['recommendation']}")
        elif f["confidence"] == "Medium":
            minor_actions.append(f"[{f['id']}] Tinh chỉnh từ ngữ sáo rỗng tại '{f['section']}': {f['recommendation']}")
        else:
            optional_actions.append(f"[{f['id']}] Xem xét ngắt nghỉ câu hợp lý hơn tại '{f['section']}'.")

    # Citation actions
    for f in cit_findings:
        if "Suspicious" in f["verification_status"] or "Mismatch" in f["verification_status"]:
            critical_actions.append(f"[{f['id']}] {f['action']}")
        elif "Missing" in f["verification_status"]:
            major_actions.append(f"[{f['id']}] {f['action']}")
        else:
            minor_actions.append(f"[{f['id']}] {f['action']}")

    # Technical actions
    for f in tech_findings:
        if f["severity"] == "Critical":
            critical_actions.append(f"[{f['id']}] {f['action']}")
        elif f["severity"] == "Major":
            major_actions.append(f"[{f['id']}] {f['action']}")
        else:
            minor_actions.append(f"[{f['id']}] {f['action']}")

    lines.append("### Critical (Bắt buộc xử lý trước khi submit)")
    if critical_actions:
        for act in critical_actions:
            lines.append(f"- 🔴 **CRITICAL:** {act}")
    else:
        lines.append("- *(Không có vấn đề Critical)*")

    lines.append("")
    lines.append("### Major (Cần chỉnh sửa kỹ lưỡng)")
    if major_actions:
        for act in major_actions:
            lines.append(f"- 🟠 **MAJOR:** {act}")
    else:
        lines.append("- *(Không có vấn đề Major)*")

    lines.append("")
    lines.append("### Minor (Hiệu đính nhẹ nhàng)")
    if minor_actions:
        for act in minor_actions:
            lines.append(f"- 🟡 **MINOR:** {act}")
    else:
        lines.append("- *(Không có vấn đề Minor)*")

    lines.append("")
    lines.append("### Optional (Góp ý nâng cao chất lượng)")
    if optional_actions:
        for act in optional_actions:
            lines.append(f"- ⚪ **OPTIONAL:** {act}")
    else:
        lines.append("- *(Không có vấn đề Optional)*")
    lines.append("")

    # Section 7: Final Assessment
    lines.append("## 7. Final Assessment")
    if critical_actions:
        assessment_status = "**Requires substantial verification**"
        assessment_explanation = (
            "Bản thảo tồn tại các vấn đề mức độ Critical (sai lệch thông tin thư mục/DOI giả mạo, "
            "trùng lặp nguyên văn chưa trích dẫn, hoặc thuật toán không khớp với mã nguồn repository). "
            "Cần xử lý dứt điểm toàn bộ các mục Critical trước khi tiến hành nộp bài cho tạp chí."
        )
    elif major_actions:
        assessment_status = "**Requires revision**"
        assessment_explanation = (
            "Bản thảo cơ bản hoàn thiện về khung kỹ thuật nhưng cần chỉnh sửa các vấn đề Major "
            "(bổ sung trích dẫn mồ côi, khử bỏ văn phong máy móc, làm rõ phạm vi dữ liệu thực nghiệm). "
            "Sau khi hiệu chỉnh xong, bản thảo sẽ sẵn sàng để gửi bình duyệt."
        )
    else:
        assessment_status = "**Ready for further review**"
        assessment_explanation = (
            "Bản thảo đáp ứng xuất sắc các tiêu chí về tính toàn vẹn học thuật, trích dẫn chính xác, "
            "văn phong khoa học tự nhiên và tính xác thực kỹ thuật ăn khớp 100% với hệ thống PROPCON."
        )

    lines.append(f"- **Trạng thái thẩm định (Integrity Status):** {assessment_status}")
    lines.append(f"- **Nhận định tổng quan:** {assessment_explanation}")
    lines.append("")
    lines.append("> [!NOTE]")
    lines.append("> Báo cáo kiểm toán tuân thủ nguyên tắc khách quan khoa học: không áp đặt tỷ lệ phần trăm tùy tiện và tuyệt đối không đưa ra các khẳng định mang tính cam đoan tuyệt đối (như khẳng định hoàn toàn do con người viết hoặc tuyệt đối không trùng lặp).")

    return "\n".join(lines)
