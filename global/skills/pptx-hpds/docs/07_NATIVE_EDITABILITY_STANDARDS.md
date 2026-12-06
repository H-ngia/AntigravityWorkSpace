# 07. Native Editability Standards

## Quy chuẩn bắt buộc
1. **Text:** Phải là `<a:t>` runs trong `<p:sp>`. Không rasterize chữ thành ảnh.
2. **Decorative Textures:** Đóng gói trong `<p:grpSp>` gồm các shape vector độc lập (cho phép ungroup, di chuyển, đổi màu, xóa).
3. **Charts & Tables:** Dùng native `<c:chart>` (chỉnh được bảng số liệu Excel) và `<a:tbl>`.
4. **Raster Assets (CFD contour, ảnh chụp):** Đặt trong khung riêng `<p:pic>`, chiếm diện tích giới hạn, không dùng làm nền phẳng toàn slide.
5. **Cấm tuyệt đối:** One-slide-one-image, full-slide rasterization, PDF-to-image slide exports.

Kiểm chứng tự động bằng:
`python validators/editability_validator.py <deck.pptx>`
