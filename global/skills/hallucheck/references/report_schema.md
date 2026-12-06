# ĐẶC TẢ CẤU TRÚC BÁO CÁO VÀ JSON SCHEMA (`/hallucheck`)

Báo cáo kiểm toán sinh ra bởi `/hallucheck` phải đồng thời đáp ứng:
1. **Tính đọc được bằng máy (Machine-Readable JSON):** Tuân thủ tuyệt đối [`schemas/audit_report.schema.json`](../schemas/audit_report.schema.json) (`schema_version = "1.0.0"`).
2. **Tính đọc hiểu và kiểm chứng độc lập cho con người (Markdown / HTML / DOCX):** Gồm đầy đủ **13 mục chuẩn** theo đúng thứ tự quy định tại STEP 9.

---

## CẤU TRÚC 13 MỤC BÁO CÁO MARKDOWN CHUẨN

1. **Executive Summary:** Tóm tắt tổng số claims, references, citations, phân bố theo status/severity và kết luận trạng thái tổng thể.
2. **Scope:** Đối tượng kiểm tra, loại tài liệu, chế độ kiểm toán, trạng thái kết nối API, danh sách tệp đối chứng cục bộ và mã băm `SHA-256`.
3. **Audit Methodology:** Mô tả ngắn gọn quy trình STEP 0 → STEP 9 và các API/công cụ thực sự đã chạy.
4. **Reference Verification:** Bảng kiểm tra tồn tại 5 tầng cho từng `REF-xxx` (DOI, Title, Authors, Year, Journal, Tier đạt được, Trạng thái).
5. **Citation Integrity:** Bảng kiểm tra ngữ cảnh trích dẫn cho từng cặp `(CIT-xxx, CLM-xxx, REF-xxx)`, phân tách 3 cột: *Nguồn có thật?* | *Nguồn liên quan?* | *Hỗ trợ claim?* và trạng thái ngữ cảnh (`FULLY_SUPPORTED`, `PARTIALLY_SUPPORTED`, `MISREPRESENTED`, `CONTRADICTED`, `UNSUPPORTED`, `UNVERIFIABLE`).
6. **Hallucination Findings:** Các phát hiện về bịa đặt thông tin, suy diễn nhân quả, phóng đại, gán nhầm tác giả hoặc nhầm mô phỏng với thực nghiệm.
7. **Equation and Numerical Findings:** Bảng kiểm tra công thức, thứ nguyên, ký hiệu, nhất quán số học và ranh giới CFD Verification vs. Validation.
8. **Evidence Table:** Bảng tổng hợp toàn bộ bằng chứng truy vết (`Finding ID`, `Vị trí`, `Trích đoạn gốc`, `Vấn đề`, `Severity`, `Evidence`, `Nguồn kiểm tra`, `Phương pháp`, `Confidence`, `Đề xuất sửa`, `Status`).
9. **Severity Assessment:** Thống kê số lượng lỗi theo `CRITICAL`, `HIGH`, `MEDIUM`, `LOW`, `INFO`.
10. **Recommended Corrections:** Danh sách các bước chỉnh sửa ưu tiên theo mức độ nghiêm trọng (tuyệt đối không tự sửa file gốc khi chưa được yêu cầu).
11. **Unverified Claims:** Liệt kê riêng toàn bộ `CLM-xxx` chưa thể xác minh kèm nguyên nhân cụ thể (ví dụ: thiếu full-text PDF sau paywall, chế độ offline).
12. **Limitations:** Minh bạch toàn bộ giới hạn về quyền truy cập API, bản quyền full-text và độ phủ của quy tắc heuristic.
13. **Final Audit Status:** Trạng thái kết luận chính thức (`PASS_VERIFIED`, `PASS_WITH_RESERVATIONS`, `REQUIRES_VERIFICATION`, `REQUIRES_MAJOR_CORRECTION`, hoặc `CRITICAL_INTEGRITY_FAILURE`) kèm cảnh báo rằng không có công cụ nào bảo đảm văn bản hoàn toàn không còn hallucination.
