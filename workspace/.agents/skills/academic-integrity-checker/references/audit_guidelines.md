# QUY CHUẨN KIỂM TOÁN TÍNH TOÀN VẸN HỌC THUẬT BẢN THẢO (ACADEMIC MANUSCRIPT INTEGRITY AUDIT GUIDELINES)

Tài liệu này định nghĩa hệ thống phân loại, mức độ rủi ro, tiêu chuẩn đánh giá và quy tắc kiểm toán áp dụng cho các bài báo khoa học kỹ thuật, đặc biệt là các công trình ứng dụng hệ thống PROPCON chuẩn bị gửi tới các tạp chí khoa học chuyên ngành.

---

## 1. PHÂN LOẠI VÀ QUY CHUẨN SIMILARITY / PLAGIARISM

### 1.1. Bốn nhóm trùng lặp nội dung
1. **Trùng lặp có trích dẫn hợp lệ (Legitimate Cited Overlap):**
   - Đoạn trích dẫn nguyên văn được đặt trong dấu ngoặc kép hoặc khối trích dẫn thụt dòng và có dẫn nguồn rõ ràng (`[1]`, `Author (Year)`).
   - *Đánh giá:* Risk = Low / Compliant. Không yêu cầu sửa đổi nếu độ dài trích dẫn hợp lý.
2. **Thuật ngữ & diễn đạt kỹ thuật tiêu chuẩn (Standard Technical Nomenclature / Boilerplate):**
   - Các định nghĩa toán học, tên gọi thiết bị, thông số chuẩn (ví dụ: "Reynolds-averaged Navier-Stokes equations", "Blade Element Momentum Theory", "grid convergence index", "NACA 66-012 profile").
   - *Đánh giá:* Risk = Low. Thuộc về thuật ngữ chuyên ngành bắt buộc, không tính vào đạo văn.
3. **Trùng lặp đáng nghi (Suspicious Verbatim / Mosaic Plagiarism):**
   - Đoạn văn giống y hệt hoặc đảo câu, thay thế một vài từ đồng nghĩa từ công trình khác mà không có trích dẫn, hoặc có trích dẫn nhưng copy nguyên văn cấu trúc câu mà không để ngoặc kép.
   - *Đánh giá:* Risk = High / Critical. Bắt buộc viết lại bằng ngôn ngữ và tư duy độc lập của tác giả.
4. **Tự trùng lặp cần xem xét (Self-Plagiarism / Text Reuse):**
   - Tái sử dụng các đoạn mô tả phương pháp, dữ liệu thực nghiệm hoặc kết quả từ luận văn, báo cáo kỹ thuật trước đó của chính nhóm tác giả mà chưa xin phép nhà xuất bản cũ hoặc chưa công khai nguồn gốc.
   - *Đánh giá:* Risk = Medium / Major. Cần trích dẫn rõ công trình gốc của chính mình hoặc diễn đạt lại.

---

## 2. CHẨN ĐOÁN VĂN PHONG MÁY MÓC (AI-WRITING DIAGNOSTIC)

### 2.1. Bản chất và giới hạn của việc phát hiện AI
- Không có bất kỳ công cụ hoặc thuật toán nào trên thế giới có thể khẳng định chính xác 100% một đoạn văn do con người hay AI viết.
- Mục tiêu của khâu này là **chỉ ra các mẫu diễn đạt yếu, máy móc, thiếu tính khoa học và mang đặc trưng của văn phong AI** để giúp tác giả nâng cao chất lượng bài viết, tránh việc bị ban biên tập hoặc phản biện (reviewer) nghi ngờ và đánh trượt bản thảo.

### 2.2. Danh mục các dấu hiệu văn phong máy móc cần phát hiện
1. **Cấu trúc đối lập sáo rỗng (Not X but Y):**
   - Ví dụ: "It is not merely a tool, but rather a revolutionary paradigm..."
   - *Khắc phục:* Bỏ vế phủ định rỗng, đi thẳng vào bản chất kỹ thuật: "The framework provides..."
2. **Câu chốt một dòng nhắc lại ý (One-line closers):**
   - Các câu kết thúc đoạn chỉ tóm tắt lại điều vừa nói mà không bổ sung thông tin mới: "In doing so, it ensures optimal results."
   - *Khắc phục:* Xóa bỏ hoặc thay bằng số liệu định lượng cụ thể.
3. **Mở đầu mang tính dàn dựng (Staged openers):**
   - "In the ever-evolving landscape of naval hydrodynamics...", "It is widely acknowledged that..."
   - *Khắc phục:* Đi thẳng vào vấn đề kỹ thuật và số liệu thực tế.
4. **Bộ ba cưỡng ép (Forced triads):**
   - Thói quen liệt kê luôn đủ 3 tính từ/danh từ: "ensuring accuracy, reliability, and robustness".
   - *Khắc phục:* Chỉ giữ lại những thuộc tính thực sự có bằng chứng kiểm nghiệm.
5. **Cụm từ sáo rỗng đặc trưng của AI (AI buzzwords & filler):**
   - "pivotal role", "delve into", "a testament to", "crucial aspect", "harnessing the power", "cutting-edge framework", "comprehensive ecosystem".
   - *Khắc phục:* Thay bằng thuật ngữ kỹ thuật chính xác: "governing equation", "convergence criteria", "solver runtime".
6. **Tuyên bố định tính thiếu số liệu đo đạc (Ungrounded superlative claims):**
   - "achieves unprecedented efficiency and remarkable precision" mà không nêu sai số $\Delta\%$ hay thời gian chạy $t$ cụ thể.
   - *Khắc phục:* Bắt buộc bổ sung số liệu thực nghiệm hoặc kết quả benchmark.

---

## 3. THẨM ĐỊNH TRÍCH DẪN VÀ TÀI LIỆU THAM KHẢO (CITATION INTEGRITY)

### 3.1. Các lỗi nghiêm trọng cần phát hiện
1. **Trích dẫn mồ côi (Orphan Citation):**
   - Trong thân bài có ghi `[5]` hoặc `(Nguyen, 2023)`, nhưng trong mục `References` không có tài liệu số `[5]` hoặc tác giả tương ứng.
2. **Tài liệu tham khảo treo (Dangling Reference):**
   - Liệt kê tài liệu trong mục `References` nhưng xuyên suốt bài viết không hề có một vị trí nào dẫn chiếu tới tài liệu này.
3. **DOI giả mạo hoặc lỗi thời (Fabricated / Broken DOI):**
   - DOI được tạo ra bởi mô hình ngôn ngữ lớn (LLM hallucination) nhưng không tồn tại trên hệ thống CrossRef/DOI.org (lỗi 404).
4. **Sai lệch thông tin thư mục (Bibliographic Mismatch):**
   - DOI trỏ tới bài báo của tác giả A (ví dụ: về y học), nhưng trong bản thảo lại ghi tên tác giả B (về cơ học chất lỏng).

---

## 4. THẨM ĐỊNH TÍNH XÁC THỰC KỸ THUẬT (TECHNICAL AUTHENTICITY AUDIT)

Đây là chức năng quan trọng nhất dành cho các bản thảo liên quan tới hệ thống **PROPCON 2.5**.

### 4.1. Tiêu chí đối chiếu mã nguồn và mô hình thực tế
1. **Thuật toán và Module:**
   - Khi bài báo tuyên bố "hệ thống sử dụng bộ giải `RPMPerformanceEstimator` kết hợp hiệu chỉnh lực cản ma sát trụ theo công thức ITTC-1957", kiểm tra xem hàm `_compute_hub_friction_torque()` trong `bemt/performance_estimator.py` có thực sự hiện diện và hoạt động không.
2. **Công thức toán học:**
   - Đối chiếu công thức trong bài báo với code: Ví dụ hệ số tổn thất mút cánh Prandtl $F = \frac{2}{\pi} \arccos\left(\exp(-f)\right)$, kiểm tra xem code có dùng đúng dạng lượng giác và thứ nguyên radian/độ không.
3. **Tính nhất quán của thông số đầu vào/đầu ra:**
   - Đối chiếu các giá trị hình học: Đường kính $D = 600\text{ mm}$, đường kính củ $D_{\text{hub}} = 90\text{ mm}$, tải lực đẩy thiết kế $T = 1075\text{ N}$ ở $V_\infty = 1.0\text{ m/s}, 300\text{ RPM}$. Bất kỳ sự mâu thuẫn nào giữa bảng tóm tắt và đồ thị đều bị đánh dấu là lỗi nghiêm trọng.
4. **Bằng chứng thực nghiệm và Giới hạn dữ liệu:**
   - Không cho phép các kết luận khái quát hóa quá đà nếu dữ liệu chỉ mới chạy trên 3-5 trường hợp kiểm thử (ví dụ: chỉ thử nghiệm cánh 3 lá $B=3$ nhưng lại tuyên bố "đã chứng minh tối ưu cho mọi loại chân vịt từ 2 đến 7 lá").

---

## 5. THANG ĐO MỨC ĐỘ VÀ ĐÁNH GIÁ CUỐI CÙNG

### 5.1. Phân loại mức độ hành động (Priority Action)
- **Critical:** Lỗi đạo văn nguyên văn, trích dẫn giả mạo (hallucinated DOI), công thức sai lệch làm thay đổi kết quả tính toán, tuyên bố gian lận về tính năng kỹ thuật. $\to$ **Bắt buộc xử lý ngay lập tức trước khi nộp.**
- **Major:** Trích dẫn mồ côi, tài liệu tham khảo treo, các đoạn văn mang phong cách AI quá đậm nét làm mờ nhạt nội dung chuyên môn, thiếu số liệu định lượng cho các kết luận quan trọng. $\to$ **Cần chỉnh sửa kỹ lưỡng.**
- **Minor:** Diễn đạt lặp từ, thiếu dấu chấm câu trong bảng tham khảo, lỗi định dạng đơn vị đo. $\to$ **Hiệu đính nhẹ nhàng.**
- **Optional:** Góp ý nâng cao phong cách câu từ, thêm hình ảnh minh họa.

### 5.2. Đánh giá cuối cùng (Final Assessment)
- **Ready for further review:** Bản thảo đạt độ tin cậy cao, không có lỗi Critical/Major, trích dẫn chuẩn xác, số liệu kỹ thuật khớp với repository.
- **Requires revision:** Bản thảo cần sửa chữa các mục Major hoặc một vài điểm kỹ thuật trước khi nộp.
- **Requires substantial verification:** Bản thảo có nhiều lỗi Critical, trích dẫn không xác minh được, hoặc các tuyên bố kỹ thuật mâu thuẫn trực tiếp với mã nguồn và dữ liệu thực tế.
