---
name: update-workspace
description: Đọc VERSION_UPGRADE.md để xác định thư mục phiên bản PROPCON chính thức đang hoạt động (hiện tại là PROPCON 2.5 tại g:\My Drive\PROPCON2.5), tự động chuyển hướng mọi thao tác khỏi các bản đóng băng (PROPCON2.2) và điều phối quy trình nâng cấp phiên bản mới khi được yêu cầu. Kích hoạt khi người dùng gõ /update-workspace, "chuyển sang phiên bản mới", hoặc khi khởi động phiên làm việc cần xác minh workspace chính thức.
---

# QUY TRÌNH ĐỊNH TUYẾN & NÂNG CẤP WORKSPACE (`/update-workspace`)

1. **Đọc tệp định tuyến chuẩn:**
   - Mở `VERSION_UPGRADE.md` tại thư mục gốc dự án để lấy `ACTIVE VERSION` và `ACTIVE WORKSPACE` (hiện tại: **`PROPCON 2.5`** — `g:\My Drive\PROPCON2.5`).
2. **Kiểm tra & Chuyển hướng (Auto-Redirect):**
   - Nếu đường dẫn làm việc hiện tại hoặc bất kỳ tham chiếu nào đang trỏ về bản cũ đã đóng băng (như `PROPCON2.2` hoặc `PROPCON2.1`), **lập tức chuyển hướng** toàn bộ thao tác đọc/ghi tệp, chạy lệnh Python và kiểm thử sang `ACTIVE WORKSPACE` (`g:\My Drive\PROPCON2.5`).
   - Tuyệt đối không chỉnh sửa mã nguồn trong các thư mục `FROZEN`.
3. **Nâng cấp lên phiên bản tiếp theo (khi người dùng yêu cầu):**
   - Thực hiện đúng quy trình 4 bước trong `VERSION_UPGRADE.md` Mục 3:
     1. Đóng băng bản hiện tại (sao lưu sạch không `Result/`, kèm các dự án vệ tinh).
     2. Đồng bộ mã hiệu và đường dẫn cứng sang thư mục phiên bản mới (giữ nguyên `.ai-memory.toml` nếu dùng chung kho trí nhớ).
     3. Chạy Smoke Test import & `py_compile`.
     4. Cập nhật `ACTIVE VERSION` và `ACTIVE WORKSPACE` trong `VERSION_UPGRADE.md`, `AGENTS.md` (Mục 1.2) và `GEMINI.md`.
