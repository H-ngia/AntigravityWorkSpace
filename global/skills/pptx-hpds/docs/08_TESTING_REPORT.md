# 08. Testing Report

Chạy thực tế ngày 26/11/2026 qua `python tests/test_hpds_suite.py`:

| Test Suite | Nội dung kiểm tra | Kết quả thực tế | Trạng thái |
|---|---|---|---|
| **Test A — Academic** | Scientific Research 5 slides | `design=PASS`, `editability=PASS`, `charts=1` | **PASS** |
| **Test B — Engineering** | Marine Propeller CFD 6 slides | `design=PASS`, `editability=PASS`, `pics=1`, `charts=1`, `tables=1` | **PASS** |
| **Test C — Corporate** | Executive Strategy 5 slides | `design=PASS`, `editability=PASS`, `unique_archetypes=5` | **PASS** |
| **Test D — Alignment** | Auto/Suggest distinctness + Consistency gate | `auto_confirm=True`, `3_distinct_options=True`, `unapproved_rejected=True` | **PASS** |
| **Test E — Editability** | Sửa text, move texture group, chart + negative flattened slide check | `text_edited=True`, `chart_editable=True`, `flattened_rejected=True` | **PASS** |
| **Test F — PPT Master Native Bridge** | `stamp_native_fallbacks.py --write` -> `svg_quality_checker.py` -> `svg_to_pptx.py --native-charts-and-tables` | `rc=0`, `svgs=6`, `editability=PASS`, `chart_xml=True`, `xlsx=True`, `s5_charts=1`, `s5_tables=1` | **PASS** |
| **Test G — PowerPoint COM Visual Render** | Render toàn bộ slide `test_B` và `test_F` thành PNG `1920x1080` + kiểm tra pixel & ghép `contact_sheet.png` | `test_B=OK/PASS (6 PNGs)`, `test_F=OK/PASS (6 PNGs)` | **PASS** |

**Tổng kết:** **7/7 TEST SUITES PASSED (100%)**.
`attribution_guard.py` trên `ppt-master` trả về exit code `0` (bảo toàn 100% mã nguồn upstream).
Tiến trình `POWERPNT.EXE` được giải phóng hoàn toàn sau khi render (`Get-Process POWERPNT` không còn tiến trình treo).
