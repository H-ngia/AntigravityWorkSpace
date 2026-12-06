# `/hallucheck` v2.0.0 — Research Integrity, Hallucination Detection & Evidence Verification System

## 1. Tổng quan
`/hallucheck` v2.0.0 là hệ thống kiểm toán tính toàn vẹn nghiên cứu khoa học có bằng chứng truy vết dành cho bản thảo bài báo, luận văn, báo cáo kỹ thuật CFD/BEMT, thư mục tham khảo (`.bib`) và prompt AI.

### Các năng lực cốt lõi trong v2.0.0:
- **Structured Document Parsing & Claim Registry:** Phân rã tài liệu `.pdf`, `.docx`, `.md`, `.tex`, `.bib` thành section, đoạn, bảng (`TBL-xxx`), hình và phương trình; phân loại claim theo 13 loại chuẩn khoa học (PART III) mà không chia nhỏ sai nghĩa câu ghép.
- **Multi-Source Reference Verification (Tier A / B / C):**
  - *Tier A:* DOI Handle (`doi.org/api/handles`), Crossref REST API, Landing page URL.
  - *Tier B:* OpenAlex, Semantic Scholar, PubMed E-utilities (`esearch` + `esummary`).
  - *Tier C:* Kho tài liệu local (`--evidence`) và open abstracts.
  - Chuẩn hóa dấu Unicode (`đ`/`Đ`, diacritics), viết tắt tạp chí, thứ tự tên tác giả và ánh xạ sang **10 trạng thái Reference** (`VERIFIED_MATCH`, `VERIFIED_PARTIAL_MATCH`, `DOI_MISMATCH`, `METADATA_MISMATCH`, `REFERENCE_NOT_FOUND`, `DOI_NOT_FOUND`, `DUPLICATE_REFERENCE`, `INSUFFICIENT_METADATA`, `FABRICATED_REFERENCE`, `UNVERIFIABLE`).
- **Evidence Matrix & Citation Misuse Verification:** Kiểm định 8 trạng thái hỗ trợ trích dẫn (`DIRECT_SUPPORT`, `PARTIAL_SUPPORT`, `INDIRECT_SUPPORT`, `CONTEXT_MISMATCH`, `MISREPRESENTED`, `CONTRADICTED`, `UNSUPPORTED`, `UNVERIFIABLE`), phát hiện 10 mẫu lạm dụng trích dẫn (gán giả thuyết thành sự thật, đánh đồng tương quan thành nhân quả, lệch điều kiện vận hành, khái quát quá mức...) và xuất **Evidence Matrix** độc lập (`matrix.md` + HTML + JSON).
- **Context-Aware Contradiction Detector:** Phát hiện 7 lớp mâu thuẫn nội bộ giữa Abstract / Body / Tables / Conclusions có đối chiếu điều kiện biên ($J$, RPM, $Re$, môi chất) để loại trừ cảnh báo giả.
- **Independent Numerical & 4-Axis Equation / 13-Point CFD Audit:** Tự động tính lại $\eta_0 = \frac{J}{2\pi}\frac{K_T}{K_Q}$, $J = V/(n D)$ (xử lý quy đổi `mm -> m` và `RPM -> rps`) và sai số phần trăm trên cả văn bản và bảng; kiểm toán phương trình theo 4 trục độc lập và chấm checklist CFD 13 điểm.
- **Hallucination Taxonomy A–G & Persistent SQLite/JSONL Database:** Phân loại mọi phát hiện vào 7 nhóm Taxonomy A–G và lưu lịch sử kiểm toán có hàm `compare_audits` để so sánh các phiên bản bản thảo.

---

## 2. Cấu trúc thư mục
Cài đặt đồng bộ tại:
- **Project Skill:** `.agents/skills/hallucheck/`
- **Global Personal Skill:** `C:\Users\PC\.gemini\config\skills\hallucheck\`

```text
hallucheck/
├── SKILL.md
├── README.md
├── CHANGELOG.md
├── config/
│   ├── default.yaml
│   └── verification_sources.yaml
├── references/
│   ├── audit_protocol.md
│   ├── citation_verification.md
│   ├── equation_audit.md
│   ├── evidence_protocol.md
│   ├── evidence_rules.md
│   ├── hallucination_taxonomy.md
│   ├── report_schema.md
│   ├── scientific_integrity.md
│   └── severity_matrix.md
├── schemas/
│   ├── audit_report.schema.json
│   ├── claim.schema.json
│   ├── evidence.schema.json
│   └── reference.schema.json
├── templates/
│   ├── audit_report.html
│   ├── audit_report.md
│   ├── evidence_matrix.md
│   ├── report.html
│   └── report.md
├── scripts/
│   ├── __init__.py
│   ├── audit_database.py
│   ├── citation_context.py
│   ├── citation_parser.py
│   ├── claim_extractor.py
│   ├── claim_registry.py
│   ├── contradiction_detector.py
│   ├── document_parser.py
│   ├── doi_checker.py
│   ├── equation_audit.py
│   ├── evidence_matcher.py
│   ├── evidence_retriever.py
│   ├── hallucheck_cli.py
│   ├── hallucination_detector.py
│   ├── metadata_matcher.py
│   ├── numerical_audit.py
│   ├── orchestrator.py
│   ├── reference_parser.py
│   ├── reference_verifier.py
│   ├── report_generator.py
│   └── schema_validator.py
└── tests/
    ├── __init__.py
    ├── fixtures/
    │   ├── ground_truth_benchmark.json
    │   ├── sample_manuscript_v2.md
    │   └── sample_refs.bib
    ├── test_citation_context.py
    ├── test_claim_extraction.py
    ├── test_contradiction_detection.py
    ├── test_doi_checker.py
    ├── test_evidence_matching.py
    ├── test_metadata_matching.py
    ├── test_numerical_audit.py
    ├── test_reference_verification.py
    └── test_report_schema.py
```

---

## 3. Hướng dẫn sử dụng nhanh

### 3.1. Chế độ `QUICK`, `FULL`, `DEEP` qua CLI
```powershell
# QUICK: kiểm tra reference, DOI, metadata và trích dẫn mồ côi
python ".agents/skills/hallucheck/scripts/hallucheck_cli.py" --input "manuscript.md" --mode quick --md "quick.md"

# FULL (mặc định): full pipeline + Evidence Matrix + Contradictions + Numerical/Equation/CFD
python ".agents/skills/hallucheck/scripts/hallucheck_cli.py" --input "manuscript.docx" --mode full --json "full.json" --md "full.md" --matrix-md "matrix.md" --html "full.html"

# DEEP: đối chiếu kèm kho PDF/DOCX nguồn gốc và tự động lưu vào SQLite/JSONL Audit DB
python ".agents/skills/hallucheck/scripts/hallucheck_cli.py" --input "manuscript.docx" --mode deep --evidence "Document/" --json "deep.json" --md "deep.md" --matrix-md "matrix.md" --save-db --db-dir "audit_db"

# So sánh diff giữa bản sửa mới với một audit_id cũ
python ".agents/skills/hallucheck/scripts/hallucheck_cli.py" --input "manuscript_v2.docx" --mode deep --db-dir "audit_db" --compare-with "<PREV_AUDIT_ID>"

# Liệt kê danh sách các audit đã lưu
python ".agents/skills/hallucheck/scripts/hallucheck_cli.py" --list-db --db-dir "audit_db"
```

---

## 4. Dependencies & APIs
- **Python 3.10+** (đã kiểm thử trên Python 3.13.9).
- **Thư viện môi trường có sẵn:** `PyYAML`, `sqlite3`, `pymupdf`, `python-docx`, `requests`, `httpx`, `lxml` + thư viện chuẩn Python. JSON Schema validator và BibTeX parser tích hợp nội bộ không cần cài đặt gói ngoài.
- **Public APIs (miễn phí, không cần key):** DOI Handle, Crossref REST, OpenAlex, Semantic Scholar Graph, PubMed E-utilities.

---

## 5. Giới hạn hệ thống (Honest Limitations)
1. **Nguồn nằm sau paywall:** Khi nhà xuất bản không cung cấp open abstract trên Crossref/OpenAlex/PubMed và người dùng không cấp bản PDF/full-text qua `--evidence`, hệ thống chỉ xác minh sự tồn tại & metadata, và đánh dấu ngữ cảnh trích dẫn chi tiết là `UNVERIFIABLE` (tuyệt đối không gán nhầm `FABRICATED`).
2. **Phụ thuộc mạng trong chế độ online:** Khi dùng `--offline` hoặc API công cộng tạm giới hạn tần suất (rate-limit Semantic Scholar), các mục chưa đối chiếu được sẽ giữ trạng thái `UNVERIFIABLE` cùng ghi chú nguồn chưa truy cập được.
3. **Phạm vi kiểm toán số học/phương trình tự động:** Quy tắc tính lại độc lập và 4-axis verification tập trung sâu vào thủy động lực học chân vịt ($J, K_T, K_Q, \eta_0$, tỷ lệ phần trăm, quy đổi `mm`/`RPM`) và CFD V&V; các bài toán cơ học chuyên ngành hẹp khác chỉ được kiểm định ở mức trích xuất và quy tắc tổng quát.

---

## 6. Kiểm thử
```powershell
python -m unittest discover -s ".agents/skills/hallucheck/tests" -v
python "test/validation/test_hallucheck_suite.py"
```
