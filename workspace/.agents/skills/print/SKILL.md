---
name: print
description: >-
  Tự động in tài liệu, văn bản, báo cáo kỹ thuật và hình ảnh trực tiếp ra máy in vật lý
  Brother DCP-L3551CDW series (kết nối mạng 192.168.1.123). Tự động kích hoạt khi người dùng
  yêu cầu in tệp, in tài liệu, print document hoặc xuất bản in giấy. Mặc định in 2 mặt (Duplex)
  và tự động nhận diện Màu (Color), tự động thực thi ngay lập tức mà không cần hỏi xác nhận lại.
---

# Physical Printing Skill — Brother DCP-L3551CDW

Skill chuyên trách điều phối và gửi lệnh in ấn tự động trực tiếp ra máy in vật lý của văn phòng: **Brother DCP-L3551CDW series**.

---

## 1. Cấu hình phần cứng đích & Mặc định hệ thống

* **Máy in:** `Brother DCP-L3551CDW series`
* **Địa chỉ IP / Mạng:** `192.168.1.123` (Port 515 / 9100)
* **Tên thiết bị mạng:** `BRWDCE9942490A9`
* **Cấu hình mặc định bắt buộc:**
  * **Số mặt in:** **2 mặt (Duplex)** — lật cạnh dài (Long-edge binding).
  * **Chế độ màu:** **Tự động nhận diện Màu (Color)**.
  * **Quy tắc tương tác:** **Thực thi ngay lập tức mà không cần hỏi lại người dùng**. Chỉ thay đổi sang 1 mặt (Simplex) hoặc Trắng đen (Monochrome) khi người dùng chủ động nêu rõ trong câu lệnh.

---

## 2. Khi nào kích hoạt Skill

Kích hoạt ngay khi người dùng đưa ra các câu lệnh như:
* *"In tệp này ra máy in"*
* *"In tài liệu này"*
* *"In file report.docx / report.pdf"*
* *"Print this document"*
* *"In cho tôi 2 bản"*
* *"In trang 1 đến 5"*
* Hoặc khi người dùng yêu cầu in kèm tệp tin cụ thể.

---

## 3. Cách thức thực thi

Khi người dùng yêu cầu in, Agent xác định đường dẫn tệp (file path) và gọi trực tiếp script điều phối qua công cụ `run_command`:

```powershell
python ".agents/skills/print/scripts/print_dispatcher.py" --file "<đường_dẫn_tệp>"
```

### Các tùy chọn nâng cao (chỉ sử dụng khi người dùng yêu cầu cụ thể):
* **In 1 mặt:** `--duplex simplex` (mặc định là `duplex`)
* **In trắng đen:** `--color mono` (mặc định là `color`)
* **In số lượng bản:** `--copies <N>` (ví dụ: `--copies 2`)
* **In khoảng trang:** `--pages <trang>` (ví dụ: `--pages 1-5`)
* **Kiểm tra trạng thái máy in:** `--check-only`

---

## 4. Các định dạng tệp được hỗ trợ & Cơ chế xử lý

| Định dạng | Engine in ngầm | Ghi chú kỹ thuật |
| :--- | :--- | :--- |
| **PDF (`.pdf`)** | `Word COM Native / PDF-XChange Editor` | Tự động dò tìm tệp DOCX gốc tương ứng (trong cùng thư mục hoặc thư mục `doc/` anh em) để in trực tiếp qua Microsoft Word COM Engine (Background=False), bảo đảm độ nét vector, chuẩn duplex, chống tranh chấp hàng đợi khi in nhiều tệp liên tiếp. Fallback qua `PDFXEdit.exe /printto` có bộ đệm an toàn. |
| **Word (`.docx`, `.doc`)** | `Microsoft Word COM Automation` | Điều khiển `Word.Application` ngầm qua `win32com.client`, tự động căn chỉnh lề và ngắt trang trước khi in. |
| **Excel (`.xlsx`, `.xls`)** | `Microsoft Excel COM Automation` | Điều khiển `Excel.Application` ngầm, in theo vùng in (Print Area) của bảng tính. |
| **Hình ảnh (`.png`, `.jpg`, `.jpeg`, `.bmp`)** | `Word COM / ShellExecute` | Tự động định vị căn giữa trên khổ giấy A4 chuẩn, giữ nguyên độ phân giải. |
| **Text & Markdown (`.txt`, `.md`)** | `Word COM / Notepad` | Mở và in theo định dạng văn bản chuẩn. |

---

## 5. Quy trình 3 bước của Agent khi nhận lệnh in

1. **Xác định tệp nguồn:** Kiểm tra tệp người dùng chỉ định có tồn tại trên đĩa không. Nếu người dùng chỉ nói "in file vừa tạo" hoặc "in báo cáo vừa rồi", Agent tự động lấy đường dẫn tệp đã tạo/chỉnh sửa gần nhất trong phiên.
2. **Thực thi script:** Gọi lệnh `python ".agents/skills/print/scripts/print_dispatcher.py" --file "<path>"` (kèm tham số nếu người dùng có yêu cầu đặc thù).
3. **Báo cáo kết quả:** Thông báo cho người dùng rằng lệnh in đã được gửi thành công tới máy in `Brother DCP-L3551CDW series` (kèm số job đang xử lý trong Spooler).
