# Academic Integrity Checker Skill

Hệ thống thẩm định và kiểm toán tính toàn vẹn học thuật dành riêng cho các bài báo khoa học nghiên cứu, bản thảo tạp chí (ISI/Scopus, STDJET, Tạp chí GTVT, Cơ học Thủy khí...) và các tài liệu kỹ thuật thuộc dự án **PROPCON 2.5**.

---

## 1. MỤC TIÊU VÀ TỔNG QUAN KIẾN TRÚC

Skill `academic-integrity-checker` được thiết kế theo nguyên tắc **Hybrid Local-First & Privacy-Preserving Architecture**:
- **Bảo mật tuyệt đối bản thảo:** Toàn bộ quá trình quét trùng lặp, phân tích văn phong máy móc và đối chiếu mã nguồn được thực hiện hoàn toàn ngoại tuyến (Local Offline Python Engine). Bản thảo nghiên cứu chưa công bố tuyệt đối không bị tải lên các máy chủ bên thứ ba.
- **Tiêu chuẩn thư mục toàn cầu:** Tích hợp trực tiếp với **CrossRef Public REST API** (chuẩn dữ liệu mở toàn cầu của ngành xuất bản) để xác minh DOI và dữ liệu bài báo khoa học trong thời gian thực mà không phát sinh chi phí hoặc yêu cầu tài khoản trả phí.
- **Tính xác thực kỹ thuật (Technical Authenticity):** Đối chiếu trực tiếp các thuật toán, công thức toán học và thông số benchmark được trình bày trong bản thảo với mã nguồn thực tế của hệ thống PROPCON (`bemt/`, `geometry/`, `cad/`, `mesh/`, `config/`).

---

## 2. CẤU TRÚC THƯ MỤC SKILL

```
.agents/skills/academic-integrity-checker/
├── SKILL.md                          <- File cấu hình và hướng dẫn kích hoạt cho AI Agent
├── README.md                         <- Hướng dẫn chi tiết sử dụng cho người dùng & lập trình viên
├── references/
│   ├── tool_classification.md       <- Bảng khảo sát và phân loại chi tiết các công cụ (Turnitin, iThenticate, Copyleaks, GPTZero, CrossRef...)
│   └── audit_guidelines.md          <- Quy chuẩn và hướng dẫn kiểm toán học thuật (phân loại trùng lặp, dấu hiệu AI, lỗi trích dẫn)
└── scripts/
    ├── __init__.py
    ├── utils.py                     <- Bộ giải mã và trích xuất tài liệu (.docx, .md, .txt, .tex), tách câu, bóc tách DOI
    ├── similarity_audit.py          <- Module quét N-gram shingle, chỉ số Jaccard, đối chiếu kho tài liệu nội bộ
    ├── ai_writing_audit.py          <- Module chẩn đoán văn phong máy móc (Humanizer rules, Not X but Y, staged openers, buzzwords)
    ├── citation_audit.py            <- Module kiểm tra trích dẫn, bắt lỗi orphan/dangling, xác minh DOI trực tiếp qua CrossRef
    ├── technical_audit.py           <- Module đối chiếu công thức, thuật toán, thông số chân vịt với mã nguồn PROPCON
    ├── report_generator.py          <- Bộ tạo báo cáo chuẩn 7 mục (MANUSCRIPT INTEGRITY AUDIT)
    └── auditor.py                   <- Master Orchestrator CLI & Programmatic API
```

---

## 3. CÁC LỆNH KÍCH HOẠT (PROMPT TRIGGERS)

Người dùng có thể gõ trực tiếp các prompt ngắn gọn sau trong cửa sổ chat với AI:

### `CHECK MANUSCRIPT`
Kiểm tra tổng thể toàn diện bản thảo trên cả 4 trụ cột: Trùng lặp, Văn phong AI, Trích dẫn và Tính xác thực kỹ thuật.

### `CHECK PLAGIARISM`
Chuyên biệt kiểm tra trùng lặp nội dung, tìm các đoạn văn sao chép hoặc paraphrase quá sát nguồn, phân loại 4 nhóm:
1. Trùng lặp có trích dẫn đúng quy cách.
2. Thuật ngữ và biểu thức kỹ thuật tiêu chuẩn (Standard boilerplate).
3. Trùng lặp đáng nghi cần viết lại (Suspicious verbatim).
4. Tự trùng lặp nội dung từ báo cáo cũ cần lưu ý (Self-plagiarism).

### `CHECK AI`
Chuyên biệt chẩn đoán nguy cơ văn phong AI (AI-Writing Risk), chỉ ra các câu có cấu trúc đối lập sáo rỗng (*Not X but Y*), mở đầu dàn dựng (*Staged openers*), bộ ba cưỡng ép (*Forced triads*), từ đệm AI (*delve into, pivotal role, a testament to...*), và các câu có nhịp điệu đơn điệu thiếu tự nhiên.

### `CHECK CITATIONS`
Chuyên biệt thẩm định trích dẫn và tài liệu tham khảo:
- Bắt lỗi trích dẫn mồ côi (Orphan citations: có `[1]` trong bài nhưng thiếu trong References).
- Bắt lỗi tài liệu treo (Dangling references: có trong References nhưng không trích dẫn).
- Kiểm tra tính hợp lệ và truy vấn trạng thái thời gian thực của DOI qua **CrossRef REST API**.
- Phát hiện DOI giả mạo hoặc do AI tự suy diễn (Hallucinated DOI / Lỗi 404).

### `CHECK TECHNICAL`
Chuyên biệt thẩm định tính xác thực kỹ thuật đối với hệ thống PROPCON:
- Kiểm tra xem các thuật toán, lớp, hàm được nhắc tới có thực sự tồn tại trong mã nguồn không.
- Đối chiếu công thức toán học (Prandtl tip loss, ITTC-1957, Weinig cascade factor...) với code Python.
- Đối chiếu các thông số hình học chân vịt ($D, B, RPM, T, V_\infty$) với bộ benchmark chuẩn.
- Cảnh báo các kết luận khái quát hóa quá đà vượt ngoài phạm vi thực nghiệm.

### `CHECK FINAL`
Chế độ kiểm toán tổng lực với tiêu chuẩn khắt khe nhất trước khi nộp bài (Pre-submission Master Audit). Rà soát và phân loại chi tiết các hành động cần thực hiện thành 4 mức: Critical, Major, Minor, Optional.

---

## 4. HƯỚNG DẪN SỬ DỤNG DÒNG LỆNH (CLI USAGE)

Ngoài việc kích hoạt qua chat prompt, bạn có thể chạy trực tiếp bộ công cụ qua giao diện dòng lệnh:

```powershell
# 1. Kiểm tra toàn diện một bản thảo Word (.docx)
python ".agents/skills/academic-integrity-checker/scripts/auditor.py" --manuscript "Document/AlgorithmResearch/Ban_Thao_Bai_Bao_PROPCON_STDJET.docx" --mode all

# 2. Kiểm tra chuyên biệt văn phong AI và xuất báo cáo ra file Markdown
python ".agents/skills/academic-integrity-checker/scripts/auditor.py" --manuscript "test/validation/mock_manuscript_test.md" --mode ai --output "Result/audit_ai_report.md"

# 3. Kiểm tra trích dẫn và xác minh DOI thời gian thực
python ".agents/skills/academic-integrity-checker/scripts/auditor.py" --manuscript "my_paper.md" --mode citations

# 4. Kiểm tra chế độ ngoại tuyến hoàn toàn (không gọi internet)
python ".agents/skills/academic-integrity-checker/scripts/auditor.py" --manuscript "my_paper.md" --mode all --no-online
```

---

## 5. CẤU TRÚC BÁO CÁO CHUẨN XUẤT RA

Mỗi lần kiểm toán, báo cáo được định dạng theo cấu trúc 7 mục:
1. **Executive Summary:** Tệp mục tiêu, phạm vi kiểm tra, công cụ sử dụng và giới hạn.
2. **Plagiarism / Similarity Findings:** Bảng chi tiết ID, Section, Đoạn cần kiểm tra, Nguồn đối chiếu, Mức rủi ro (Risk), Khuyến nghị sửa đổi.
3. **AI-Writing Findings:** Bảng chi tiết ID, Section, Đoạn đáng chú ý, Lý do, Mức tin cậy (Confidence), Khuyến nghị sửa đổi.
4. **Citation & Reference Findings:** Bảng chi tiết ID, Citation/Reference, Vấn đề, Trạng thái xác minh (Verification Status), Hành động cần làm.
5. **Technical Authenticity Findings:** Bảng chi tiết ID, Tuyên bố/Công thức/Phương pháp, Bằng chứng đối chiếu, Vấn đề, Mức độ nghiêm trọng (Severity), Hành động cần làm.
6. **Priority Action List:** Danh mục hành động phân cấp (Critical $\to$ Major $\to$ Minor $\to$ Optional).
7. **Final Assessment:** Đánh giá tổng quan: `Ready for further review`, `Requires revision`, hoặc `Requires substantial verification`.

---

## 6. NGUYÊN TẮC AN TOÀN VÀ GIỚI HẠN

1. **Tuyệt đối không giả lập chỉ số Turnitin/iThenticate:** Không bao giờ đưa ra các con số % similarity tùy tiện. Các chỉ số n-gram chỉ phản ánh mức độ trùng lặp với kho dữ liệu cục bộ được nạp.
2. **Không khẳng định tuyệt đối về quyền tác giả:** Báo cáo kiểm toán chỉ ra các điểm diễn đạt mang đặc trưng AI để nâng cao chất lượng bài viết, không đưa ra kết luận pháp lý về việc bài báo do ai viết.
3. **Bảo vệ mã nguồn và bản thảo:** Không tự ý sửa đổi văn bản gốc hoặc mã nguồn của dự án trong suốt quá trình kiểm toán.
