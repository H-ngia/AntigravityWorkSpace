# PROPCON 2.5 — Project Constitution (Spec-Kit Governance)

> **Đồng bộ từ:** `AGENTS.md` (Strict Architecture Preservation Policy & Memory Governance)  
> **Phạm vi:** Toàn bộ các đặc tả (`spec.md`), kế hoạch (`plan.md`), và danh sách tác vụ (`tasks.md`) được tạo bởi `github/spec-kit` trong `PROPCON2.5`.

---

## Nguyên tắc I — Bảo toàn kiến trúc tối thượng (Preserve First, Upgrade Only)
- Ưu tiên tuyệt đối việc bảo toàn kiến trúc, cấu trúc thư mục, module (`bemt/`, `geometry/`, `cad/`, `mesh/`, `airfoil/`, `session/`, `viewer/`), API, interfaces và hành vi hiện có.
- Chỉ thực hiện nâng cấp tương thích (additive changes); nghiêm cấm tự ý viết lại từ đầu, đổi signature hoặc xóa mã nguồn cũ khi chưa có phê duyệt rõ ràng từ người dùng.

## Nguyên tắc II — Ngôn ngữ & Tài liệu chuẩn mực
- Mọi giao tiếp, giải thích, lập kế hoạch và báo cáo cho người dùng bắt buộc bằng **tiếng Việt** (giữ nguyên định danh code, lệnh CLI và thuật ngữ kỹ thuật cần thiết).
- Mọi báo cáo xuất bản DOCX/PDF phải tuân thủ **AGENTS.md Mục 11** (Pandoc OMML + Word COM + Humanizer, bảng màu `#800000`, caption đặt bên dưới).
- Mọi sơ đồ khoa học phải tuân thủ **AGENTS.md Mục 13** (Zero-Overlap, Halo Padding, kiểm định thị giác).

## Nguyên tắc III — Quy trình Spec-Driven Development (SDD) kết hợp Memory-First
1. Trước khi lập `spec.md` hoặc `plan.md`, phải truy xuất ngữ cảnh từ `AGENTS.md`, `PROGRESS.md` và hệ thống `ai-memory` (nếu có).
2. Không đề xuất lại các phương án đã bị đánh dấu `REJECTED` trong Decision Log.
3. Mọi tính năng mới phải đi qua đầy đủ: `/speckit.specify` $\to$ `/speckit.plan` $\to$ `/speckit.tasks` $\to$ kiểm thử thực tế trước khi đánh dấu hoàn thành.

## Nguyên tắc IV — Kiểm thử & Xác minh trung thực
- Không tuyên bố hoàn thành khi chưa chạy test thực tế trên mã nguồn và quan sát kết quả `PASS`.
- Mọi script kiểm thử độc lập lưu trong `test/`.
