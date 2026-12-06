# MA TRẬN PHÂN LOẠI MỨC ĐỘ NGHIÊM TRỌNG (SEVERITY MATRIX)

Mức độ nghiêm trọng (**Severity**) được xác định dựa trên **tác động thực tế đến độ tin cậy khoa học** của tài liệu, không dựa vào số lượng lỗi đếm được.

| Severity | Tiêu chí phân loại | Ví dụ điển hình | Hành động yêu cầu |
| :--- | :--- | :--- | :--- |
| **`CRITICAL`** | Lỗi làm sụp đổ độ tin cậy học thuật hoặc thay đổi kết luận nghiên cứu. | - Reference giả mạo hoàn toàn (DOI 404 + không tồn tại trên CSDL học thuật).<br>- DOI trỏ tới bài báo khác hoàn toàn (`DOI_POINTS_TO_DIFFERENT_PAPER`).<br>- Công thức vật lý sai thứ nguyên hoặc sai hệ số cốt lõi ($K_T, K_Q, \eta_0$).<br>- Số liệu mâu thuẫn trực tiếp với phép tính trong bài hoặc bịa kết quả thực nghiệm.<br>- Trích dẫn mâu thuẫn trực tiếp (`CONTRADICTED`) với nguồn gốc. | Bắt buộc sửa chữa hoặc loại bỏ ngay trước khi phát hành/nộp bài. |
| **`HIGH`** | Sai lệch nghiêm trọng về trích dẫn, gán ghép tác giả hoặc diễn giải sai nguồn. | - Title đúng nhưng Author khai báo sai hoàn toàn (`AUTHOR_MISMATCH`).<br>- Diễn giải sai điều kiện thí nghiệm của nguồn (`MISREPRESENTED`: biến mô phỏng CFD thành đo bể thử).<br>- Nguồn trích dẫn có thật nhưng không liên quan đến claim (`UNSUPPORTED`).<br>- Trích dẫn mồ côi trong bài nhưng không có trong References (`orphan_citation`).<br>- Nhầm CFD Residual hội tụ thấp là đã Validation đúng vật lý. | Cần kiểm tra lại tài liệu gốc và hiệu chỉnh nghiêm ngặt. |
| **`MEDIUM`** | Thiếu bằng chứng hỗ trợ, sai lệch metadata thứ cấp hoặc phóng đại kết luận. | - Sai năm xuất bản ($\ge 2$ năm) hoặc sai tên tạp chí (`YEAR_MISMATCH`, `JOURNAL_MISMATCH`).<br>- Claim định lượng cụ thể nhưng thiếu nguồn dẫn chứng.<br>- Kết luận khái quát hóa vượt quá phạm vi mẫu thử (`overgeneralization`).<br>- Suy diễn nhân quả từ tương quan thiếu bằng chứng. | Bổ sung dẫn chứng, thu hẹp phạm vi kết luận hoặc sửa metadata. |
| **`LOW`** | Lỗi hình thức, thiếu thông tin thư mục phụ trợ nhưng không làm sai bản chất. | - Tài liệu trong References nhưng không được trích dẫn trong bài (`uncited_reference`).<br>- Reference thiếu trường số tập/trang hoặc thiếu DOI nhưng đã tìm thấy trên Crossref/OpenAlex.<br>- Trùng lặp reference trong danh mục.<br>- Thiếu định nghĩa ký hiệu phụ trong phương trình chuẩn. | Chuẩn hóa lại định dạng theo quy chuẩn tạp chí. |
| **`INFO`** | Nội dung chưa thể kiểm chứng do giới hạn dữ liệu/quyền truy cập hoặc lưu ý tham khảo. | - Nguồn đã xác nhận tồn tại qua metadata nhưng thiếu full-text PDF để kiểm tra con số ở trang cụ thể (`UNVERIFIABLE`).<br>- Chạy ở chế độ offline nên chưa truy vấn Crossref/OpenAlex. | Người dùng tự đối chiếu bản PDF gốc hoặc cung cấp tài liệu nguồn để kiểm tra sâu hơn. |

---

## QUY TẮC XÁC ĐỊNH `final_audit_status`

1. **`CRITICAL_INTEGRITY_FAILURE`**: Tồn tại $\ge 1$ lỗi mức `CRITICAL` (ví dụ: reference/DOI giả, công thức sai cốt lõi, số liệu mâu thuẫn toán học hoặc bị bịa đặt).
2. **`REQUIRES_MAJOR_CORRECTION`**: Không có lỗi `CRITICAL`, nhưng tồn tại $\ge 1$ lỗi mức `HIGH` (ví dụ: trích dẫn mồ côi, sai tác giả, diễn giải sai nguồn, gộp Verification với Validation).
3. **`REQUIRES_VERIFICATION`**: Không có `CRITICAL`/`HIGH`, nhưng tồn tại nhiều claim `UNVERIFIABLE` cần người dùng cung cấp nguồn/dữ liệu gốc, hoặc có lỗi `MEDIUM`.
4. **`PASS_WITH_RESERVATIONS`**: Toàn bộ các nguồn chính và công thức đã được xác minh, chỉ còn một số lỗi nhỏ mức `LOW`/`INFO` (format citation, thiếu page number, uncited reference).
5. **`PASS_VERIFIED`**: Toàn bộ claims, references, citations và equations nằm trong phạm vi kiểm tra đều đạt `VERIFIED` hoặc `NOT_APPLICABLE`, không còn lỗi từ `LOW` đến `CRITICAL`. *(Lưu ý: vẫn tuân thủ Nguyên tắc 15 — tuyệt đối không tuyên bố "100% không có hallucination").*
