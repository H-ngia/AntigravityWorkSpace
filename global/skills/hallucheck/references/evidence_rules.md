# QUY TẮC THU THẬP BẰNG CHỨNG & XỬ LÝ TRẠNG THÁI (EVIDENCE RULES)

---

## 1. QUY TẮC TÁCH BIỆT 3 TRẠNG THÁI CỦA NGUỒN TRÍCH DẪN

Khi kiểm toán một phát biểu (`CLM-xxx`) có dẫn nguồn (`REF-xxx`), hệ thống **tuyệt đối không được gộp chung** ba khái niệm sau:

| Câu hỏi kiểm chứng | Ý nghĩa | Hệ quả nếu FALSE |
| :--- | :--- | :--- |
| **1. Nguồn có thật không?** (`source_exists`) | Tài liệu có tồn tại thực sự trong hệ thống xuất bản hoặc kho lưu trữ hay không? | Nếu DOI 404 + không có bản ghi ở Crossref/OpenAlex/Semantic Scholar + tên tạp chí không tồn tại $\to$ `FABRICATED` (CRITICAL). |
| **2. Nguồn có liên quan không?** (`source_relevant`) | Chủ đề, đối tượng và phạm vi của nguồn có trùng với nội dung của claim không? | Nguồn tồn tại nhưng thuộc lĩnh vực hoàn toàn khác (ví dụ: trích dẫn bài báo y học cho công thức CFD) $\to$ `UNSUPPORTED` (HIGH). |
| **3. Nguồn có hỗ trợ claim không?** (`supports_claim`) | Dữ liệu, phương trình hoặc kết luận trong nguồn có thực sự khẳng định đúng nội dung claim viết không? | Nếu ngược lại $\to$ `CONTRADICTED`. Nếu đổi điều kiện $\to$ `MISREPRESENTED`. Nếu thiếu full-text $\to$ `UNVERIFIABLE`. |

---

## 2. CHUẨN BẰNG CHỨNG BẮT BUỘC (TRACEABLE EVIDENCE)

Mỗi kết luận kiểm toán phải đính kèm ít nhất một trong các bằng chứng cụ thể sau:
- **API Metadata Record:** Phản hồi chuẩn JSON từ Crossref (`api.crossref.org`), OpenAlex (`api.openalex.org`), Semantic Scholar hoặc DOI Handle (`doi.org/api/handles/`).
- **Quotation + Location:** Nguyên văn đoạn trích từ Abstract hoặc Full-text kèm vị trí chính xác (`Section`, `Page`, `Table`, `Figure`, `Equation`).
- **Mathematical Audit Trail:** Phép tính đại số/thứ nguyên kiểm tra lại (ví dụ: `η0_calc = J*KT/(2*pi*KQ) = 0.6366 != 0.8500 claimed`).
- **Repository File Path & Line:** Đường dẫn file mã nguồn hoặc báo cáo kỹ thuật nội bộ (kèm giá trị `SHA-256` nếu kiểm tra tệp).

### Cấm tuyệt đối các nhận định mơ hồ:
- ❌ **SAI:** *"AI có vẻ đã bịa ra con số này."*
- ✅ **ĐÚNG:** *"Không tìm thấy con số 12.4% trong Abstract của nguồn REF-002 (DOI: 10.xxxx); do chưa truy cập được PDF full-text trả phí của nhà xuất bản, con số này tạm xếp loại UNVERIFIABLE và yêu cầu tác giả đối chiếu trực tiếp tại Bảng kết quả của bài báo gốc."*

---

## 3. QUY ĐỊNH VỀ 7 TRẠNG THÁI KẾT LUẬN CHUẨN (CLAIM / REFERENCE STATUS)

Mỗi Claim và Reference phải được gán một trong đúng 7 nhãn sau:
1. **`VERIFIED`**: Đã kiểm tra qua nguồn đáng tin cậy (DOI/API/Full-text/Repository/Phép tính) và có bằng chứng trực tiếp hỗ trợ đầy đủ.
2. **`PARTIALLY_VERIFIED`**: Chỉ xác minh được một phần (ví dụ: tìm thấy bài báo gốc qua tiêu đề/tác giả nhưng thiếu năm/tạp chí; hoặc nguồn ủng hộ phương pháp chung nhưng không nêu con số chi tiết).
3. **`UNSUPPORTED`**: Chưa có bằng chứng hỗ trợ đủ, hoặc trích dẫn trỏ vào nguồn không liên quan đến nội dung đang bàn, hoặc claim nêu số liệu mà không dẫn nguồn hay dữ liệu gốc.
4. **`CONTRADICTED`**: Bằng chứng hiện có (từ nguồn trích dẫn, bảng biểu, phép tính toán học hoặc dữ liệu mã nguồn) mâu thuẫn trực tiếp với claim/metadata khai báo.
5. **`FABRICATED`**: Có bằng chứng rõ ràng xác nhận nguồn hoặc dữ liệu bị giả mạo (ví dụ: DOI trả về HTTP 404 trên cả `doi.org` lẫn `Crossref` đồng thời không tồn tại trên OpenAlex/Semantic Scholar; hoặc DOI trỏ tới bài báo thuộc lĩnh vực khác hoàn toàn).
6. **`UNVERIFIABLE`**: Không thể xác minh tại thời điểm kiểm tra do thiếu dữ liệu (ví dụ: tài liệu sau paywall không có full-text, báo cáo nội bộ chưa đính kèm, chế độ offline). **Không được đánh dấu `FABRICATED` hay `CONTRADICTED` chỉ vì thiếu quyền truy cập.**
7. **`NOT_APPLICABLE`**: Phát biểu mang tính chuyển đoạn, giả thuyết đề xuất mới hoặc cấu trúc không thuộc phạm vi kiểm chứng thực chứng.
