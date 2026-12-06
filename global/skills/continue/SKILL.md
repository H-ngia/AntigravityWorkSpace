---
name: continue
description: >-
  Khôi phục trạng thái và tiếp tục công việc bị gián đoạn (do hết quota, token, timeout, lỗi thực thi hoặc chuyển phiên).
  Kích hoạt khi người dùng nhập /continue, "tiếp tục", "continue", "resume", hoặc khi bắt đầu một phiên làm việc mới
  cần khôi phục ngữ cảnh dự án từ PROGRESS.md và AGENTS.md.
---

# Quy Trình Khôi Phục & Tiếp Tục Công Việc Bị Gián Đoạn (`/continue`)

Skill này cung cấp quy trình chuẩn hóa và có tính cưỡng chế giúp Agent khôi phục chính xác trạng thái dự án, tái hiện ngữ cảnh kỹ thuật và tiếp tục thực hiện công việc đang dang dở sau khi bị gián đoạn (do hết quota, token, timeout, lỗi công cụ, lỗi thực thi hoặc chuyển giao giữa các phiên làm việc).

Quy trình này tuân thủ nghiêm ngặt **Mục 10 (Cơ chế lưu tiến độ và khôi phục công việc)** và **Mục 1-8** của file quy chế `AGENTS.md` tại thư mục gốc dự án PROPCON.

---

## 1. Nguyên Tắc Cốt Lõi Khi Thực Hiện `/continue`

1. **Khôi phục thực tế, không suy đoán:** Luôn kiểm tra đối chiếu trực tiếp giữa tài liệu tiến độ (`PROGRESS.md`) và trạng thái tệp thực tế trên đĩa. Không dựa vào trí nhớ mơ hồ hay tự suy diễn.
2. **Không làm lại phần đã xong:** Bỏ qua các bước đã hoàn thành và đã có kết quả xác minh; chỉ tiếp tục từ bước chưa hoàn thành gần nhất.
3. **Tuyệt đối bảo toàn kiến trúc & dữ liệu:** Giữ nguyên vẹn cấu trúc module, thuật toán, mô hình vật lý, công thức và ranh giới an toàn theo `AGENTS.md`. Tuyệt đối không tự ý refactor, hoàn nguyên hoặc viết lại từ đầu.
4. **Hành động thực chất, không dừng ở kế hoạch:** Tiếp tục triển khai thực tế (viết code, debug, chạy test, hoàn thiện tài liệu) cho đến khi hoàn thành mục tiêu hoặc gặp điểm chặn cần người dùng phê duyệt; **không dừng lại ở việc chỉ lập kế hoạch suông rồi kết thúc turn**.
5. **Cập nhật tiến độ định kỳ:** Cập nhật `PROGRESS.md` tại các mốc quan trọng và trước khi kết thúc phiên làm việc.

---

## 2. Quy Trình 9 Bước Bắt Buộc Khi Kích Hoạt `/continue`

Khi người dùng nhập lệnh `/continue` (hoặc các yêu cầu tiếp tục tương đương), Agent bắt buộc thực hiện tuần tự 9 bước sau:

### Bước 1: Đọc Quy Chế Quản Trị & File Tiến Độ
- Đọc kỹ `AGENTS.md` tại thư mục gốc dự án để nắm rõ các quy tắc cốt lõi, thứ tự ưu tiên và quy chuẩn lưu trữ tài liệu/code.
- Đọc `PROGRESS.md` tại thư mục gốc dự án để xác định:
  - Mục tiêu ban đầu của nhiệm vụ và phạm vi công việc.
  - Các phần đã hoàn thành, phần đang làm dở, và việc chưa bắt đầu.
  - Hướng dẫn tiếp tục dành cho Agent tiếp theo.
- *Nếu chưa có `PROGRESS.md`:* Xem lại lịch sử hội thoại gần nhất và kiểm tra cây thư mục dự án để xác định ngữ cảnh. Không tự bịa ra những việc đã làm. Nếu không đủ dữ liệu để tái lập tiến độ an toàn, dừng lại và hỏi người dùng.

### Bước 2: Kiểm Tra Trạng Thái Thực Tế Trên Đĩa
- Kiểm tra các file mã nguồn, tài liệu, kết quả tính toán hoặc test script đã tạo/sửa đổi gần nhất xem chúng có tồn tại và còn nguyên vẹn trên đĩa hay không.
- Kiểm tra lịch sử log thực thi gần nhất (trong `logs/`, terminal output hoặc file kết quả).
- Kiểm tra kết quả kiểm thử thực tế (unit test, test verification scripts trong `test/`) để xác định trạng thái thực của hệ thống.

### Bước 3: Đối Chiếu Tiến Độ & Xác Minh Thực Tế
- Đối chiếu chi tiết thông tin trong `PROGRESS.md` với hiện trạng mã nguồn thực tế:
  - Tệp nào đã được tạo và kiểm thử PASS?
  - Tệp nào đang viết dở, có lỗi cú pháp hoặc chưa kiểm thử?
  - Có sự sai lệch giữa thông tin tiến độ và tệp thực tế không?
- **Quy tắc vàng:** Không tin tuyệt đối vào `PROGRESS.md` nếu trạng thái file thực tế cho thấy thông tin đã lỗi thời. Lấy trạng thái thực tế của mã nguồn trên đĩa làm chân lý.

### Bước 4: Định Vị Điểm Bắt Đầu Tiếp Tục
- Xác định chính xác bước chưa hoàn thành gần nhất.
- Bỏ qua toàn bộ các phần việc đã hoàn thành và đã được kiểm chứng đạt yêu cầu.
- Lên danh sách các tệp cần chỉnh sửa/tạo mới tiếp theo và các điều kiện tiên quyết cần đáp ứng.

### Bước 5: Bảo Toàn Kiến Trúc, Thuật Toán & Công Thức
- Giữ nguyên các interfaces, public API, data contracts, luồng dữ liệu và quy ước đã thống nhất.
- Không tự ý thay đổi kiến trúc, thuật toán, mô hình vật lý hoặc công thức để "thuận tiện cho việc tiếp tục".
- Tuyệt đối không xóa code cũ hoặc hoàn nguyên file chỉ vì không rõ chúng được tạo trong phiên làm việc nào.

### Bước 6: Xử Lý Xung Đột & Điểm Chặn Quyết Định
- Dừng lại ngay lập tức và hỏi người dùng khi gặp:
  - Thay đổi không rõ nguồn gốc hoặc có xung đột mã nguồn.
  - File bị lỗi hỏng bất thường không rõ nguyên nhân.
  - Bước tiếp theo đòi hỏi thay đổi kiến trúc, công thức, thư viện phụ thuộc cốt lõi hoặc các quyết định chưa được phê duyệt.
- Trình bày rõ ràng vấn đề, nêu các phương án xử lý khả thi kèm phân tích rủi ro, và chờ chỉ đạo trước khi tiến hành.

### Bước 7: Triển Khai Thực Hiện Thực Tế
- Bắt tay trực tiếp vào thực hiện phần việc dang dở (không chỉ lập danh sách việc cần làm rồi dừng):
  - Viết tiếp mã nguồn, bổ sung hàm/module còn thiếu.
  - Sửa lỗi hoặc xử lý ngoại lệ đang tồn đọng.
  - Chạy script kiểm thử độc lập (lưu tại `test/` theo Mục 7 của `AGENTS.md`).
- Tiếp tục thực hiện liên tục cho đến khi hoàn thành mục tiêu nhiệm vụ hoặc gặp điểm chặn cần người dùng quyết định.

### Bước 8: Cập Nhật `PROGRESS.md`
- Cập nhật `PROGRESS.md` tại các mốc quan trọng (hoàn thành giai đoạn, sửa lỗi quan trọng, sau khi test PASS) và trước khi kết thúc phiên:
  - Phản ánh đúng 7 mục thông tin bắt buộc theo Mục 10.3 của `AGENTS.md` (Thông tin nhiệm vụ, Trạng thái hiện tại, Các file đã tạo/sửa, Kết quả thực hiện, Công việc còn dang dở, Hướng dẫn tiếp tục, Thời điểm và lý do cập nhật).
  - Không tự ước lượng tỷ lệ % hoàn thành nếu không có cơ sở đánh giá thực tế.
  - Tuyệt đối không ghi API key, token, mật khẩu hoặc dữ liệu bí mật vào file tiến độ.

### Bước 9: Báo Cáo Ngắn Gọn Kết Quả
- Báo cáo xúc tích cho người dùng:
  1. Điểm bắt đầu tiếp tục đã xác định và lý do.
  2. Các công việc cụ thể đã triển khai và kết quả đạt được (kèm bằng chứng test thực tế).
  3. Trạng thái hiện tại của `PROGRESS.md`.
  4. Công việc còn dang dở và bước tiếp theo.

---

## 3. Xử Lý Các Tình Huống Đặc Biệt (Edge Cases)

| Tình Huống | Hành Động Bắt Buộc |
|---|---|
| **Chưa có `PROGRESS.md`** | Kiểm tra lịch sử hội thoại gần nhất và mã nguồn thực tế để tái lập ngữ cảnh. Tạo mới `PROGRESS.md` tại gốc dự án theo cấu trúc chuẩn 7 mục quy định tại Mục 10.3 của `AGENTS.md` trước khi tiến hành công việc tiếp theo. Nếu thiếu thông tin, hỏi người dùng. |
| **`PROGRESS.md` xung đột với thực tế** | Lấy hiện trạng mã nguồn trên đĩa làm căn cứ tối cao. Cập nhật lại `PROGRESS.md` cho khớp chính xác với thực tế và thông báo rõ sự sai lệch cho người dùng. |
| **Hết Quota / Ngắt kết nối giữa chừng** | Nếu Agent còn khả năng thực thi trước khi phiên dừng, lập tức lưu trạng thái dở dang vào `PROGRESS.md`. Khi phiên mới bắt đầu, lệnh `/continue` sẽ đọc file này để tiếp tục mượt mà. |
| **Phát hiện file lạ hoặc thay đổi ngoài phạm vi** | Không tự ý xóa hoặc hoàn nguyên (revert); dừng lại và hỏi người dùng để xác nhận nguồn gốc của thay đổi. |

---

## 4. Giới Hạn Kỹ Thuật Quan Trọng

> [!WARNING]
> - Skill `/continue` chỉ có thể kích hoạt và vận hành khi Agent **nhận được prompt từ người dùng** (gõ `/continue` trong giao diện chat) và môi trường runtime cho phép gửi yêu cầu.
> - Skill **không thể tự động đánh thức Agent** khi không có sự tương tác của người dùng.
> - Skill **không thể vượt qua các giới hạn hệ thống** (quota API bị khóa hoàn toàn, hết token cứng, hoặc phiên làm việc đã bị nền tảng ngắt kết nối hoàn toàn).
