# Antigravity WorkSpace Kit

Bộ đóng gói toàn bộ **Global Skills**, **Workspace Skills**, **Rules (`AGENTS.md`, `GEMINI.md`)**, và **Plugins/MCP Manifest** của Antigravity (không chứa mã nguồn dự án và không chứa API key/token).

## Cấu trúc thư mục
- `global/skills/`: Các skill dùng chung cho mọi dự án (cài vào `~/.gemini/config/skills/`).
- `workspace/`: Bộ quy tắc (`AGENTS.md`, `GEMINI.md`, `.specify/memory/constitution.md`) và `.agents/skills/` đặc thù cho workspace.
- `plugins_manifest.json`: Danh sách các plugin Marketplace và MCP server đang sử dụng.
- `install.ps1`: Script cài đặt 1 chạm trên Windows.
- `BOOTSTRAP_PROMPT.md`: Prompt mẫu để dán vào Antigravity trên máy mới nhằm tự động hóa toàn bộ quá trình cài đặt.

## Cách cài đặt thủ công trên máy mới (Windows)
```powershell
git clone https://github.com/H-ngia/AntigravityWorkSpace.git "$HOME\antigravity-kit"
cd "$HOME\antigravity-kit"

# Chỉ cài Global Skills:
.\install.ps1

# Hoặc cài cả Global Skills + Workspace Rules & Skills vào thư mục dự án:
.\install.ps1 -TargetWorkspace "D:\Path\To\YourWorkspace"
```
