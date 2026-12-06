# Bootstrap Prompt cho Antigravity trên máy mới

Hãy mở Antigravity trên máy mới (tại thư mục workspace bạn muốn dùng) và dán toàn bộ đoạn prompt dưới đây:

```text
Hãy giúp tôi thiết lập lại toàn bộ môi trường Antigravity (Skills, Rules, Plugins, MCP) giống hệt máy gốc từ repo GitHub: https://github.com/H-ngia/AntigravityWorkSpace

Thực hiện tuần tự các bước sau:
1. Clone repo `https://github.com/H-ngia/AntigravityWorkSpace.git` về thư mục `$HOME\antigravity-kit` (nếu đã có thì `git pull` bản mới nhất).
2. Chạy script `install.ps1` trong `$HOME\antigravity-kit` với tham số `-TargetWorkspace` trỏ tới thư mục workspace hiện tại của tôi để cài đặt toàn bộ `global/skills` vào `~/.gemini/config/skills/` và `workspace` (`AGENTS.md`, `GEMINI.md`, `.agents/skills/`) vào workspace hiện tại.
3. Đọc file `plugins_manifest.json` trong `$HOME\antigravity-kit`:
   - Kiểm tra xem máy hiện tại đã cài đủ các plugin trong danh sách chưa; với những plugin còn thiếu, hãy dùng `search_marketplace` để gợi ý thẻ cài đặt (`<plugin-card>`) cho tôi bấm cài.
   - Liệt kê các MCP server (`notebooklm`, `ai-memory`) và nhắc tôi các bước đăng nhập/cấu hình lại tài khoản nếu cần.
4. Kiểm tra lại số lượng skill đã cài ở cả Global và Workspace, xác nhận `AGENTS.md` và `GEMINI.md` đã có mặt, và báo cáo kết quả hoàn tất bằng tiếng Việt.
```
