---
name: propcon-app-dev
description: Quy trình chuẩn phát triển, nâng cấp giao diện Desktop (PROPCON2.5_APP_PROJECT), đồng bộ tính năng/tham số mới từ lõi PROPCON2.5 thông qua Parameter Schema, kiểm thử end-to-end và đóng gói 2 chốt (4A Portable PyInstaller + 4B Inno Setup). Kích hoạt khi người dùng gõ /propcon-app-dev hoặc yêu cầu đồng bộ lõi -> UI, thêm Mode GUI mới qua schema, sửa UI Workstation hay đóng gói lại bộ cài.
---

# QUY TRÌNH PHÁT TRIỂN DÀI HẠN PROPCON WORKSTATION (`/propcon-app-dev`)

## 1. Ranh giới Kiến trúc Bất biến
- **Lõi tính toán / CAD / CFD (`g:\My Drive\PROPCON2.5`):** Tuyệt đối KHÔNG tự ý sửa mã nguồn lõi khi đang làm tác vụ UI/App trừ khi người dùng yêu cầu rõ ràng. Mọi thay đổi lõi phải tuân thủ `AGENTS.md` (*Preserve First, Upgrade Only*).
- **Bản đóng băng (`g:\My Drive\PROPCON2.2`):** Cấm đọc/ghi/chỉnh sửa dưới mọi hình thức.
- **Ứng dụng Desktop (`g:\My Drive\PROPCON2.5_APP_PROJECT`):** Chứa toàn bộ cầu nối (`core_bridge/`), giao diện PySide6 + VTK (`ui/`), quy ước tham số (`schemas/`), test suite (`tests/`), kịch bản đóng gói (`build_portable.spec`, `installer_4b.iss`).
- **Dọn vệ sinh lõi:** Mọi kịch bản test/smoke-test có chạy qua `RealBuildFinalWorker` phải dọn sạch 100% file tạm phát sinh trong `PROPCON2.5\BEM Files\`, `Result\STEP\`, `Result\STEP_DOMAIN\`, `Result\Fluent\`.

## 2. Chuẩn Design System & Thành phần Cốt lõi
- **Font chữ chuẩn:** `SVN-Gilroy` (`assets/fonts/`), kết hợp bảng màu Dark (Navy `#0D1117` + Vàng `#F5B700`) và Light (`#F5F7FA` + Xanh hải quân `#0D3B66`) qua `ui/theme.py`.
- **Song ngữ bắt buộc (`VI ↔ EN`):** Toàn bộ chuỗi hiển thị đặt trong `ui/i18n.py`; chuyển đổi ngôn ngữ phải giữ nguyên trạng thái thông số hiện có (`Mode7State`).
- **Thanh trượt Thông minh (Recommended Envelope):** Giữ nguyên pattern mốc giữa neo vào giá trị tối ưu + tải trọng/ngưỡng giới hạn + icon cảnh báo mềm ngoài dải (`OptimalDiameterSlider` theo Rankine-Froude, `OptimalRpmSlider` theo `RPMFeasibilityController`).
- **Hoạt ảnh & Đồ họa:** Logo nền trong suốt (`Design by Hieu Nghia` dưới cụm brand), `MascotRotorAnimator` dùng `assets/mascot_body_clean.png` + Sample 3 (4 cánh quay + hào quang vàng + mũ trục), `AxesOrientationGizmo`, `Unified Viewer [OCCT SOLID LOCKED]`.

## 3. Quy ước Parameter Schema (Hướng 3 — Mở rộng Mode mới)
- Thư mục chuẩn: `g:\My Drive\PROPCON2.5_APP_PROJECT\schemas\`
  - `mode_contract.schema.json`: Hợp đồng JSON Schema cho mọi Mode GUI.
  - `mode7_bemt.schema.json`: Schema chuẩn hóa của Mode 7 hiện hành (khớp 1:1 với `Mode7State`).
  - `mode_template.schema.json`: Bản mẫu để tạo nhanh Mode mới (ví dụ Mode 8 Reverse Engineering hoặc Mode phân tích CFD).
- Tài liệu ánh xạ widget chi tiết: đọc `references/schema_guide.md`.

## 4. Quy trình 4 Bước Khi Nâng cấp / Thêm tính năng
1. **Bước 1 — Quét thay đổi lõi & Cập nhật Schema:**
   - Xác định tham số, ràng buộc hoặc mode mới trong `PROPCON2.5` (`pipeline.py`, `bemt/`, `geometry/`, `cad/`, `mesh/`).
   - Khai báo hoặc cập nhật `schemas/<mode>.schema.json` theo hợp đồng `mode_contract.schema.json`.
   - Chạy `python tests/test_mode_schemas.py` xác nhận schema hợp lệ và khớp với dataclass State.
2. **Bước 2 — Cập nhật Bridge & UI:**
   - Nối hàm lõi mới trong `core_bridge/` (giữ nguyên tính bất biến của lõi `PROPCON2.5`).
   - Cập nhật State / Constraint Engine (`ui/mode7_rules.py` hoặc `ui/<mode>_rules.py`), Panel UI (`ui/panels/`) và đủ nhãn `VI`/`EN` trong `ui/i18n.py`.
3. **Bước 3 — Kiểm thử Tự động & Soi ảnh trực quan:**
   - Chạy lần lượt: `test_mode_schemas.py`, `test_mode7_rules.py`, `test_font_and_axes_gizmo.py`, `test_stage2_bridge.py`, `test_final_all_features.py`.
   - Chạy `python app_prototype.py --smoke-test screenshots/<verify>.png` và mở kiểm tra ảnh bằng `read_file`.
4. **Bước 4 — Đóng gói 2 Chốt (4A -> Duyệt -> 4B):**
   - **4A Portable:** `pyinstaller --noconfirm --clean build_portable.spec` $\to$ kiểm chứng `PROPCON2.5.exe --smoke-test` (nạp `_casadi`, `cadquery`, dựng CAD 3D thật) và `PROPCON2.5.exe --cli-worker` (thoát bằng `!EXIT`) $\to$ **Chờ người dùng duyệt**.
   - **4B Inno Setup:** Chạy `ISCC.exe /O"%TEMP%\propcon_4b_out" installer_4b.iss` (tránh Google Drive virtual FS lock khi chạy trực tiếp), kiểm thử cài đặt `/VERYSILENT`, chạy `--smoke-test` & `--cli-worker` trên bản vừa cài, gỡ cài đặt `/VERYSILENT`, rồi chép `PROPCON2.5_Setup.exe` vào `dist_installer\`.

## 5. Sổ tay Bẫy Kỹ thuật (Gotchas Đã Kiểm chứng)
- **`_casadi` DLL trong PyInstaller:** Bắt buộc dùng `collect_all("casadi")` trong `build_portable.spec` và gọi `os.add_dll_directory` cho `_internal`, `_internal\casadi`, `_internal\OCP`, `_internal\cadquery_ocp.libs`, `_internal\vtk.libs` trong `core_bridge/propcon_env.py`.
- **`QT_API` & VTK:** Đặt `os.environ["QT_API"] = "pyside6"` trước mọi import VTK/PySide6.
- **`console=False` Exception Trap:** Trong bản `.exe`, lỗi Python chưa bắt sẽ bật `MessageBoxW` làm treo các script headless cho tới timeout; luôn chạy thử `--smoke-test` trên Python dev trước khi build `.exe`.
- **Thoát CLI trong `--cli-worker`:** Menu `pipeline.py` dùng lựa chọn `1–8` và lệnh thoát `!EXIT` (không dùng `0`).
- **Google Drive (`G:\My Drive`) Race Condition:** Khi `ISCC.exe` nén bộ cài ~359 MB trực tiếp vào `G:\My Drive\...` rồi thực thi ngay, cơ chế sync có thể làm lỗi tìm file (`WinError` / `rc=1`). Luôn xuất tạm ra ổ cục bộ `%TEMP%` để kiểm thử cài đặt trước khi chép bản chuẩn về `dist_installer\`.
