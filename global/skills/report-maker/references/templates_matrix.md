# Khung Cấu trúc Chi tiết 12 Mẫu Báo cáo (`/report-maker`)

---

## Nhóm 1: 6 Mẫu Cốt lõi PROPCON (A–F)

### Mẫu A — Nghiên cứu Thuật toán & Đối chứng Benchmark (`Document/AlgorithmResearch/`)
1. **Tóm tắt điều hành (Executive Summary)** — Mục tiêu, phương pháp chính, kết luận đạt/chưa đạt.
2. **Cơ sở Lý thuyết & Mô hình Toán học** — Phương trình chủ đạo (LaTeX), giả thiết vật lý, điều kiện biên.
3. **Kiến trúc Triển khai** — Vị trí module/hàm, luồng dữ liệu, độ phức tạp/tốc độ thực thi.
4. **Kết quả Đối chứng & Bảng % Sai số** — Bảng số liệu đối chứng với chuẩn tham chiếu, ngưỡng đạt (`< 3.0%`), biểu đồ trực quan.
5. **Phân tích Sai lệch, Rủi ro & Hướng Nâng cấp** — Nguyên nhân sai lệch, giới hạn hiện tại, kế hoạch cải tiến.

### Mẫu B — Phân tích Lỗi & Khắc phục Sự cố (`Document/ErrorAnalysis/`)
1. **Hiện tượng & Tác động (Problem Statement)** — Mô tả lỗi quan sát được, ảnh chụp/log lỗi, phạm vi ảnh hưởng.
2. **Nguyên nhân Gốc rễ (Root Cause Analysis)** — Truy vết chính xác tệp, dòng code, cơ chế toán học/hình học gây lỗi.
3. **Phương án Khắc phục** — Giải pháp ít xâm lấn nhất, bảng thay đổi (Trước/Sau) bảo toàn kiến trúc.
4. **Kết quả Kiểm chứng Trước/Sau** — Bảng so sánh định lượng, ảnh Vedo/biểu đồ chứng minh lỗi đã được giải quyết.
5. **Rủi ro Còn lại & Khuyến nghị Phòng ngừa** — Kiểm thử hồi quy đã chạy, điểm cần theo dõi thêm.

### Mẫu C — Thiết kế Kiến trúc & Quy hoạch Hệ thống (`Document/ArchitectureDesign/`)
1. **Bối cảnh & Mục tiêu Kiến trúc** — Bài toán thiết kế, nguyên tắc bảo toàn (`AGENTS.md`).
2. **Sơ đồ Khối & Luồng Dữ liệu** — Sơ đồ kiến trúc (Mermaid/SVG/PNG), ranh giới module.
3. **Đặc tả Module & API / Data Contract** — Chữ ký hàm, định dạng JSON/Schema, cơ chế lưu trữ/cache.
4. **Đánh đổi Kỹ thuật & Phân tích Tương thích** — Lợi ích/chi phí, ảnh hưởng tới các module hiện hữu.
5. **Lộ trình Triển khai & Kiểm thử** — Các giai đoạn thực hiện và tiêu chí nghiệm thu.

### Mẫu D — Kỹ thuật Cơ khí, Thủy động lực học & CFD (`Document/MechanicalReports/`)
1. **Thông số Thiết kế Đầu vào** — Đường kính $D$, số cánh $B$, $V_\infty$, RPM, lực đẩy mục tiêu $T$, mật độ nước biển $\rho$.
2. **Đặc trưng Hình học & Thủy động lực** — Phân bố Pitch ($P/D$), Chord ($c/D$), Skew, Rake, hệ số $K_T, K_Q, \eta_0$, kiểm tra cavitation.
3. **Kết quả Trực quan 3D (Vedo) & Đồ thị Phân bố** — Ảnh 4 góc nhìn 3D, đồ thị phân bố dọc bán kính $r/R$.
4. **Đánh giá Kỹ thuật & Khuyến nghị Chế tạo/CFD** — Độ mượt mép cánh, chất lượng bề mặt CAD/STEP/lưới Fluent.

### Mẫu E — Báo cáo Tiến độ & Tổng kết Phiên / Giai đoạn (`Document/ProgressReports/`)
1. **Mục tiêu Giai đoạn / Phiên làm việc** — Phạm vi công việc và mốc phiên bản.
2. **Bảng Hạng mục Đã hoàn thành** — Bảng liệt kê tác vụ, tệp thêm/sửa, kết quả test thực tế.
3. **Vấn đề Phát sinh & Cách Xử lý** — Các lỗi/chặn gặp phải và giải pháp đã áp dụng.
4. **Hạng mục Tồn đọng & Kế hoạch Tiếp theo** — Tham chiếu `FUTUREPLAN.md` và ưu tiên bước kế tiếp.

### Mẫu F — Báo cáo Học thuật / Đồ án Tốt nghiệp (`Document/MechanicalReports/` hoặc `AlgorithmResearch/`)
1. **Đặt vấn đề & Tổng quan Tài liệu** — Bối cảnh khoa học, tổng hợp nghiên cứu liên quan có trích dẫn.
2. **Phương pháp luận & Mô hình Toán học** — Xây dựng hệ phương trình đầy đủ, ký hiệu chuẩn.
3. **Thiết lập Thử nghiệm & Dữ liệu** — Cấu hình mô phỏng/thực nghiệm, tham số đầu vào.
4. **Kết quả & Bàn luận Chuyên sâu** — Bảng số liệu, đồ thị chuẩn xuất bản, đối chiếu lý thuyết/thực nghiệm.
5. **Kết luận & Tài liệu Tham khảo** — Đóng góp chính, hạn chế, danh mục trích dẫn (kiểm toán qua `/hallucheck`).

---

## Nhóm 2: 6 Mẫu Chuẩn Quốc tế Bổ sung (G–L, từ NotebookLM)

### Mẫu G — Đánh giá Lựa chọn Phương án / Trade Study (`Document/ArchitectureDesign/`)
1. **Tổng quan & Ràng buộc** — Bài toán, giả định, yêu cầu kỹ thuật & pháp lý (bản quyền, hiệu năng).
2. **Bộ Tiêu chí Đánh giá** — Trọng số tiêu chí (độ chính xác, tốc độ, bản quyền, khả năng bảo trì).
3. **Các Phương án Giả định & Bằng chứng Thử nghiệm** — Mô tả từng phương án + số liệu prototype/benchmark.
4. **Ma trận Quyết định (Decision Matrix)** — Bảng chấm điểm đối chiếu trực tiếp giữa các phương án.
5. **Quyết định Cuối cùng & Bước Tiếp theo** — Lý do chọn, kế hoạch triển khai.

### Mẫu H — Ghi nhận Quyết định Kỹ thuật / ADR (`Document/ArchitectureDesign/`)
1. **Metadata** — Mã ADR, Trạng thái (`Proposed/Accepted/Rejected/Superseded`), Ngày, Người phụ trách.
2. **Bối cảnh & Áp lực (Context & Forces)** — Vấn đề và ràng buộc tại thời điểm quyết định.
3. **Yếu tố Dẫn dắt (Decision Drivers)** — Tiêu chí cốt lõi chi phối lựa chọn.
4. **Các Phương án Đã xem xét** — Ưu điểm, nhược điểm và bằng chứng của từng lựa chọn.
5. **Quyết định & Hệ quả** — Phương án được chọn, hệ quả tích cực/tiêu cực, việc cần làm theo sau.
6. **Tiêu chí Kiểm chứng (Validation)** — Cách đo lường để xác nhận quyết định đúng đắn.

### Mẫu I — Báo cáo Kỹ thuật Công nghiệp Toàn diện / IET (`Document/MechanicalReports/`)
1. **Trang Tiêu đề & Tóm tắt Điều hành ($<250$ từ)** — Cô đọng bối cảnh, phát hiện chính và khuyến nghị cho cấp quản lý.
2. **Mục tiêu, Nhiệm vụ & Phạm vi (Scope)** — Giới hạn bài toán và đối tượng sử dụng báo cáo.
3. **Quy trình Thực hiện (Procedure)** — Các bước thử nghiệm/thiết kế/kiểm định đã thực hiện.
4. **Kết quả & Bằng chứng (Findings)** — Số liệu, bảng biểu, đồ thị cốt lõi.
5. **Kết luận & Khuyến nghị Hành động** — Đề xuất giải pháp, ước lượng chi phí/nguồn lực.
6. **Tài liệu Tham khảo & Phụ lục (A, B...)** — Bảng dữ liệu thô, thuật ngữ chuyên sâu.

### Mẫu J — Xác minh & Xác thực Mô phỏng Số / ASME V&V 20-2009 (`Document/AlgorithmResearch/`)
1. **Phạm vi & Định nghĩa Sai số / Độ không đảm bảo** — Phân biệt sai số mô hình, sai số số học, sai số đo.
2. **Xác minh Mã nguồn & Lời giải Số (Code & Solution Verification)** — Kiểm tra hội tụ lưới (GCI), bậc hội tụ thực nghiệm.
3. **Độ không đảm bảo Tham số Đầu vào ($u_{\text{input}}$)** — Phân tích độ nhạy / lấy mẫu.
4. **Độ không đảm bảo Thực nghiệm ($u_D$)** — Nguồn dữ liệu đối chứng và sai số đo.
5. **Đánh giá Sai số Xác thực ($E$ vs $u_{\text{val}}$) & Kết luận** — Đối chiếu định lượng và khoảng tin cậy.

### Mẫu K — Tài liệu Hướng dẫn & Tham chiếu Kỹ thuật / Diátaxis (`Document/ProgressReports/`)
1. **Tutorial (Thực hành nhập môn)** — Hướng dẫn từng bước cho người mới chạy được kết quả đầu tiên.
2. **How-to Guides (Hướng dẫn tác vụ)** — Giải quyết các tình huống công việc cụ thể.
3. **Reference (Tham chiếu kỹ thuật)** — Mô tả chính xác API, lệnh CLI (`!AIRFOIL`, flags), tham số.
4. **Explanation (Giải thích kiến trúc)** — Lý do thiết kế và nguyên lý hoạt động bên dưới.

### Mẫu L — Phân tích Sự cố Hệ thống Chuyên sâu / Blameless Post-Mortem (`Document/ErrorAnalysis/`)
1. **Metadata & Tóm tắt Sự cố** — ID, Thời điểm, Mức độ nghiêm trọng (P0–P3), Tác động SLA/dữ liệu.
2. **Dòng Thời gian (Timeline UTC/+07)** — Diễn biến từ lúc phát hiện đến khi khôi phục hoàn toàn.
3. **Nguyên nhân Gốc rễ & Yếu tố Cộng hưởng** — Phân tích không đổ lỗi cá nhân, tập trung vào lỗ hổng hệ thống.
4. **Phản ứng Ứng cứu** — Điểm làm tốt và điểm nghẽn trong xử lý sự cố.
5. **Action Items & Bài học Kinh nghiệm** — Bảng việc cần làm (`Priority`, `Owner`, `Due Date`) theo ngắn/trung/dài hạn.
