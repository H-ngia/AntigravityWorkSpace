# 09. Known Limitations

1. **[RESOLVED] Render ảnh xem trước từng slide qua Microsoft PowerPoint Desktop COM:**
   - **Giải pháp:** Đã triển khai `validators/visual_renderer.py` sử dụng `win32com.client.DispatchEx("PowerPoint.Application")` (chạy ẩn `WithWindow=False`, dọn dẹp COM trong `finally`) để xuất từng slide ở độ phân giải mặc định **`1920x1080`**, kiểm định pixel chống trang trắng (`verify_rendered_slides`) và tạo `contact_sheet.png`.
   - **Kiểm chứng:** `Test G` đạt **PASS** với 12/12 ảnh PNG `1920x1080` cho `test_B_marine_propeller_cfd.pptx` và `test_F_ppt_master_bridge.pptx`.

2. **[RESOLVED] Sinh trực tiếp Native Charts (`<c:chart>`) & Native Tables (`<a:tbl>`) qua `svg_to_pptx.py`:**
   - **Giải pháp:** Đã nâng cấp `modules/ppt_master_adapter.py` phát sinh hợp đồng SVG-first chuẩn PPT Master v6.10.0 (`- **Native-ready**` trong `design_spec.md`, khối `<g data-pptx-replace-with="chart|table">` kèm `<metadata type="application/json">` theo schema `ppt-master.semantic-table.v2` / chart payload và hình học SVG fallback đồng bộ), kết hợp quy trình `stamp_native_fallbacks.py --write` -> `svg_quality_checker.py` -> `svg_to_pptx.py --native-charts-and-tables`.
   - **Kiểm chứng:** `Test F` đạt **PASS** với `chart_xml=True` (`ppt/charts/chart*.xml`), `xlsx=True` (`ppt/embeddings/*.xlsx`), `s5_charts=1`, `s5_tables=1`, và `editability_validator` đạt `PASS`.

3. **Biểu thức toán học chuyên sâu:**
   - Hiện trình bày bằng native text với `Cambria Math` trong shape chỉnh sửa được; nếu cần OMML `<m:oMath>` chuyên sâu trên slide, có thể chèn trực tiếp trong PowerPoint Desktop.
