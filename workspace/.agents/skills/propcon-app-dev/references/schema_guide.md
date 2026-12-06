# Hướng dẫn Ánh xạ Parameter Schema sang UI & State (`schemas/`)

Tài liệu này quy định cách khai báo `schemas/<mode>.schema.json` để mở rộng nhanh tham số hoặc thêm Mode GUI mới vào `PROPCON 2.5 Workstation`.

## 1. Bảng ánh xạ `type` / `widget` sang PySide6

| `widget` trong Schema | Kiểu `type` khuyến nghị | Thành phần PySide6 tương ứng | Thuộc tính phụ trợ (`ui_props` / `constraints`) |
|---|---|---|---|
| `line_edit` | `string` | `QLineEdit` | `placeholder_vi`, `placeholder_en`, `max_length` |
| `spin_int` | `int` | `QSpinBox` | `min`, `max`, `step`, `unit` |
| `spin_float` | `float` | `QDoubleSpinBox` | `min`, `max`, `step`, `decimals`, `unit` |
| `slider_spin_int` | `int` | `QSlider` + `QSpinBox` | `min`, `max`, `slider_min`, `slider_max` |
| `combo` | `enum` | `QComboBox` | `options: [{value, label_vi, label_en}]` |
| `toggle` | `bool` | `AnimatedToggleSwitch` | `on_label_vi`, `off_label_vi` |
| `optimal_diameter_slider` | `float` | `OptimalDiameterSlider` | `unit="mm"`, liên kết `estimate_diameter_window` |
| `optimal_rpm_slider` | `float` | `OptimalRpmSlider` | `unit="RPM"`, liên kết `RealRpmWorker` |
| `airfoil_selector` | `list[string]` | `AirfoilMultiBox` | `library_dir="AIRFOIL PROFILE"` |

## 2. Quy ước Ràng buộc Ẩn/Hiện (`visible_when` / `enabled_when`)
- Khi một trường chỉ hiện hoặc bật theo giá trị trường khác, khai báo:
  ```json
  "visible_when": { "field": "create_hub", "equals": true }
  ```
  hoặc nhiều giá trị:
  ```json
  "visible_when": { "field": "skew_opt", "in": ["1", "2"] }
  ```

## 3. Ví dụ Mở rộng Mode 8 (Reverse Engineering: STEP $\to$ BEM)
Sao chép `schemas/mode_template.schema.json` thành `schemas/mode8_reverse.schema.json`, khai báo:
- `mode_id`: `"mode8_reverse"`
- `bridge_module`: `"core_bridge.mode8_reverse_engine"`
- Các `params`: `step_input_path` (`line_edit` / file picker), `num_sections` (`spin_int`, mặc định `25`), `blade_count_auto` (`toggle`), `export_bem` (`toggle`).
- Chạy `python tests/test_mode_schemas.py` để xác thực hợp đồng trước khi code Panel.
