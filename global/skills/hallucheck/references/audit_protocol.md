# QUY TRÌNH KIỂM TOÁN 9 BƯỚC CỦA `/hallucheck` (STEP 0 → STEP 9)

Tài liệu này quy định quy trình kiểm toán chi tiết để phát hiện hiện tượng AI bịa đặt thông tin (*AI Hallucination*), sai lệch trích dẫn (*Reference Mismatch*), diễn giải sai nội dung nguồn (*Citation Misrepresentation*), và lỗi toán học/kỹ thuật (*Equation & Numerical Inconsistency*).

---

## STEP 0 — XÁC ĐỊNH PHẠM VI (SCOPE DEFINITION)
Trước khi kiểm toán, xác định rõ 7 yếu tố:
1. **Nội dung cần kiểm tra:** Tệp văn bản (`.pdf`, `.docx`, `.md`, `.bib`, `.tex`), đoạn văn hoặc prompt nghiên cứu.
2. **Loại tài liệu:** Bài báo khoa học, luận văn, báo cáo CFD/BEMT, thư mục tài liệu tham khảo, hay prompt nghiên cứu.
3. **Mục đích kiểm toán:** Kiểm tra toàn diện trước khi nộp (*pre-submission*), kiểm tra DOI, kiểm tra ngữ cảnh trích dẫn, hay kiểm toán phương trình/số liệu.
4. **Phạm vi kiểm tra:** Toàn bộ tài liệu hay chỉ một Section/Reference/Equation cụ thể. Mặc định kiểm tra toàn bộ nếu người dùng không giới hạn.
5. **Nguồn tài liệu gốc đang có:** Tệp tham chiếu cục bộ trong `Document/`, repository mã nguồn PROPCON, tệp PDF nguồn nếu có.
6. **Khả năng truy cập Internet / API:** Kiểm tra khả năng gọi Crossref API, OpenAlex API, Semantic Scholar API, `doi.org/api/handles/`.
7. **Tính toàn vẹn tệp:** Tính mã băm `SHA-256` cho tệp đầu vào để đảm bảo khả năng truy vết.

---

## STEP 1 — PHÂN RÃ NỘI DUNG (CONTENT DECOMPOSITION)
Tách văn bản thành các đơn vị kiểm tra nguyên tử với mã định danh duy nhất `CLM-001`, `CLM-002`, ... thuộc đúng 16 phân loại:
1. `factual` — Khẳng định sự kiện thực tế.
2. `scientific` — Khẳng định nguyên lý khoa học.
3. `engineering` — Khẳng định kỹ thuật/thiết kế.
4. `numerical` — Phát biểu chứa con số định lượng, phần trăm, dung sai.
5. `equation` — Biểu thức phương trình toán học hoặc vật lý.
6. `mathematical_derivation` — Biến đổi hoặc suy diễn toán học.
7. `experimental_result` — Số liệu hoặc kết quả đo đạc thực nghiệm (bể thử, hầm gió).
8. `cfd_simulation_result` — Kết quả mô phỏng số (RANS, SST $k$-$\omega$, lưới, $y^+$, residual).
9. `comparative` — So sánh hơn/kém giữa các phương pháp hoặc công trình.
10. `literature_review` — Tổng quan hoặc tóm tắt công trình trước.
11. `historical` — Mốc lịch sử, nguồn gốc phương pháp.
12. `definition` — Định nghĩa khái niệm, biến số.
13. `methodological` — Mô tả quy trình, thuật toán, điều kiện biên.
14. `conclusion` — Kết luận rút ra từ kết quả.
15. `recommendation` — Kiến nghị, hướng phát triển.
16. `other` — Phát biểu khác.

> **Quy tắc bắt buộc:** Tuyệt đối không đánh giá gộp cả đoạn văn; mọi phát hiện phải gắn liền với ít nhất một `CLM-xxx` hoặc `REF-xxx` cụ thể.

---

## STEP 2 — TRÍCH XUẤT TRÍCH DẪN & TÀI LIỆU THAM KHẢO (REFERENCE EXTRACTION)
Trích xuất đầy đủ:
- Tất cả in-text citations (`[1]`, `[1-3]`, `(Author, Year)`, `Author (Year)`).
- Toàn bộ mục Bibliography/References hoặc tệp `.bib`: DOI, URL, Authors, Title, Journal/Conference, Year, Volume, Issue, Pages.
Kiểm tra chéo:
- Trích dẫn trong thân bài không có mục tương ứng trong References (`orphan_citation`).
- Tài liệu trong References không được gọi trong bài (`uncited_reference`).
- Tài liệu tham khảo bị trùng lặp (`duplicate_reference`).
- Tài liệu thiếu trường thông tin tối thiểu (`incomplete_metadata`).

---

## STEP 3 — XÁC MINH TỒN TẠI TÀI LIỆU QUA 5 TẦNG (REFERENCE EXISTENCE VERIFICATION)
1. **Tier 1 (DOI Resolution):** Kiểm tra cú pháp chuẩn ISO 26324 và truy vấn `https://doi.org/api/handles/{doi}`.
2. **Tier 2 (Metadata Verification):** Truy vấn Crossref API & OpenAlex API; so sánh từng trường: *Title*, *Authors*, *Publication Year*, *Journal*, *Publisher*, *Volume/Issue*, *Pages*.
3. **Tier 3 (Publisher Verification):** Kiểm tra URL đích phân giải từ DOI trỏ tới trang nhà xuất bản/tạp chí.
4. **Tier 4 (Scholarly Database Search):** Với tài liệu không có DOI hoặc nghi vấn, tìm kiếm theo *Title + Author* trên Crossref Query, OpenAlex Search và Semantic Scholar Graph API.
5. **Tier 5 (Full-text / Abstract Verification):** Trích xuất Abstract từ OpenAlex/Semantic Scholar hoặc đọc Full-text từ tệp cục bộ (PDF/DOCX/MD) để xác minh nội dung thực tế.

> **Quy tắc bắt buộc:** Không bao giờ coi việc tìm thấy DOI (Tier 1) là đủ để kết luận tài liệu chính xác (phải vượt qua Tier 2 so sánh từng trường metadata và Tier 5 nếu kiểm tra ngữ cảnh).

---

## STEP 4 — XÁC MINH NGỮ CẢNH TRÍCH DẪN (CITATION CONTEXT VERIFICATION)
Với mỗi cặp `(CLM-xxx, Citation -> REF-xxx)`, kiểm tra tách biệt 3 trạng thái độc lập:
1. `source_exists`: Nguồn có tồn tại thật không? (`True` / `False` / `Unknown`)
2. `source_relevant`: Nguồn có liên quan đến chủ đề của claim không? (`True` / `False` / `Unknown`)
3. `supports_claim`: Nội dung nguồn có thực sự chứng minh được claim và con số cụ thể không? (`True` / `Partially` / `False` / `Contradicts` / `Unknown`)

Phân loại chính xác vào 1 trong 6 trạng thái ngữ cảnh:
- `FULLY_SUPPORTED`
- `PARTIALLY_SUPPORTED`
- `MISREPRESENTED`
- `CONTRADICTED`
- `UNSUPPORTED`
- `UNVERIFIABLE`

---

## STEP 5 — PHÁT HIỆN AI HALLUCINATION
Quét từng claim để bắt các dạng bịa đặt thường gặp của AI:
1. Thông tin/số liệu không có nguồn hoặc dữ liệu gốc.
2. Thông tin không thể xác minh khi không có nguồn.
3. Gán nhầm tác giả hoặc nhầm lẫn công trình (`author_misattribution`).
4. Số liệu không tồn tại trong nguồn trích dẫn.
5. Công thức toán không có cơ sở lý thuyết hoặc bị biến đổi sai.
6. Định nghĩa kỹ thuật sai.
7. Diễn giải sai kết quả nghiên cứu gốc (`misrepresentation`).
8. Kết luận mạnh hơn bằng chứng (`overgeneralization`).
9. AI tự tạo quan hệ nhân quả từ tương quan (`correlation_as_causation`).
10. Con số chính xác giả tạo (*spurious precision*).
11. Trộn lẫn kết quả từ nhiều nguồn khác nhau vào một trích dẫn.
12. Nhầm giả định (*assumption*) với kết quả thực nghiệm.
13. Nhầm kết quả mô phỏng số (CFD/BEMT) với kết quả thực nghiệm (EFD).

---

## STEP 6 — KIỂM TOÁN PHƯƠNG TRÌNH & SỐ LIỆU KỸ THUẬT (EQUATION & NUMERICAL AUDIT)
- Kiểm tra tính nhất quán thứ nguyên (*dimensional consistency*), ký hiệu, định nghĩa biến, điều kiện biên và phạm vi áp dụng.
- Kiểm tra nhất quán số học (*numerical consistency*) giữa các đại lượng trong văn bản/bảng (ví dụ: kiểm tra $\eta_0 = \frac{J}{2\pi} \frac{K_T}{K_Q}$ so với $J, K_T, K_Q$ được báo cáo).
- Phân biệt rõ **CFD Verification** (hội tụ lưới, residual $10^{-5}$, GCI) với **CFD Validation** (đối chứng sai số với thực nghiệm bể thử/hầm gió). Tuyệt đối không đồng nhất residual thấp là kết quả đúng vật lý.

---

## STEP 7, 8 & 9 — BẰNG CHỨNG, MỨC ĐỘ NGHIÊM TRỌNG & BÁO CÁO
- Mọi kết luận phải gắn kèm bằng chứng truy vết được (DOI, API response, đoạn trích nguồn, phép tính kiểm chứng, đường dẫn file, trang/bảng).
- Phân loại mức độ nghiêm trọng theo ảnh hưởng học thuật (`CRITICAL`, `HIGH`, `MEDIUM`, `LOW`, `INFO`).
- Xuất báo cáo đa định dạng: JSON (hợp lệ theo `audit_report.schema.json`), Markdown (đủ 13 mục), HTML, và DOCX (khi yêu cầu).

---

## 15 NGUYÊN TẮC BẮT BUỘC CỦA `/hallucheck`
1. Không tự tạo DOI, URL, reference hoặc evidence.
2. Không coi search engine snippet là bằng chứng đầy đủ.
3. Không coi metadata matching là citation validation.
4. Không coi một nguồn có thật là nguồn hỗ trợ claim.
5. Không đánh dấu nội dung là false chỉ vì không tìm thấy nguồn.
6. Phân biệt rạch ròi `CONTRADICTED`/`FABRICATED`, `UNSUPPORTED` và `UNVERIFIABLE`.
7. Không sử dụng AI confidence như bằng chứng.
8. Không bịa page number, section, table hoặc quotation.
9. Không trích dẫn nguồn chưa thực sự kiểm tra.
10. Không che giấu giới hạn truy cập (ví dụ: không truy cập được full-text bài báo trả phí).
11. Không thay đổi nội dung gốc khi chưa được yêu cầu.
12. Giữ lại đầy đủ evidence để người dùng kiểm tra độc lập.
13. Nếu nguồn mâu thuẫn, trình bày cả hai phía.
14. Nếu không đủ bằng chứng, kết luận `UNVERIFIABLE` (hoặc trạng thái `UNKNOWN` trong trường con).
15. Không bao giờ tuyên bố bản thảo đã "100% không có hallucination".
