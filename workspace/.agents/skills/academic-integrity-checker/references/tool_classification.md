# BẢNG KHẢO SÁT VÀ PHÂN LOẠI CÔNG CỤ KIỂM TOÁN TÍNH TOÀN VẸN HỌC THUẬT (ACADEMIC INTEGRITY TOOLS CLASSIFICATION)

Bảng tổng hợp, phân loại và đánh giá khả năng tích hợp của các công cụ kiểm tra học thuật, chống đạo văn, phát hiện AI và thẩm định trích dẫn phục vụ bài báo khoa học kỹ thuật và hệ thống PROPCON.

---

## 1. BẢNG PHÂN LOẠI TỔNG HỢP

| Tên công cụ | Phân loại bản quyền | Chi phí & Tài khoản | Khả năng API | Giao diện Web | Chạy Local | Bảo mật dữ liệu Manuscript | Khả năng tích hợp Antigravity / Agent |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Turnitin Feedback Studio** | Thương mại (Enterprise) | Cần tài khoản tổ chức (Đại học/Viện) | Có API (chỉ Enterprise LMS) | Có (Web Portal) | Không | Nguy cơ lưu trữ vào CSDL toàn cầu nếu không tắt repository | Rất thấp (Cần credential cấp viện) |
| **iThenticate (v1/v2)** | Thương mại (Nhà xuất bản) | Mua tín chỉ hoặc hợp đồng tổ chức | Có REST API (trả phí) | Có (Web Portal) | Không | Không lưu vào CSDL chung (an toàn hơn Turnitin) | Trung bình (cần mua API key riêng) |
| **Copyleaks** | Thương mại (Freemium/SaaS) | Trả phí theo trang/từ sau bản dùng thử | Có REST API & SDK | Có (Web App) | Không | Gửi văn bản lên máy chủ đám mây của Copyleaks | Trung bình (cần đăng ký và API key) |
| **GPTZero** | Thương mại (Freemium/SaaS) | Giới hạn từ miễn phí, gói Pro/API trả phí | Có REST API (trả phí) | Có (Web App) | Không | Gửi văn bản lên máy chủ bên thứ ba | Trung bình (cần API key, độ tin cậy thấp với bài báo kỹ thuật) |
| **CrossRef Public REST API** | Mã nguồn mở / Mở toàn cầu | **Hoàn toàn Miễn phí** (Public pool) | **Có REST API mở** (Không cần Key) | Có (search.crossref.org) | Có (Gọi qua Python script) | **Tuyệt đối an toàn** (Chỉ gửi DOI/Title để đối chiếu, không gửi nội dung manuscript) | **Rất cao (Đã tích hợp trực tiếp 100%)** |
| **OpenAlex API** | Dữ liệu mở CC0 | **Hoàn toàn Miễn phí** | **Có REST API mở** | Có (openalex.org) | Có (Gọi qua Python script) | **Tuyệt đối an toàn** | **Rất cao (Đã hỗ trợ)** |
| **Semantic Scholar Graph API** | Nghiên cứu mở (AI2) | Miễn phí có rate limit | Có REST API (Free Key) | Có | Có (Gọi qua Python script) | **Tuyệt đối an toàn** | **Cao** |
| **arXiv API** | Dữ liệu mở Cornell | **Hoàn toàn Miễn phí** | Có REST/Atom API | Có (arxiv.org) | Có | **Tuyệt đối an toàn** | **Cao** |
| **Local Heuristic / Shingle Engine** | Nội bộ PROPCON | **Hoàn toàn Miễn phí** | Gọi trực tiếp qua Python | Không (CLI / Script) | **Chạy 100% Offline trên máy** | **Bảo mật tuyệt đối 100%**, dữ liệu không rời khỏi máy cục bộ | **Tối ưu nhất (Chạy trực tiếp trong Skill)** |
| **PROPCON Code-Repository Matcher** | Nội bộ PROPCON | **Hoàn toàn Miễn phí** | Tích hợp qua Python AST / Regex | Không (CLI / Script) | **Chạy 100% Offline trên máy** | **Bảo mật tuyệt đối 100%**, đối chiếu code và báo cáo nội bộ | **Độc quyền cho PROPCON (Tích hợp 100%)** |

---

## 2. PHÂN TÍCH CHI TIẾT CÁC CÔNG CỤ THƯƠNG MẠI

### 2.1. Turnitin & iThenticate
- **Bản chất:** Tiêu chuẩn công nghiệp của hầu hết các tạp chí ISI/Scopus (Elsevier, Springer Nature, IEEE, MDPI, Wiley) và các tạp chí khoa học công nghệ quốc gia tại Việt Nam.
- **Ràng buộc:** Turnitin/iThenticate không cung cấp API công cộng cho cá nhân. Việc kích hoạt bắt buộc phải thông qua giấy phép tổ chức (Institutional License) hoặc mua gói nộp bài của tạp chí.
- **Rủi ro bảo mật:** Khi nộp vào Turnitin mà không cấu hình chế độ "No Repository", bản thảo chưa công bố có thể bị lưu vào kho dữ liệu toàn cầu của Turnitin, dẫn đến nguy cơ tự trùng lặp 100% (Self-plagiarism trap) khi nộp chính thức vào tạp chí.
- **Quy chuẩn đối với Skill:** Hệ thống **tuyệt đối không giả lập** chỉ số similarity của Turnitin/iThenticate và **phải ghi rõ cảnh báo** rằng các kết quả kiểm tra sơ bộ cục bộ không thay thế cho chứng chỉ Turnitin/iThenticate chính thức từ ban biên tập tạp chí.

### 2.2. Copyleaks & GPTZero
- **Bản chất:** Dịch vụ quét trùng lặp và phát hiện văn phong AI dựa trên đám mây.
- **Ràng buộc:** Yêu cầu đăng ký tài khoản, thẻ tín dụng hoặc token trả phí cho các lượt quét dung lượng lớn.
- **Hạn chế kỹ thuật với văn bản khoa học:** Các mô hình phát hiện AI thương mại thường có tỷ lệ **dương tính giả (False Positive) rất cao** đối với các văn bản kỹ thuật viết bằng tiếng Anh của tác giả phi bản ngữ (non-native speakers) hoặc các đoạn mô tả toán học/phương pháp mẫu mực (chuẩn mực văn phong học thuật thường có tính lặp lại cú pháp cao).
- **Quy chuẩn đối với Skill:** Không tự ý gửi manuscript lên máy chủ Copyleaks/GPTZero khi chưa có chỉ đạo của người dùng. Sử dụng bộ phân tích cục bộ đa chiều dựa trên các chỉ dấu phong cách học (Stylometric heuristics) và Humanizer guidelines để đưa ra các cảnh báo cần cải thiện về mặt diễn đạt, thay vì đưa ra một tỷ lệ phần trăm tùy tiện.

---

## 3. LỰA CHỌN KIẾN TRÚC TỐI ƯU CHO PROPCON

Để đảm bảo tính khả thi thực tế, bảo vệ quyền sở hữu trí tuệ của bản thảo nghiên cứu, không phát sinh chi phí ngoài ý muốn và tích hợp hoàn hảo vào quy trình của Antigravity, kiến trúc Skill được thiết lập theo mô hình **Hybrid Local-First & Courteous Open-API**:

1. **Plagiarism / Similarity:**
   - Quét N-gram shingles và Jaccard Index đối chiếu với kho tư liệu nội bộ (`Document/`, các báo cáo kỹ thuật hiện có).
   - Tách biệt rõ: Trùng lặp trích dẫn đúng quy cách, Thuật ngữ kỹ thuật tiêu chuẩn (Standard technical phrases), Đoạn văn trùng lặp đáng nghi cần viết lại.
   - Khi cần mở rộng tìm kiếm trực tuyến, sử dụng công cụ tìm kiếm web (`search_web`) để đối chiếu câu/cụm từ cụ thể mà không tải toàn bộ file lên bên ngoài.

2. **AI-Writing Diagnostic:**
   - Bộ phân tích cục bộ đa tầng tích hợp quy chuẩn `humanizer` và danh mục dấu hiệu văn phong máy móc (staged openers, forced triads, not-X-but-Y, stock academic cliches, excessive dashes, semantic vagueness).
   - Đo lường phương sai độ dài câu (Sentence length variance) và tỷ lệ lặp từ vựng để phát hiện các đoạn văn thiếu nhịp điệu tự nhiên.

3. **Citation & Reference Verification:**
   - Kết nối trực tiếp với **CrossRef Public REST API** (hoàn toàn miễn phí, tiêu chuẩn vàng của ngành xuất bản học thuật thế giới).
   - Kiểm tra định dạng DOI, gửi truy vấn xác minh thời gian thực xem DOI có thật không, tiêu đề và tác giả đầu có khớp với mục Tài liệu tham khảo không.
   - Bắt lỗi triệt để hiện tượng AI hallucinated citations (trích dẫn giả mạo do mô hình ngôn ngữ tự bịa ra).

4. **Technical Authenticity (Cốt lõi cho PROPCON):**
   - Bộ đối chiếu trực tiếp giữa các công thức, thuật toán, thông số (BEMT, Wageningen, OpenCASCADE, ANSYS Fluent, PCHIP, Fillet, ...) với mã nguồn Python thực tế trong repository (`bemt/`, `geometry/`, `cad/`, `mesh/`, `config/`).
   - Ngăn chặn mọi tuyên bố sai lệch về hiệu năng hoặc công thức không ăn khớp với mã nguồn.
