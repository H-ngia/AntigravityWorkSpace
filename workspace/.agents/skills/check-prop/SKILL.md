---
name: check-prop
description: >-
  Quy trình chuẩn đầu-cuối (End-to-End) kiểm thử CFD chân vịt/cánh quạt trên ANSYS SpaceClaim +
  Fluent Meshing + Fluent Native GPU, đối chứng trực tiếp với bảng Excel Master Report của chương trình
  (Result/EXCEL/*_Master_Report.xlsx theo đúng các mốc RPM và thông số môi trường thiết lập trong case)
  hoặc đối chứng thêm với case mẫu/bài báo thực nghiệm (nếu có yêu cầu), tự động quét Result/ để bỏ qua
  tạo domain/chia lưới nếu case đã có sẵn, rồi xuất bản báo cáo kỹ thuật DOCX/PDF chuẩn AGENTS.md Mục 11
  và kiểm toán qua /checkformat. Kích hoạt khi người dùng gõ /check-prop, "test chân vịt và lập báo cáo",
  "kiểm thử đối chứng Excel", hoặc yêu cầu chạy CFD sweep và xuất báo cáo.
---

# CFD Propeller Verification, Benchmark & Automated Reporting (`/check-prop`)

Skill chuẩn hóa toàn bộ quy trình kiểm thử CFD chân vịt/cánh quạt từ mô hình CAD hoặc ca PROPCON đã chạy xong cho tới khi bàn giao báo cáo DOCX/PDF hoàn chỉnh.

---

## Phase 1: Khóa Nguồn Dữ Liệu Đầu Vào & Thông Số Môi Trường (Source of Truth)

1. **Khi đối chứng với bảng Excel của chương trình PROPCON (mặc định):**
   - Đọc tệp `Result/EXCEL/<Ten_Case>_Master_Report.xlsx` (sheet `PROPCON_Report`):
     - Dòng tiêu đề tổng quan (`R2`): xác định đường kính $D$, số cánh $Z$, mật độ chất lưu $\rho$ (nước biển / không khí).
     - Bảng `UNIFIED PROPULSION PERFORMANCE & BLADE ROOT STRUCTURAL LOAD ESTIMATOR` (bắt đầu quanh `R26`/`R28`): trích xuất **đúng danh sách mốc RPM**, hệ số tiến $J$, vận tốc tới $V_A / V_\infty$, chiều cao lớp đầu $y_1$ (`CFD 1st Layer y+=1.0 [mm]`), lực đẩy $T_{\text{BEMT}}$, mô-men xoắn $Q_{\text{BEMT}}$, công suất $P_{\text{BEMT}}$ và $K_T$.
   - Kiểm tra đồng bộ với `cfd_config.json` (nếu có) để bảo đảm **chạy đúng các mốc RPM và môi trường ($\rho, \mu, V_\infty$) đã thiết lập trong case**.
2. **Khi có yêu cầu đối chứng thêm với Case mẫu / Bài báo / Thực nghiệm ngoài:**
   - Trích xuất dữ liệu quy chiếu từ tệp `.xlsx` / `.csv` / `.pdf` được chỉ định.
   - Quy đổi nhất quán về cùng hệ đơn vị và khối lượng riêng ($\rho_{\text{case}}$ vs $\rho_{\text{ref}}$) qua $T = K_T \rho n^2 D^4$, $Q = K_Q \rho n^2 D^5$.
   - **Kiểm tra chéo tính hợp lệ toán học:** Nếu phát hiện bảng số liệu ngoài mâu thuẫn với công thức thủy động học chuẩn, báo cáo rõ cho người dùng xác nhận và tuyệt đối không đưa số liệu sai vào báo cáo chính thức.

---

## Phase 2: Quét Hiện Trạng `Result/` Theo Tên Case & Kiểm Định Hình Học / Domain (Skip-If-Exists)

1. **Quét thư mục `Result/` theo tên gán của case trước khi dựng domain hay chia lưới:**
   - Kiểm tra sự tồn tại của tệp mang tên case trong `Result/STEP_DOMAIN/`, `Result/MESH/`, `Result/Fluent/`, `Result/CFD_<Ten_Case>/` và `Result/cases_data/` để xác định đúng 1 trong 3 trạng thái:
     - **Trạng thái A — Đã có cả Domain và Lưới** (tìm thấy `.msh.h5` hoặc `.cas.h5` của case): **Không tạo lại domain và không chia lại lưới.** Nạp thẳng tệp lưới hiện có vào Fluent Solver ở Phase 3 (chỉ kiểm tra/vá nhanh `rotary` $\to$ `fluid` và `rotor`/`rotor-shadow` $\to$ `interior` nếu cần).
     - **Trạng thái B — Chỉ mới có Domain, chưa có Lưới** (tìm thấy `.scdocx` hoặc tệp domain trong `Result/STEP_DOMAIN/` hoặc thư mục case, nhưng chưa có `.msh.h5`/`.cas.h5`): **Không tạo lại domain SpaceClaim.** Đi thẳng sang Phase 3 để chia lưới từ tệp domain sẵn có.
     - **Trạng thái C — Chưa tạo gì cả:** Thực hiện đầy đủ từ bước kiểm định hình học, tạo domain kín nước SpaceClaim cho tới chia lưới Fluent Meshing.
2. **Kiểm định hình học B-Rep (`OCP` / SpaceClaim) & chiều quay vật lý:** Xác nhận $D$, $R$, $Z$, giới hạn trục $Z$ và lấy mẫu độ dốc xoắn $dZ/(r\,d\theta)$ tại bán kính đặc trưng (ví dụ $0,6R$–$0,7R$) để khóa đúng **chiều quay `mrf-omega`** và **hướng `inlet` $\to$ `outlet`**, bảo đảm lực đẩy dọc trục $T_z > 0$ (chống lỗi quay ngược cánh).
3. **Tạo miền kín nước SpaceClaim (`Shared Topology = Share`, chỉ chạy ở Trạng thái C):** Dựng miền quay `rotary` và miền tĩnh `stationary`, xác minh sai số cân bằng thể tích $\le 0,0001\%$.

---

## Phase 3: Chia Lưới Poly-Hexcore & Cấu Hình Bộ Giải Native GPU

1. **Chia lưới (`3ddp -meshing -g -t12`, Watertight Geometry — bỏ qua ở Trạng thái A):**
   - Áp dụng lưới bề mặt + lớp biên lăng trụ (`Add Boundary Layers`, cấu hình `FirstHeight` theo $y^+$ mục tiêu) + điền đầy `Poly-Hexcore`.
   - Kiểm tra `Minimum Orthogonal Quality >= 0.10`.
2. **Nạp lưới & sửa vùng tiếp giáp MRF tự động:**
   - Nếu `rotary` bị gán `solid` $\to$ chuyển sang `fluid`.
   - Nếu `rotor` bị tách thành `rotor` và `rotor-shadow` $\to$ hợp nhất thành `interior`.
3. **Chiến lược bộ giải (`3ddp -gpu -g` Single-Host Native GPU, không gắn cờ `-t` CPU khi chạy GPU):**
   - Nếu tổng số phần tử $< 1.500.000$ cells $\to$ ưu tiên thuật toán **Coupled** (`second-order` pressure, `second-order-upwind` momentum/$k$/$\omega$) kết hợp mô hình rối **$k$-$\omega$ SST**.
   - Khóa đúng điều kiện biên `inlet` (ví dụ `Magnitude, Normal to Boundary`, `Absolute`, đúng giá trị $V_\infty / V_A$, Turbulent Intensity & Viscosity Ratio), `outlet` (`p_gauge = 0 Pa`), $\rho$ và $\mu$ đúng theo thiết lập case.
   - Tắt autosave (`/file/auto-save/data-frequency 0`) và không ghi đè tệp `.cas.h5` gốc giữa các mốc để tránh khóa tệp trên Google Drive.

---

## Phase 4: Hiệu Chuẩn Mốc Đầu & Quét Chuỗi RPM Dưới Giám Sát `/watchdog`

1. **Mốc hiệu chuẩn đầu tiên:** Chạy `1.000` bước lặp (hoặc theo yêu cầu), kiểm tra phần dư (`Continuity ~ 1e-5`) và dấu lực đẩy/mô-men ngay từ đầu.
2. **Quét các mốc RPM thiết lập:** Kế thừa nghiệm (warm-start) với `500` bước lặp/mốc (hoặc theo cấu hình yêu cầu) dưới giám sát `/watchdog` (mặc định 5 phút hoặc theo chu kỳ chỉ định).
3. **Xuất số liệu thực 100%:** Trích xuất `wall_forces_*.txt`, `wall_moments_*.txt`, `yplus_*.txt`, giải mã `solver*.log` (UTF-16LE khi cần vẽ phần dư) và tổng hợp thành tệp `.csv` sạch.

---

## Phase 5: Trực Quan Hóa Biểu Đồ & Hình Ảnh Fluent An Toàn

1. **Biểu đồ Matplotlib:**
   - **Bắt buộc viết script `.py` riêng** với raw string `r"$...$"`, tuyệt đối không chạy `python -c "..."` chứa `$` trên PowerShell.
   - Mọi ký hiệu vật lý và Hy Lạp ($K_T, 10K_Q, \eta_0, J, T, Q, \Delta K_T, k, \omega, \rho$) phải nằm trong math mode `$...$`; chú giải đặt thoáng, không che đường cong; không đốt tiêu đề vào ảnh.
   - Mở kiểm tra trực quan từng file PNG bằng `read_file`.
2. **Kết xuất hình ảnh Fluent (`-driver opengl`):** Trường áp suất bề mặt cánh tại các mốc đại diện và phân bố vận tốc dòng trượt dọc trục.

---

## Phase 6: Biên Soạn Báo Cáo Kỹ Thuật Chuẩn `AGENTS.md` Mục 11

1. Lưu báo cáo vào `Document/MechanicalReports/` (`doc/` cho `.md`/`.docx`, `pdf/` cho `.pdf`, ảnh kiểm tra vào `Document/IllustrativeData/`), kiểm tra chống ghi đè tên file.
2. **Nội dung đối chiếu bắt buộc:**
   - Nếu đối chứng Excel chương trình: Bắt buộc có **Bảng đối chiếu CFD 3D vs BEMT Estimator** (theo `AGENTS.md` Mục `11.12`) tại các mốc RPM & $V_\infty$ thiết lập, kèm giải thích cơ chế vật lý 3D.
   - Nếu đối chứng case mẫu / bài báo ngoài: Bắt buộc đối chiếu cả hệ số không thứ nguyên ($K_T, K_Q, \eta_0$) và đại lượng có thứ nguyên quy đổi trên cùng $\rho$.
3. Tinh lọc văn phong bằng `/humanizer` (giữ nguyên 100% số liệu thực đo) và biên dịch qua `Document/common_docx_formatter.py` (Metadata căn trái `Trần Hiếu Nghĩa`, bảng `#800000`, caption bên dưới, TOC/LOF/LOT chuẩn XML).

---

## Phase 7: Hậu Kiểm Cuối Bằng `/checkformat` & Kiểm Định Trực Quan PDF

1. Chạy `python .agents/skills/checkformat/scripts/check_docx_format.py "<file.docx>" --fix --export-pdf` rồi `--check` để bảo đảm **`Unconverted issues: 0 | PASSED: True`** (chuyển đổi sạch 100% Equation trong cả Body, Table, Heading, LOF và LOT).
2. Quét tệp PDF bằng PyMuPDF xác nhận không còn ký tự LaTeX thô và mở các trang PNG quan trọng (`Cover`, `TOC`, `LOF`, `LOT`, bảng đối chiếu, biểu đồ) bằng `read_file` để kiểm định trực quan trước khi bàn giao (hoặc `/print` nếu có yêu cầu).
