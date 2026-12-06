---
name: report-maker
description: Tạo báo cáo kỹ thuật/nghiên cứu hoàn chỉnh (Markdown, hình ảnh/biểu đồ sạch, bảng biểu, DOCX & PDF chuẩn Gold Standard) với cơ chế tự động chọn mẫu cấu trúc phù hợp theo ngữ cảnh từ 12 mẫu chuẩn (gồm 6 mẫu cốt lõi PROPCON A–F và 6 chuẩn quốc tế G–L nghiên cứu qua NotebookLM). Kích hoạt khi người dùng gõ `/report-maker`, "lập báo cáo về...", "tạo báo cáo hoàn chỉnh...", hoặc yêu cầu xuất bản tài liệu kỹ thuật/nghiên cứu kèm hình ảnh và bảng biểu.
---

# `/report-maker` — Hệ thống Tạo Báo cáo Kỹ thuật Tự động Chuẩn PROPCON

## 1. Nguyên tắc Cốt lõi
1. **Zero-Hallucination:** Bắt buộc đọc dữ liệu thật (`.json`, `.csv`, log chạy test, mã nguồn, ảnh Vedo/biểu đồ) trước khi viết. Tuyệt đối không suy diễn hay bịa số liệu.
2. **Context-Aware Auto-Routing:** Tự động nhận diện **1 trong 12 Mẫu (A–L)** dựa trên ngữ cảnh phiên làm việc và đề tài được giao (nếu người dùng không chỉ định mã mẫu cụ thể).
3. **Storage Compliance (`AGENTS.md` Mục 7):** Lưu đúng thư mục chuẩn trong `Document/`:
   - `Document/AlgorithmResearch/` (Mẫu A, J)
   - `Document/ErrorAnalysis/` (Mẫu B, L)
   - `Document/ArchitectureDesign/` (Mẫu C, G, H)
   - `Document/MechanicalReports/` (Mẫu D, F, I)
   - `Document/ProgressReports/` (Mẫu E, K)
   - Hình ảnh minh họa báo cáo lưu tại `Document/IllustrativeData/`.
4. **No Burned-in Figure Titles (`GEMINI.md` Rule 6):** Không vẽ `Hình X:` / `Figure X:` vào bên trong ảnh PNG; chỉ đặt tiêu đề hình ở caption trong văn bản Markdown.
5. **Publication Pipeline (`AGENTS.md` Mục 11):** Luôn biên dịch DOCX & PDF qua `Document/common_docx_formatter.py` (`build_standard_document` + truyền tường minh `ref_doc = Document/MechanicalReports/Bao_Cao_Do_An_PROPCON2.2_Phan_I_Tong_Quan_GOLD_STANDARD.docx`).

---

## 2. Bảng Nhận diện Tự động 12 Mẫu Cấu trúc (A–L)

Chi tiết khung mục của từng mẫu nằm tại [templates_matrix.md](references/templates_matrix.md).

### Nhóm 1: 6 Mẫu Cốt lõi PROPCON (Giữ nguyên 100%)
- **Mẫu A — Nghiên cứu Thuật toán & Đối chứng Benchmark** (`AlgorithmResearch/`): Dùng khi nghiên cứu solver, mô hình toán, hoặc đối chứng % sai số với XFOIL / OpenProp / thực nghiệm.
- **Mẫu B — Phân tích Lỗi & Khắc phục Sự cố (Root-Cause $\to$ Fix)** (`ErrorAnalysis/`): Dùng khi đang trong phiên debug, sửa lỗi hình học, lỗi mesh/solver hoặc pipeline.
- **Mẫu C — Thiết kế Kiến trúc & Quy hoạch Hệ thống** (`ArchitectureDesign/`): Dùng khi thiết kế module mới, luồng dữ liệu, API contract, tích hợp đa module.
- **Mẫu D — Kỹ thuật Cơ khí, Thủy động lực học & CFD** (`MechanicalReports/`): Dùng khi phân tích chân vịt, hình học 3D, chia lưới Fluent, BEMT, phân bố áp suất/cavitation.
- **Mẫu E — Báo cáo Tiến độ & Tổng kết Phiên / Giai đoạn** (`ProgressReports/`): Dùng khi tổng kết milestone, nâng cấp phiên bản, hoặc tổng hợp nhiều tác vụ.
- **Mẫu F — Báo cáo Học thuật / Đồ án Tốt nghiệp** (`MechanicalReports/` hoặc `AlgorithmResearch/`): Dùng khi viết chương/mục đồ án, bài báo khoa học, có kiểm tra trích dẫn `/hallucheck`.

### Nhóm 2: 6 Mẫu Chuẩn Quốc tế Bổ sung (Từ NotebookLM)
- **Mẫu G — Đánh giá Lựa chọn Phương án (Trade Study / Decision Matrix)** (`ArchitectureDesign/`): Dùng khi so sánh nhiều thư viện, thuật toán hoặc phương án thiết kế kèm ma trận chấm điểm và bằng chứng thử nghiệm.
- **Mẫu H — Ghi nhận Quyết định Kỹ thuật (ADR)** (`ArchitectureDesign/`): Dùng khi chốt một quyết định kiến trúc/kỹ thuật quan trọng cần lưu vết bất biến.
- **Mẫu I — Báo cáo Kỹ thuật Công nghiệp Toàn diện (IET Technical Report)** (`MechanicalReports/`): Dùng khi xuất báo cáo cho cấp quản lý/đối tác cần Executive Summary $<250$ từ, Quy trình, Bằng chứng, Khuyến nghị & Chi phí.
- **Mẫu J — Xác minh & Xác thực Mô phỏng Số (ASME V&V 20-2009)** (`AlgorithmResearch/`): Dùng khi thẩm định hội tụ lưới, độ không đảm bảo tham số đầu vào và sai số xác thực $E$ vs $u_{\text{val}}$.
- **Mẫu K — Tài liệu Hướng dẫn & Tham chiếu Kỹ thuật (Diátaxis)** (`ProgressReports/`): Dùng khi viết tài liệu hướng dẫn sử dụng module/CLI theo 4 nhóm (*Tutorial*, *How-to*, *Reference*, *Explanation*).
- **Mẫu L — Phân tích Sự cố Hệ thống Chuyên sâu (Blameless Post-Mortem)** (`ErrorAnalysis/`): Dùng cho sự cố vận hành/hệ thống lớn cần Timeline UTC, mức độ ảnh hưởng SLA và Action Items theo hạn.

---

## 3. Quy trình Thực thi Bắt buộc (2 Giai đoạn — Có Cổng Duyệt Sườn)

### Giai đoạn 1: Chuẩn bị Tài nguyên & Lập Sườn (HARD GATE — Bắt buộc trình duyệt)
1. **Phân loại & Chọn mẫu:** Đọc ngữ cảnh phiên hiện tại + yêu cầu người dùng $\to$ chọn đúng mã mẫu (A–L) và thư mục đích trong `Document/`. Kiểm tra chống ghi đè tên tệp.
2. **Soạn Hình ảnh, Đồ thị & Bảng biểu trước:**
   - **Ưu tiên 1 (Tái sử dụng tài nguyên sẵn có):** Quét và thu thập tối đa hình ảnh Vedo, biểu đồ, bảng số liệu thực tế đã có sẵn trong phiên làm việc, `Result/`, hoặc `Document/IllustrativeData/`.
   - **Ưu tiên 2 (Tạo mới phần còn thiếu):** Chỉ viết script Matplotlib/Mermaid sinh hình mới vào `Document/IllustrativeData/` cho những phần thực sự thiếu. Đảm bảo $\ge 180$ DPI và **không có tiêu đề chìm trong ảnh**.
3. **Lên Sườn Báo cáo & Trình Duyệt (HARD GATE):**
   - Trình bày ngắn gọn cho người dùng trước khi viết:
     1. Tên tệp, thư mục đích & mã mẫu cấu trúc dự kiến.
     2. Danh mục các Chương/Mục chính.
     3. Danh mục **Bảng biểu** dự kiến (kèm nguồn dữ liệu).
     4. Danh mục **Hình ảnh & Đồ thị** dự kiến (kèm đường dẫn ảnh có sẵn hoặc ảnh mới đã tạo).
   - **BẮT BUỘC DỪNG LẠI CHỜ NGƯỜI DÙNG DUYỆT** (hoặc chỉnh sửa sườn/hình/bảng) trước khi sang Giai đoạn 2 (trừ khi người dùng chỉ định rõ trong prompt là "viết luôn không cần duyệt sườn").

### Giai đoạn 2: Soạn thảo & Xuất bản (Chỉ chạy sau khi được duyệt)
4. **Soạn thảo Markdown chuẩn:**
   - Áp dụng đúng khung mục của mẫu đã chọn trong `references/templates_matrix.md` và sườn đã được người dùng duyệt.
   - Bảng biểu chuẩn Markdown (tự động tô header `#800000` chữ trắng).
   - Công thức toán học chuẩn LaTeX `$...$` / `$$...$$`.
   - Văn phong tự nhiên, súc tích (loại bỏ các dấu hiệu AI tells theo nguyên tắc `humanizer`).
5. **Biên dịch DOCX & PDF:**
   - Tạo/chạy script `build_<ten_bao_cao>.py` gọi `build_standard_document(..., ref_doc=...)`.
6. **Cổng Kiểm định Chất lượng (Quality Gate):**
   - Xác nhận `OMML Verification: PASSED` (`<m:oMath> > 0`), `Table Header Math Color Gate: PASSED`, `0` ký tự `$` thô trong PDF.
   - Nếu là **Mẫu F**, chạy thêm `/hallucheck` để kiểm toán trích dẫn và tính nhất quán số liệu.
   - Trả về liên kết `file:///` đầy đủ tới tệp `.md`, `.docx`, `.pdf` và các hình ảnh đã dùng.
