---
name: hallucheck
description: AI Hallucination & Reference Verification System (`/hallucheck` v2.0.0). Audits research manuscripts, theses, technical reports, BibTeX bibliographies, and AI prompts for fabricated references, DOI/metadata mismatches, citation context misuse (8 statuses, 10 misuse patterns), claim-level Evidence Matrix grounding, cross-section contradictions, independent numerical recomputation, 4-axis equation integrity, and 13-point CFD methodology audits, with persistent SQLite/JSONL audit tracking. Trigger on `/hallucheck`, "verify references", "check AI hallucinations", "audit citation support", or "audit BEMT/CFD equations".
---

# `/hallucheck` v2.0.0 — Research Integrity, Hallucination Detection & Evidence Verification System

Hệ thống kiểm toán tính toàn vẹn nghiên cứu khoa học có bằng chứng truy vết (`Evidence-Backed Scientific Integrity Audit`) cho bản thảo, luận văn, báo cáo CFD/BEMT, thư mục tài liệu tham khảo (`.bib`) và prompt nghiên cứu.

**Nguyên tắc cốt lõi:** Ưu tiên bằng chứng có thể kiểm chứng từ dữ liệu gốc, bảng biểu, phương trình và CSDL học thuật hơn phán đoán ngôn ngữ của mô hình AI. Tuyệt đối **không** bịa DOI/URL/trích dẫn, **không** đánh đồng "tồn tại DOI" với "hỗ trợ luận điểm", **không** gán `FABRICATED_REFERENCE` khi nguồn chỉ nằm sau paywall (`UNVERIFIABLE`), và **không bao giờ** kết luận bản thảo *"contains no hallucinations"*.

---

## 1. Khi nào kích hoạt
Kích hoạt khi người dùng gọi `/hallucheck` hoặc yêu cầu:
- Kiểm tra AI hallucination, tham khảo bịa đặt, lỗi DOI/metadata trong `.docx`, `.pdf`, `.md`, `.tex`, `.bib`, hoặc raw text/prompt.
- Đánh giá mức độ hỗ trợ của trích dẫn (`DIRECT_SUPPORT` vs `PARTIAL_SUPPORT` vs `INDIRECT_SUPPORT` vs `CONTEXT_MISMATCH` vs `MISREPRESENTED` vs `CONTRADICTED` vs `UNSUPPORTED` vs `UNVERIFIABLE`).
- Kiểm tra mâu thuẫn nội bộ giữa Abstract, Text, Bảng số liệu và Conclusion (có xét điều kiện biên/chế độ làm việc khác nhau).
- Tính lại độc lập $J = V/(n D)$, $\eta_0 = (J/2\pi)(K_T/K_Q)$, sai số phần trăm, kiểm toán phương trình theo 4 trục và kiểm toán 13 điểm CFD.
- So sánh lịch sử giữa hai lần kiểm toán (`--compare-with`, SQLite + JSONL audit database).

---

## 2. Kiến trúc Module v2.0.0

- **Cấu hình (`config/`):** `default.yaml`, `verification_sources.yaml`.
- **Tài liệu chuẩn (`references/`):** `audit_protocol.md`, `evidence_protocol.md`, `evidence_rules.md`, `citation_verification.md`, `hallucination_taxonomy.md`, `scientific_integrity.md`, `equation_audit.md`, `severity_matrix.md`, `report_schema.md`.
- **JSON Schemas (`schemas/`):** `audit_report.schema.json` (hỗ trợ `1.0.0` và `2.0.0`), `claim.schema.json`, `evidence.schema.json`, `reference.schema.json`.
- **Biểu mẫu (`templates/`):** `audit_report.md` (Section A–I + 13 mục tương thích), `evidence_matrix.md`, `audit_report.html`, `report.md`, `report.html`.
- **Lõi xử lý (`scripts/`):**
  - `orchestrator.py`: Điều phối 3 chế độ `QUICK`, `FULL`, `DEEP` (+ chế độ chuyên biệt `references`, `citations`, `equations`, `prompt`).
  - `document_parser.py` & `claim_extractor.py` (tương thích `claim_registry.py`): Phân tách section/đoạn/bảng/hình/phương trình và rút trích claim thuộc 13 chuẩn loại (PART III) mà không làm gãy nghĩa câu ghép.
  - `reference_parser.py` (tương thích `citation_parser.py`): Chuẩn hóa Unicode/dấu, mở rộng viết tắt tạp chí, chuẩn hóa thứ tự tên tác giả, parse `.bib` và reference.
  - `doi_checker.py`, `metadata_matcher.py`, `reference_verifier.py`: Kiểm tra đa nguồn **Tier A** (DOI Handle, Crossref, Landing page) $\to$ **Tier B** (OpenAlex, Semantic Scholar, PubMed E-utilities) $\to$ **Tier C** (local corpus / open abstracts), phân loại **10 trạng thái Reference**.
  - `evidence_retriever.py`, `citation_context.py`, `evidence_matcher.py`: Rút trích bằng chứng truy vết tới `page_or_section` + `element_location`, phát hiện **10 mẫu lạm dụng trích dẫn** và xuất **Evidence Matrix** (Markdown/JSON/HTML).
  - `contradiction_detector.py`: Phát hiện **7 lớp mâu thuẫn nội bộ** có lọc điều kiện vận hành ($J$, RPM, $Re$, môi chất) để tránh báo động giả.
  - `numerical_audit.py` & `equation_audit.py`: Tính lại số học độc lập, kiểm toán phương trình **4 trục** và kiểm toán quy trình CFD **13 điểm**.
  - `hallucination_detector.py`: Tổng hợp phân loại **Hallucination Taxonomy A–G**.
  - `audit_database.py`: Lưu phiên bản lịch sử vào SQLite (`audit_store.sqlite`) + JSONL (`audit_records.jsonl`) và đối chiếu diff (`compare_audits`).
  - `report_generator.py`, `schema_validator.py`, `hallucheck_cli.py`: Tạo báo cáo chuẩn hóa JSON/MD/Evidence Matrix MD/HTML/DOCX và kiểm định schema.

---

## 3. Ba chế độ kiểm toán chính & Tùy chọn CLI

| Chế độ | Phạm vi thực thi | Lệnh mẫu |
| :--- | :--- | :--- |
| `quick` | Kiểm tra Reference (Tier A/B), DOI, metadata, trích dẫn mồ côi | `--mode quick` |
| `full` | `quick` + Claim Extraction + Citation Context + Evidence Matrix + Contradictions + Numerical/Equation/CFD | `--mode full` |
| `deep` | `full` + Local full-text corpus + Cross-section/Table deep alignment + Tự động lưu SQLite/JSONL Audit DB | `--mode deep --save-db` |
| Focused (`references` / `citations` / `equations` / `prompt`) | Kiểm tra tập trung theo nhu cầu cụ thể | `--mode equations` |

```powershell
# Chạy DEEP audit kèm Evidence Matrix và lưu Audit Database
python ".agents/skills/hallucheck/scripts/hallucheck_cli.py" `
  --input "manuscript.md" --mode deep `
  --evidence "Document/" `
  --json "out.json" --md "out.md" --matrix-md "matrix.md" --html "out.html" `
  --save-db --db-dir "audit_db"

# So sánh với lần audit trước trong database
python ".agents/skills/hallucheck/scripts/hallucheck_cli.py" --input "manuscript_rev2.md" --mode deep --db-dir "audit_db" --compare-with "<OLD_AUDIT_ID>"

# Liệt kê lịch sử kiểm toán
python ".agents/skills/hallucheck/scripts/hallucheck_cli.py" --list-db --db-dir "audit_db"
```

---

## 4. Báo cáo Section A–I & Quy tắc bằng chứng bắt buộc

Mỗi báo cáo v2.0.0 gồm đủ **Section A–I** (đồng thời giữ 13 đề mục tương thích cho downstream parser):
- **Section A:** Executive Summary (kèm `file_sha256`, độ phủ bằng chứng, bảng phân bổ 7 nhóm Taxonomy A–G).
- **Section B:** Scope & Methodology Disclosure (nêu rõ chế độ `QUICK`/`FULL`/`DEEP`, nguồn truy vấn và giới hạn).
- **Section C:** Reference Verification Summary (DOI, Tier A/B/C, sai lệch tác giả/tạp chí/năm/volume/pages).
- **Section D:** Evidence Matrix (`CLM-xxx`, `REF-xxx`, `Support Status`, `Evidence Level`, `Page/Section/Table`, `Method`).
- **Section E:** Citation Misuse & Semantic Audit (10 mẫu lỗi diễn giải trích dẫn).
- **Section F:** Internal Contradiction Report (7 lớp mâu thuẫn có xét ngữ cảnh điều kiện làm việc).
- **Section G:** Numerical, Mathematical & CFD/Engineering Audit (bảng tính lại `CALC-xxx`, kiểm toán phương trình 4 trục `EQA-xxx`, checklist CFD 13 điểm).
- **Section H:** Unverified Claims, Suggested Corrections & Limitations.
- **Section I:** Final Defensible Audit Conclusion (sử dụng ngôn ngữ trung lập có thể bảo vệ: *"No verifiable discrepancies were identified within the audited scope and accessible sources; items requiring full-text or external validation remain marked UNVERIFIABLE."* — không bao giờ khẳng định *"không có hallucination"*).

---

## 5. Phối hợp Skill & Ràng buộc an toàn
- Nếu tài liệu là PDF scan hoặc bố cục phức tạp, phối hợp `pdfanalyze` trước khi đưa văn bản sạch cho `/hallucheck`.
- Nếu xuất báo cáo `.docx` chuẩn học thuật để nộp/in trong PROPCON, áp dụng `/checkformat` và quy chuẩn `Document/` (không ghi đè mã nguồn cốt lõi hoặc tài liệu gốc trong `Document/` khi chưa có chỉ đạo).
- Khi chạy thực thi ngoại tuyến (`--offline`), ghi rõ các mục không kiểm tra được qua internet thành `UNVERIFIABLE`.
