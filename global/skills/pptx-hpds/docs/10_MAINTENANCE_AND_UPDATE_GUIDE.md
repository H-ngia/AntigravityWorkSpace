# 10. Maintenance and Update Guide

1. **Cập nhật PPT Master upstream:**
   - Pull `https://github.com/hugohe3/ppt-master.git` vào thư mục tạm, copy đè thư mục `skills/ppt-master` vào `C:\Users\PC\.gemini\config\skills\ppt-master`, và chạy `attribution_guard.py` kiểm tra.
   - Không bao giờ chỉnh sửa trực tiếp các file bên trong `ppt-master/`.
2. **Mở rộng Style / Palette / Archetype:**
   - Thêm cấu hình mới vào `pptx-hpds/libraries/` theo đúng schema YAML hiện có và chạy lại `tests/test_hpds_suite.py` để xác nhận không vi phạm quy tắc tương phản hay chống lặp layout.
