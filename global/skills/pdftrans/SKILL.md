---
name: pdftrans
description: Quy trình dịch PDF Anh - Việt chuyên ngành kỹ thuật, bảo toàn nguyên vẹn bố cục 2 slide/trang, công thức toán học, bảng biểu và hình ảnh đồ họa trong G:\My Drive\DOC.
---

# Quy trình dịch PDF kỹ thuật Anh → Việt bảo toàn nguyên vẹn bố cục và công thức

Skill này cung cấp quy trình dịch thuật PDF chuyên ngành (Hàng không, Nhiệt động lực học, Kỹ thuật cơ khí) từ tiếng Anh sang tiếng Việt trên Antigravity Desktop.

## Mục tiêu & Nguyên tắc cốt lõi
1. **Chỉ dịch văn bản tự nhiên:** Không tóm tắt, diễn giải thêm, lược bỏ hay viết lại tài liệu.
2. **Bảo toàn công thức toán học 100%:** Giữ nguyên các ký hiệu vi phân, vector, ma trận, ký hiệu Hy Lạp ($\gamma, \eta, \tau$), số thứ tự phương trình (1.1, 1.2) và font toán học (`Euclid`, `Symbol`, `MathType`).
3. **Bảo toàn bố cục & đồ họa:** Giữ nguyên số trang, kích thước, hình ảnh raster, vector line art, bảng biểu và sơ đồ đồ thị.
4. **Không làm biến dạng văn bản:** Áp dụng cơ chế in-place text replacement với font tiếng Việt Unicode chuẩn (`Times New Roman` / `Arial`) và tự động điều chỉnh cỡ chữ (step-down) chống tràn lề.

## Cấu trúc thư mục
- **Nguồn:** `G:\My Drive\DOC`
- **Bản dịch tiếng Việt:** `G:\My Drive\DOC\_translated` (đặt tên `TenFile_goc_VI.pdf`, tự động đánh số tăng dần nếu trùng tên).
- **Báo cáo QA:** `G:\My Drive\DOC\_qa_reports` (`TenFile_goc_QA.md`).
- **Thất bại / Cần kiểm tra:** `G:\My Drive\DOC\_failed` (`TenFile_goc_error.txt`).
- **Khu vực làm việc tạm:** `G:\My Drive\DOC\_work` (tự động dọn dẹp hoặc lưu tạm theo từng tài liệu).

## Cách kích hoạt & Câu lệnh sử dụng

### 1. Câu lệnh tự động toàn bộ thư mục:
```text
Dịch các PDF tiếng Anh trong G:\My Drive\DOC sang tiếng Việt, giữ nguyên công thức, hình ảnh, bảng biểu và bố cục; lưu kết quả vào _translated và báo cáo QA vào _qa_reports.
```

### 2. Thực thi qua Terminal / Python:
```powershell
python "C:\Users\PC\.gemini\config\skills\pdftrans\scripts\batch_translate.py" "G:\My Drive\DOC"
```

## Các script tích hợp
- `pdftrans.py`: Trích xuất tách biệt cụm dòng văn bản và các phần tử toán học, thực hiện in-place redaction và re-rendering bằng PyMuPDF.
- `verify.py`: Tự động kiểm tra số trang, kích thước, số lượng hình ảnh, font tiếng Việt và chồng lấn văn bản.
- `qa_report.py`: Sinh báo cáo QA chi tiết chuẩn Markdown theo 5 mục đánh giá.
- `batch_translate.py`: Điều phối tự động toàn bộ quy trình, kiểm tra an toàn, bảo vệ file nguồn và chống ghi đè.
