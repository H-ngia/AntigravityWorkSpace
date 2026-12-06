---
name: watchdog
description: >-
  Hệ thống giám sát nhịp tim (heartbeat), phát hiện treo/kẹt (hang detection), tự động phục hồi (auto-recovery)
  và quản lý checkpoint cho các tiến trình tính toán dài hạn (ANSYS Fluent CFD, batch meshing, multi-RPM sweeps, solver GPU/CPU).
  Cho phép người dùng tùy biến linh hoạt chu kỳ theo dõi (ví dụ: 5 phút, 10 phút, 15 phút). Kích hoạt khi người dùng gõ
  /watchdog, "giám sát tiến trình", "watchdog 5p", "watchdog 10p", "watchdog 15p", "treo solver", "tiến trình kẹt",
  hoặc khi chạy các bài toán mô phỏng tham số đa mốc.
---

# Watchdog Supervisor: Giám Sát Tiến Trình, Chống Treo/Kẹt & Tự Phục Hồi Mô Phỏng

Skill này chuẩn hóa kiến trúc giám sát tiến trình tính toán khoa học dài hạn chạy ngầm (chủ đạo là ANSYS Fluent CFD, Fluent Meshing, batch solver và các vòng quét tham số multi-RPM/multi-J). Hệ thống bảo đảm tính tự động hóa hoàn toàn, phát hiện sớm các hiện tượng deadlock/treo solver, tự động khắc phục sự cố, chống nghẽn đĩa và tuyệt đối trung thực về số liệu (zero fabricated data).

---

## 1. Triết Lý Hoạt Động & 4 Trụ Cột Cốt Lõi

1. **Giám sát Không Xâm Lấn (Non-invasive Heartbeat Monitoring):**
   - Bộ giám sát hoạt động như một tiến trình cha độc lập, không can thiệp làm chậm luồng giải thuật toán của bộ giải.
   - Định kỳ lấy mẫu trạng thái (`proc.poll()`) và quét tệp nhật ký transcript (`.trn`, `.log`) để kiểm tra số bước lặp (iterations) mới hoàn thành.

2. **Phát Hiện Treo Sớm (Hang & Stall Detection):**
   - Tiến trình vẫn tồn tại trong hệ điều hành (`PID` còn sống) không đồng nghĩa với việc đang tính toán. Nếu sau một khoảng thời gian quy định (`hang_timeout`) mà số bước lặp không tăng, Watchdog lập tức gắn cờ `STALLED` để xử lý, không để bộ giải chiếm dụng tài nguyên vô ích.

3. **Tự Động Phục Hồi & Dọn Dẹp An Toàn (Graceful Recovery):**
   - Khi phát hiện treo: Thực hiện ngắt tiến trình (`proc.terminate()`), chờ 5 giây dọn dẹp bộ nhớ VRAM/RAM; nếu không phản hồi thì cưỡng chế dừng (`proc.kill()`).
   - Tự động xóa sạch các tệp khóa tạm thời (`cleanup-fluent-*.bat`, lock files).
   - Đọc bảng điểm đã hoàn thành từ `summary_sweep_results.json` để chạy tiếp các mốc còn lại (Checkpoint Continuation) mà không phải tính lại từ đầu.

4. **Triệt Tiêu Nghẽn I/O & Bảo Vệ Tệp Lưới Bất Biến:**
   - Tuyệt đối không ghi đè tệp `.cas.h5` dung lượng lớn giữa các mốc tính toán (ngăn chặn hiện tượng file lock trên Google Drive Desktop / Windows).
   - Chỉ nạp tệp tham số nhẹ `.set` và chỉ xuất tệp trường nghiệm `.dat.h5` cùng báo cáo lực vách `wall_forces_{rpm}rpm.txt`.

---

## 2. Các Chế Độ Chu Kỳ Theo Dõi (Configurable Monitoring Modes)

Người dùng có thể chỉ định chu kỳ theo dõi trực tiếp qua lệnh chat hoặc cờ CLI:

| Chế độ | Cú pháp kích hoạt | Chu kỳ báo cáo | Ngưỡng cảnh báo treo | Ứng dụng phù hợp |
| :--- | :--- | :---: | :---: | :--- |
| **Nhanh (5 phút)** | `/watchdog 5p` hoặc `--interval 5` | **5 phút** (300s) | **5 - 7 phút** | Quét đa mốc RPM nhanh (100 - 300 iters/mốc), test hội tụ ban đầu, phát hiện lỗi phân mảnh GPU |
| **Tiêu chuẩn (10 phút)** | `/watchdog 10p` hoặc `--interval 10` | **10 phút** (600s) | **10 - 12 phút** | Quá trình chia lưới thể tích Fluent Meshing 3M+ cells, tính toán 500 iters trên GPU |
| **Chuyên sâu (15 phút)** | `/watchdog 15p` hoặc `--interval 15` | **15 phút** (900s) | **15 - 20 phút** | Mốc hiệu chuẩn sâu (1.000 iters), bài toán quá độ (Transient/Sliding mesh), lưới lớn CPU |
| **Tùy biến** | `/watchdog <N>p` | **N phút** | **M phút** | Tùy biến theo yêu cầu cụ thể của người dùng |

---

## 3. Quy Trình 6 Bước Vận Hành Watchdog

### Bước 1: Khởi Tạo Môi Trường Thực Thi Sạch
- Thiết lập biến môi trường vượt rào cản phân quyền Windows UAC:
  ```python
  env = os.environ.copy()
  env["__COMPAT_LAYER"] = "RunAsInvoker"
  ```
- Sử dụng chế độ Single-Host Native GPU (`fluent 3ddp -gpu -g`), triệt tiêu cờ đa luồng CPU `-t12` khi đang giải trên GPU để tránh cảnh báo `Partition interface ratio exceeded 10%`.

### Bước 2: Vô Hiệu Hóa Tính Năng Autosave Gây Nghẽn Đĩa
- Trong tệp journal `.jou`, luôn chèn lệnh:
  ```tui
  /file/auto-save/data-frequency 0
  ```
  Chỉ ghi tệp kết quả một lần duy nhất khi hoàn tất số bước lặp của mốc.

### Bước 3: Lấy Mẫu Nhịp Tim & Theo Dõi Bước Lặp (Heartbeat Loop)
- Mẫu vòng lặp kiểm tra:
  ```python
  last_progress_time = time.time()
  last_iters = -1
  while proc.poll() is None:
      time.sleep(10)  # Chu kỳ kiểm tra ngắn 10 giây
      current_iters = parse_current_iteration(log_path)
      if current_iters > last_iters:
          last_iters = current_iters
          last_progress_time = time.time()
  ```

### Bước 4: Phát Tín Hiệu Báo Cáo Định Kỳ Theo Chu Kỳ Đã Chọn
- Cứ mỗi chu kỳ $N$ phút (ví dụ 5p, 10p, 15p), Watchdog xuất thông tin ra terminal:
  ```text
  [WATCHDOG HEARTBEAT] 5470 RPM running | Elapsed: 4.2 min | Progress: 380/500 iters (76%) | Last iter: 8s ago
  ```

### Bước 5: Kích Hoạt Xử Lý Khẩn Cấp Khi Phát Hiện Treo
- Nếu `time.time() - last_progress_time > hang_timeout`:
  ```python
  print(f"[WATCHDOG ALERT] Tiến trình {rpm} RPM không phản hồi trong {hang_timeout/60:.1f} phút! Tiến hành ngắt tiến trình...")
  proc.terminate()
  try:
      proc.wait(timeout=5)
  except subprocess.TimeoutExpired:
      proc.kill()
  # Chạy script cleanup nếu có
  clean_fluent_locks()
  ```

### Bước 6: Phục Hồi Checkpoint & Tự Động Giải Tiếp
- Ghi nhận trạng thái `FAILED` hoặc `HANG` cho mốc hiện tại.
- Tự động nạp lại tệp cấu hình sạch gần nhất và kích hoạt lại mốc bị lỗi hoặc chuyển tiếp sang mốc kế tiếp.

---

## 4. Bảng Tra Cứu Các Lỗi Phổ Biến & Giải Pháp Phục Hồi Tự Động

| Sự cố phát sinh | Dấu hiệu trong Log | Nguyên nhân kỹ thuật | Giải pháp Watchdog can thiệp |
| :--- | :--- | :--- | :--- |
| **Cảnh báo Partition Ratio > 10%** | `Detected partition interface ratio exceeded 10%` | Dùng cờ `-t12` đa luồng CPU kèm `-gpu` làm nghẽn bus PCIe | Chuyển ngay sang chế độ Single-Host GPU (`fluent 3ddp -gpu -g`) |
| **Khóa tệp đĩa ngầm (File Lock)** | `File ... not found` hoặc `Permission denied` | Ghi đè tệp `.cas.h5` 440MB bị Google Drive Desktop lock | Giữ nguyên `.cas.h5` gốc bất biến, chỉ ghi `.dat.h5` |
| **Lỗi Windows UAC Elevation** | `The requested operation requires elevation` | Cơ chế bảo mật UAC chặn spawn tiến trình con | Bổ sung `$env:__COMPAT_LAYER="RunAsInvoker"` |
| **Lỗi Scheme UTF-8 BOM** | `Error: invalid command "ufeff/f"` | PowerShell tạo file journal chứa UTF-8 BOM | Sử dụng Python ghi tệp với bảng mã UTF-8 thuần túy hoặc ASCII |
| **Lỗi Scheme Float Parse** | `invalid argument: "1.2"` | Lõi Scheme không tự ép kiểu string sang float | Ép kiểu dữ liệu về native Python float trong dictionary tham số |
| **Đảo dấu Lực đẩy / Mô-men** | Lực đẩy $F_z < 0$, mô-men ngược dấu | Thông số $mrf-ak = -1$ ở vùng chất lưu rotary bị sót | Thay thế đồng bộ $mrf-ak = +1$ trên toàn bộ các khối rotary |
| **Treo Solver / Deadlock** | Không có bước lặp mới sau $> 15$ phút | Tiến trình bị kẹt bộ nhớ hoặc dừng vô hạn | Gửi `proc.terminate()`, xóa lock, chạy lại từ checkpoint gần nhất |

---

## 5. Sử Dụng Kịch Bản Điều Phối Mẫu (`watchdog_runner.py`)

Kịch bản điều phối chuẩn hóa được cung cấp tại:
`scripts/watchdog_runner.py`

### Các lệnh chạy thông dụng:
```bash
# 1. Chạy giám sát với chu kỳ báo cáo 5 phút (cho test nhanh hoặc quét RPM)
python .agents/skills/watchdog/scripts/watchdog_runner.py --interval 5 --hang-timeout 7

# 2. Chạy giám sát với chu kỳ 10 phút (cho chia lưới Fluent Meshing 3M+ cells)
python .agents/skills/watchdog/scripts/watchdog_runner.py --interval 10 --hang-timeout 12

# 3. Chạy giám sát với chu kỳ 15 phút (cho mốc hiệu chuẩn sâu 1.000 iters)
python .agents/skills/watchdog/scripts/watchdog_runner.py --interval 15 --hang-timeout 20

# 4. Kiểm tra trạng thái và tiếp tục các mốc chưa chạy (Resume missing points)
python .agents/skills/watchdog/scripts/watchdog_runner.py --resume-missing
```


---

## 5. Nâng cấp Độ tin cậy Watchdog v2.0 (Cron-Based Heartbeat & Process-Tree Recovery)

1. **Cơ chế hẹn giờ báo cáo định kỳ không bị hủy ngang (`CronExpression`):**
   - **TUYỆT ĐỐI KHÔNG** dùng `TimerCondition="any"` khi theo dõi tác vụ dài hạn, vì mọi tin nhắn bổ sung của Người dùng sẽ âm thầm hủy bỏ timer và làm mất báo cáo định kỳ.
   - Sử dụng **`schedule(CronExpression="*/N * * * *", IsDaemon=False, Prompt=...)`** (ví dụ `*/10 * * * *` cho chu kỳ 10 phút) để hệ thống đánh thức và báo cáo tiến độ đều đặn cho đến khi tác vụ hoàn tất, sau đó chủ động hủy lịch bằng `manage_task(Action="kill", TaskId=...)`.
   - Khi nhận bất kỳ tin nhắn mới nào từ Người dùng trong lúc tiến trình nền đang chạy, luôn kiểm tra `manage_task(Action="list")` để bảo đảm lịch Watchdog vẫn đang hoạt động.

2. **Phát hiện treo tại dấu nhắc lệnh (`Meshing>` / `>` prompt) & Lỗi sớm:**
   - Supervisor Python theo dõi file log phải quét các mẫu lỗi nghiêm trọng (`Error: Exception encountered in S_ExecuteTask`, `The surface meshing was not successful`, `fatal error`, `diverging`) mỗi 15 giây; nếu log đứng yên hoặc xuất hiện lỗi ở dấu nhắc `Meshing>` quá 60 giây, kết thúc ngay lập tức thay vì chờ hết timeout 1200s.
   - Mọi journal Fluent Meshing/Solver phải bọc trong `try ... finally` có lệnh thoát sạch (`exit()` / `os._exit(0)`).

3. **Dọn dẹp cây tiến trình (Windows Process-Tree Kill):**
   - Khi hủy hoặc phục hồi tiến trình bị treo trên Windows, bắt buộc dùng `taskkill /F /T /PID <pid>` (kèm dọn `fl_mpi*.exe`, `cx*.exe`, `SpaceClaim.exe` mồ côi nếu cần) để tránh tiến trình con khóa tài nguyên và làm treo các case kế tiếp.
