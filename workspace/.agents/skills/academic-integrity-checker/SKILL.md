---
name: academic-integrity-checker
description: >-
  Audit academic manuscripts, research papers, and technical documents for similarity/plagiarism,
  AI-writing style markers, citation & DOI validity (CrossRef verification), and technical code
  authenticity against the PROPCON repository. Trigger with prompts like 'CHECK MANUSCRIPT',
  'CHECK PLAGIARISM', 'CHECK AI', 'CHECK CITATIONS', 'CHECK TECHNICAL', 'CHECK FINAL', or
  'CHECK AI + PLAGIARISM'.
---

# Academic Integrity Checker: Thẩm Định Tính Toàn Vẹn Học Thuật Bản Thảo Khoa Học

Skill **academic-integrity-checker** cung cấp hệ thống kiểm toán học thuật chuyên dụng dành cho:
- Các bài báo nghiên cứu khoa học ứng dụng hệ thống **PROPCON 2.5**.
- Các bản thảo (manuscripts) chuẩn bị gửi các tạp chí khoa học và công nghệ Việt Nam (như STDJET, Tạp chí GTVT, Cơ học Thủy khí...) và quốc tế.
- Các tài liệu nghiên cứu kỹ thuật về CFD, BEMT, thủy động lực học chân vịt tàu thủy, hình học 3D CAD và tự động hóa thiết kế.

---

## 1. CÁC LỆNH KÍCH HOẠT (ACTIVATION TRIGGERS)

Khi nhận được một trong các prompt ngắn sau đây từ người dùng, hãy tự động kích hoạt chế độ kiểm toán tương ứng:

| Lệnh kích hoạt | Chức năng & Phạm vi kiểm tra |
| :--- | :--- |
| **`CHECK MANUSCRIPT`** | **Kiểm tra tổng thể bài báo:** Quét toàn diện cả 4 trụ cột: Trùng lặp (Similarity), Văn phong AI (AI-Writing), Trích dẫn (Citations), và Tính xác thực kỹ thuật (Technical Authenticity). |
| **`CHECK PLAGIARISM`** | **Kiểm tra similarity và nguồn đối chiếu:** Phân tích trùng lặp câu/đoạn, phân biệt trích dẫn đúng, thuật ngữ tiêu chuẩn, trùng lặp đáng nghi và tự trùng lặp nội dung. |
| **`CHECK AI`** | **Phân tích nguy cơ văn phong AI (AI-Writing Risk):** Quét các cấu trúc diễn đạt máy móc, Not X but Y, staged openers, forced triads, buzzwords sáo rỗng và độ biến thiên nhịp điệu câu. |
| **`CHECK CITATIONS`** | **Kiểm tra trích dẫn và tài liệu tham khảo:** Đối chiếu trích dẫn trong bài với References (bắt lỗi trích dẫn mồ côi, tài liệu treo), xác minh trạng thái DOI trực tiếp trên CrossRef, phát hiện DOI giả mạo. |
| **`CHECK TECHNICAL`** | **Kiểm tra tính xác thực kỹ thuật & đối chiếu repository:** Đối chiếu các thuật toán, công thức toán học, thông số chân vịt ($D, B, RPM, T, V_\infty$), phương pháp mô phỏng với mã nguồn thực tế của PROPCON. |
| **`CHECK FINAL`** | **Kiểm toán tổng lực trước khi submit:** Thực hiện toàn bộ quy trình kiểm toán ở cấp độ khắt khe nhất, rà soát mọi điểm Critical và Major trước khi gửi bản thảo cho ban biên tập tạp chí. |
| **`CHECK AI + PLAGIARISM`** | **Kiểm tra đồng thời văn phong AI và trùng lặp nội dung.** |

---

## 2. QUY TRÌNH THỰC THI 5 BƯỚC (5-STEP EXECUTION PROTOCOL)

Khi nhận được lệnh kích hoạt:

### Bước 1: Xác định bản thảo cần kiểm tra (Manuscript Identification)
- Tìm kiếm file bản thảo mục tiêu trong ngữ cảnh hội thoại hoặc yêu cầu của người dùng (ví dụ: các file `.docx`, `.md`, `.tex` trong `Document/` hoặc đường dẫn do người dùng cung cấp).
- **Nếu không xác định được file:** Dừng lại và hỏi người dùng bằng câu hỏi ngắn gọn: *"Xin vui lòng cho biết đường dẫn hoặc tên tệp bản thảo bạn muốn kiểm tra (ví dụ: `Document/AlgorithmResearch/Ban_Thao_Bai_Bao_PROPCON_STDJET.docx`)."*

### Bước 2: Đọc tài liệu và chuẩn bị dữ liệu đối chiếu
- Đọc nội dung bản thảo bằng module trích xuất văn bản (`.docx`, `.md`, `.txt`, `.tex`).
- Đọc các tài liệu kỹ thuật, mã nguồn hoặc benchmark liên quan trong PROPCON khi chạy kiểm toán kỹ thuật (`CHECK TECHNICAL` / `CHECK MANUSCRIPT`).

### Bước 3: Thực hiện kiểm toán (Execute Audit)
Chạy kịch bản kiểm toán tương ứng thông qua CLI tích hợp:
```powershell
python ".agents/skills/academic-integrity-checker/scripts/auditor.py" --manuscript "<path_to_manuscript>" --mode <all|plagiarism|ai|citations|technical|final>
```
Hoặc gọi trực tiếp các lớp kiểm toán chuyên biệt trong `.agents/skills/academic-integrity-checker/scripts/`:
- `SimilarityAuditor`: Quét n-gram shingle và Jaccard similarity.
- `AIWritingAuditor`: Quét các chỉ báo ngữ phong học theo chuẩn `humanizer`.
- `CitationAuditor`: Kết nối CrossRef Public REST API để kiểm tra thời gian thực.
- `TechnicalAuthenticityAuditor`: Đối chiếu symbol và formula với mã nguồn PROPCON.

### Bước 4: Xuất báo cáo kiểm toán có cấu trúc chuẩn
Xuất báo cáo theo cấu trúc 7 mục bắt buộc tại Mục 3 dưới đây.

### Bước 5: Đề xuất giải pháp và hướng dẫn chỉnh sửa
- Liệt kê các hành động ưu tiên: Critical, Major, Minor, Optional.
- Đề xuất câu từ, công thức hoặc cách trích dẫn thay thế cụ thể.
- **TUYỆT ĐỐI KHÔNG tự ý chỉnh sửa file bản thảo gốc** nếu chưa có chỉ đạo và phê duyệt từ người dùng.

---

## 3. CẤU TRÚC BÁO CÁO BẮT BUỘC (REPORT STRUCTURE)

Mỗi lần thực hiện kiểm toán, báo cáo xuất ra phải tuân thủ nghiêm ngặt 7 mục sau:

```markdown
# MANUSCRIPT INTEGRITY AUDIT

## 1. Executive Summary
- **Tệp được kiểm tra:** <Tên tệp>
- **Phạm vi kiểm tra:** <Toàn diện / Plagiarism / AI / Citations / Technical>
- **Các công cụ được sử dụng:** <Danh sách công cụ & module>
- **Các giới hạn kiểm tra:** <Giới hạn CSDL, chế độ online/offline...>

## 2. Plagiarism / Similarity Findings
| ID | Section | Đoạn cần kiểm tra | Nguồn đối chiếu | Risk | Recommendation |
| :--- | :--- | :--- | :--- | :--- | :--- |

*(Lưu ý: Bắt buộc ghi chú rõ đây là kết quả kiểm tra sơ bộ, không phải báo cáo chính thức Turnitin/iThenticate).*

## 3. AI-Writing Findings
| ID | Section | Đoạn đáng chú ý | Lý do | Confidence | Recommendation |
| :--- | :--- | :--- | :--- | :--- | :--- |

*(Lưu ý: Mức độ Confidence phản ánh độ khớp mẫu hình phong cách học, tuyệt đối không coi là xác suất xác định tác giả).*

## 4. Citation & Reference Findings
| ID | Citation/Reference | Vấn đề | Verification Status | Action |
| :--- | :--- | :--- | :--- | :--- |

## 5. Technical Authenticity Findings
| ID | Claim/Formula/Method | Evidence | Issue | Severity | Action |
| :--- | :--- | :--- | :--- | :--- | :--- |

## 6. Priority Action List
- **Critical:** Các vấn đề bắt buộc phải sửa trước khi submit.
- **Major:** Các vấn đề cần chỉnh sửa kỹ lưỡng.
- **Minor:** Các lỗi chính tả, định dạng nhẹ nhàng.
- **Optional:** Góp ý nâng cao văn phong khoa học.

## 7. Final Assessment
- **Trạng thái:** [Ready for further review | Requires revision | Requires substantial verification]
- **Nhận định tổng quan.**
```

---

## 4. QUY TẮC BẮT BUỘC & RÀO CẢN BẢO VỆ (SAFETY CONSTRAINTS)

1. **Không giả lập chỉ số phần trăm:** Tuyệt đối không tự bịa ra "Similarity: 12%" hay "AI Score: 3.5%" giống như báo cáo giả lập Turnitin hay GPTZero.
2. **Không tuyên bố tuyệt đối:** Tuyệt đối không dùng các cụm từ phản khoa học như *"100% human-written"* hoặc *"100% plagiarism-free"*.
3. **Bảo mật bản thảo:** Tuyệt đối không tự ý tải toàn bộ bản thảo lên bất kỳ dịch vụ web hoặc API thương mại bên ngoài nào khi chưa có sự đồng ý của tác giả.
4. **Không tự sửa bản thảo gốc:** Giữ nguyên vẹn tệp gốc; chỉ đưa ra khuyến nghị sửa đổi cụ thể trong báo cáo.
5. **Bảo toàn mã nguồn PROPCON:** Quá trình kiểm toán chỉ thực hiện đọc (read-only) đối với mã nguồn dự án, không làm thay đổi kiến trúc hoặc dữ liệu của PROPCON 2.5.
