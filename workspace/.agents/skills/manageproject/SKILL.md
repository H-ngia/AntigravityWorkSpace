---
name: manageproject
description: Kiểm tra, phân loại và dọn dẹp các tệp phát sinh ngoài thư mục gốc PROPCON2.5 về đúng thư mục chức năng (Result/, test/assets/, Document/) đồng thời bảo toàn tuyệt đối các tệp cốt lõi (main.py, pipeline.py, native_excel.xlsx, các file .md quy định, .gitignore, .ai-memory.toml). Kích hoạt khi người dùng gõ /manageproject, "dọn dẹp thư mục", "sắp xếp lại project".
---

# QUY TRÌNH DỌN DẸP & QUẢN LÝ THƯ MỤC GỐC (`/manageproject`)

1. **Quét danh sách tệp tại thư mục gốc `PROPCON2.5/`** (chỉ xét các tệp cấp 1, không đụng vào thư mục con).
2. **Áp dụng Danh sách Trắng (Whitelist — Tuyệt đối không di chuyển):**
   - `main.py`, `pipeline.py`, `native_excel.xlsx`
   - `AGENTS.md`, `FUTUREPLAN.md`, `GEMINI.md`, `HANDOFF.md`, `PROGRESS.md`, `README.md`, `REPORT_TEMPLATES.md`, `SESSION_REGISTRY.md`, `SESSION_STATE.md`, `TASK_STATE.md`, `VERSION_UPGRADE.md`
   - `.gitignore`, `.ai-memory.toml`
3. **Phân loại & Di chuyển an toàn (không ghi đè nếu trùng tên):**
   - `*.dat.h5`, `*.cas.h5`, `*.flprj`, `*.out`, `*.trn`, `dx11`, `plot.log` $\to$ `Result/Fluent/Misc_Root_Cleanup/`
   - `*.png`, `*.jpg` $\to$ `test/assets/root_cleanup_images/`
   - `*.step`, `*.stp`, `*.igs`, `*.iges` $\to$ `test/assets/root_cleanup_step/`
   - `test_*.*`, `trace_*.*`, `*.log`, `*.txt`, `*.docx`, `*.pdf`, `*.xlsx` (ngoài whitelist) $\to$ `test/assets/root_cleanup_misc/`
4. **Báo cáo kết quả:** Liệt kê số lượng tệp đã di chuyển theo từng nhóm và xác nhận thư mục gốc chỉ còn lại các tệp trong Whitelist.
