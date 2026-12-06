---
name: fluent-set-analyzer
description: >-
  Phân tích cú pháp, kiểm toán tương thích, trích xuất thông số vật lý và tự động chỉnh sửa/tạo mới
  file thiết lập ANSYS Fluent (.set / Fluent Settings / BC File). Kích hoạt khi cần phân tích file .set
  (như set6(naval), case6(naval)), đối chiếu điều kiện biên và cell zones với lưới Fluent Meshing (rotary,
  stationary, rotor, propeller), phát hiện nguyên nhân gây lỗi fatal error / pressure unset / rotor-shadow,
  hoặc cập nhật thông số RPM, inflow velocity, vật liệu và xuất file .set mới (như case7/set7).
---

# Fluent Settings (`.set`) Analysis & Validation Skill

Skill này chuẩn hóa quy trình phân tích, kiểm tra tính toàn vẹn và thao tác trên file thiết lập ANSYS Fluent (`.set` file) viết bằng cú pháp Scheme S-expression, đảm bảo việc nạp settings vào Fluent diễn ra trơn tru mà không gây ra lỗi `pressure unset` hoặc xung đột điều kiện biên.

---

## 1. Cấu Trúc Cốt Lõi Của File Fluent Settings (`.set`)

File `.set` của Fluent là một danh sách Scheme S-expression lồng nhau gồm các khối chính:

1. **Khối RP Variables `(rp (...))`**: Khai báo các biến vận hành hệ thống, trọng lực, áp suất chuẩn, mô hình hội tụ và giám sát (`monitor/report-definitions`, `monitor/plotsets`).
2. **Khối Cell Zone Conditions `(bc (zone-name fluid/solid mixture) (...))`**:
   * Định nghĩa môi trường lưu chất (ví dụ `(material . water)`).
   * Định nghĩa chuyển động vùng quay MRF:
     ```scheme
     (mrf-motion? . #t)
     (mrf-omega (constant . <omega_rad_s>) (profile "" ""))
     (mrf-ak (constant . 1) (profile "" "")) ; Trục quay Z
     ```
3. **Khối Boundary Conditions `(bc (boundary-name boundary-type mixture) (...))`**:
   * Vận tốc dòng vào (`velocity-inlet`): `(vmag (constant . <V_inf>))`, `(w (constant . <V_inf>))`.
   * Áp suất đầu ra (`pressure-outlet`): `(p (constant . 0))`.
   * Mặt phân giới quay (`rotor`): **Bắt buộc có kiểu `interior`** (không được là `wall`).
   * Bề mặt cánh chân vịt (`propeller`): Kiểu `wall`.
   * Thành bao ngoài (`stationary:24` hoặc `outer_walls`): Kiểu `symmetry` hoặc `wall`.
4. **Khối Ánh Xạ Danh Mục Zone `(ni ((id name) ...))`**:
   * Chứa danh sách các cặp `(id name)` mà Fluent lưu lại từ phiên trước. Khi nạp vào lưới mới, Fluent sẽ dùng tên (`name`) để map vào ID mới của lưới.

---

## 2. Quy Trình Kiểm Toán Tương Thích Mesh - File `.set` (Compatibility Audit)

Trước khi chạy mô phỏng, bắt buộc đối chiếu danh mục zone giữa Lưới và File `.set`:

| Thành phần kiểm tra | Chuẩn mẫu (Gold Standard `bseries4wing`) | Dấu hiệu lỗi tiềm ẩn |
| :--- | :--- | :--- |
| **Số lượng Cell Zones** | Đúng 2 zones: `rotary` (fluid) và `stationary` (fluid) | Xuất hiện `boi`, `fluid` $\to$ Gây lỗi `different materials adjacent to interior zone` |
| **Mặt phân giới Rotary** | Named Selection `'rotor'` có kiểu `interior` | Bị gán thành `wall` $\to$ Fluent sinh `rotor-shadow`, cô lập áp suất gây `pressure unset fatal error` |
| **Bề mặt cánh** | Named Selection `'propeller'` có kiểu `wall` | Thiếu named selection $\to$ Cánh bị gộp vào interior của rotary |
| **Dòng vào / Dòng ra** | `'inlet'` (`velocity-inlet`), `'outlet'` (`pressure-outlet`) | Sai tên hoặc thiếu $\to$ Không có lối vào/ra áp suất |

---

## 3. Quy Trình Cập Nhật Thông Số & Tạo File `.set` Mới

Để tạo file case mới (ví dụ từ `set6(naval)` tạo `case7(naval)` / `set7(naval)`):

1. **Tính toán giá trị vật lý chuẩn:**
   * $\omega = \text{RPM} \times \frac{2\pi}{60} = \text{RPM} \times 0.104719755\text{ rad/s}$.
   * Vận tốc dòng vào: $V_{\text{inf}}$ (m/s) $\to$ gán vào `vmag` và thành phần dọc trục ($w$ theo trục Z).
2. **Thay thế có định hướng trong S-expression (bằng Python regex/token parser):**
   * Tìm khối `(bc (rotary fluid mixture) ...)` và thay thế giá trị trong `(mrf-omega (constant . <val>))`.
   * Tìm khối `(bc (inlet velocity-inlet mixture) ...)` và thay thế giá trị trong `(vmag (constant . <val>))` và `(w (constant . <val>))`.
3. **Bảo toàn tính hợp lệ cú pháp Scheme:**
   * Tuyệt đối không làm mất cặp dấu ngoặc đơn `(...)`.
   * Lưu trữ đồng thời tại thư mục SET theo đúng cấu trúc quản lý file của dự án.
