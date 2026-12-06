# 05. Mandatory Design Alignment Workflow (`/pptx-align`)

Mọi yêu cầu tạo slide (kể cả Auto Mode) đều bắt buộc qua 6 pha:
1. **Phase A — Content Analysis:** Xác định mục tiêu, đối tượng, số slide, mạch nội dung.
2. **Phase B — Style Agreement:** Auto (1 lựa chọn tối ưu + lý do) hoặc Suggest (3 lựa chọn khác biệt hoàn toàn về family, palette, typography, texture).
3. **Phase C — Consistency Mode Agreement (Bắt buộc hỏi người dùng):** `Strict`, `Adaptive`, `Creative`, hoặc `Custom`.
4. **Phase D — Slide Design Proposal:** Thống nhất cấu trúc slide mẫu đại diện.
5. **Phase E — Content Flow Agreement:** Duyệt danh sách từng slide và archetype.
6. **Phase F — Final Design Approval:** Khóa `hpds_spec.yaml` + `design_spec.md` + `spec_lock.md` trước khi chạy `/pptx-build`.
