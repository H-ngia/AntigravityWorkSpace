---
name: checkformat
description: >-
  Kiểm toán toàn diện tệp Word (.docx) và chuỗi đồ thị báo cáo để phát hiện mọi công thức toán học,
  ký hiệu LaTeX thô ($...$, \eta, \omega) hoặc giả mã (K_T, eta0, delta KT, k-omega, P_D, Y = 0)
  chưa được chuyển sang native Word OMML (<m:oMath>), đồng thời tự động biên dịch và chuyển đổi lại
  sang Equation chuẩn (giữ nguyên định dạng, tab-stop LOF/LOT và chữ trắng bảng #800000).
  Kích hoạt khi người dùng gõ /checkformat, "check equation docx", "kiểm tra công thức chưa chuyển",
  "convert docx math to equation", hoặc trước khi hoàn tất bước kiểm định DOCX/PDF.
---

# DOCX Format & Equation Auditor / OMML Re-Converter (`/checkformat`)

Skill chuẩn hóa quy trình kiểm toán và tự động chuyển đổi lại mọi biểu thức toán học bị sót trong tệp `.docx` (bao gồm cả Body, Table, Caption, Header/Footer, Footnote, LOF và LOT) sang native Word Equation (`<m:oMath>`), kết hợp kiểm tra an toàn đồ thị PNG.

## 1. Khi nào sử dụng
- Trước khi bàn giao mọi báo cáo `.docx` / `.pdf` sinh bởi `common_docx_formatter.py` (đặc biệt để xử lý LOF/LOT hoặc các bảng/heading phức tạp).
- Khi kiểm tra một tệp `.docx` có sẵn hoặc chỉnh sửa thủ công bị sót LaTeX thô (`$...$`), ký tự Hy Lạp rời, hoặc biến ký hiệu dạng văn bản thường (`KT`, `eta0`, `y+`, `rho = ...`).

## 2. Lệnh thực thi chuẩn

### Bước 1: Kiểm toán phát hiện lỗi (`--check`)
```bash
python .agents/skills/checkformat/scripts/check_docx_format.py "<duong_dan_file.docx>" --check
```
- Thoát mã `0` (`PASSED: True`) khi `issue_count == 0`.
- Báo cáo chi tiết vị trí XML (`Para#...`, `Table(row, col)`), phân loại (`RAW_TEX_DELIM`, `RAW_TEX_CMD`, `PSEUDO_MATH`, `PLAIN_VAR`, `PLAIN_GREEK`) và ngữ cảnh cụ thể. Tự động bỏ qua khối mã nguồn (`Consolas`, `Source Code`), đường dẫn tệp và tiêu đề ấn phẩm trong mục Tài liệu tham khảo.

### Bước 2: Tự động chuyển đổi lại sang Word OMML & tái xuất PDF (`--fix`)
```bash
python .agents/skills/checkformat/scripts/check_docx_format.py "<duong_dan_file.docx>" --fix --export-pdf
```
- Hợp nhất các `<w:r>` liền kề cùng định dạng để tránh Word cắt rời dấu `$...$`.
- Biên dịch hàng loạt biểu thức sang `<m:oMath>` qua `pandoc --from=markdown+tex_math_dollars --to=docx`.
- Bảo toàn tuyệt đối màu chữ trắng (`#FFFFFF`) cho công thức nằm trong ô header bảng `#800000`, phông `Cambria Math`, cỡ chữ đồng bộ và dot-leader/tab-stop trong LOF/LOT.
- Tự động chạy lại `--check` sau chuyển đổi và xuất PDF mới qua Word COM nếu có cờ `--export-pdf`.

### Bước 3: Kiểm định chéo đồ thị & PDF đầu ra
- Mở ảnh PNG đồ thị Matplotlib bằng `read_file` để xác nhận không có ký hiệu `$` hoặc biến cụt do shell interpolation.
- Quét PDF đầu ra bằng PyMuPDF xác nhận 0 lỗi LaTeX thô và mở trang PNG kiểm tra trực quan LOF/LOT/Bảng/Hình.
