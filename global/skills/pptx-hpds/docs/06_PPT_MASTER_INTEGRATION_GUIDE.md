# 06. PPT Master Integration Guide

HPDS giao tiếp với PPT Master qua 3 tệp hợp đồng trong thư mục project deck:
1. `hpds_spec.yaml`: Spec đầy đủ của HPDS.
2. `design_spec.md`: Chứa `## IX. Content Outline` với `Audience move`, `Relationships`, `Native-ready: <object-key>=yes` (cho slide có chart/table), `Title`, `Core message`, `Content`.
3. `spec_lock.md`: Tuân thủ schema `spec-lock/v1` (canvas, communication BCP-47 `vi-VN`, colors, typography anchors `title`/`subtitle`/`body`/`caption`, `pptx_structure: flat`).

Sau khi sinh `svg_output/slide_XX.svg` kèm các nhóm SVG-first `data-pptx-replace-with="chart|table"` và `<metadata type="application/json">` (theo hợp đồng `ppt-master.semantic-table.v2` và chart JSON payload của PPT Master v6.10.0), `PPTMasterAdapter.compile_via_ppt_master(..., native_charts_and_tables=True)` thực thi tuần tự 3 bước:
1. `ppt-master/scripts/stamp_native_fallbacks.py <ws>/svg_output --write` (đóng dấu `data-pptx-fallback-sha256` đồng bộ giữa fallback SVG và JSON payload).
2. `ppt-master/scripts/svg_quality_checker.py <ws> --canonical-authoring --stage final --json` (kiểm tra hợp đồng schema & SVG-first parity).
3. `ppt-master/scripts/svg_to_pptx.py <ws> --native-charts-and-tables -o <out.pptx>` (biên dịch trực tiếp `<c:chart>` + `ppt/embeddings/*.xlsx` và `<a:tbl>`).

Ngoài ra, `build_native_editable_pptx()` vẫn được giữ nguyên để dựng nhanh PowerPoint thuần `python-pptx` với biểu đồ Excel-backed (`<c:chart>`), bảng native (`<a:tbl>`) và nhóm texture vector (`<p:grpSp>`).
