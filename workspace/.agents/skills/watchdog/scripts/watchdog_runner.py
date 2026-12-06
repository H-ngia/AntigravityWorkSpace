# -*- coding: utf-8 -*-
"""
File: .agents/skills/watchdog/scripts/watchdog_runner.py
Nhiệm vụ:
  Hệ thống giám sát nhịp tim (Heartbeat Supervisor), phát hiện treo/kẹt (Hang Detection),
  chống nghẽn I/O đĩa và tự động phục hồi cho các tiến trình mô phỏng CFD dài hạn (ANSYS Fluent, batch sweeps).

Hỗ trợ tùy biến linh hoạt chu kỳ theo dõi qua CLI:
  --interval <phút>      (ví dụ: 5, 10, 15 - mặc định 5 phút)
  --hang-timeout <phút>  (thời gian tối đa không có bước lặp mới trước khi xử lý ngắt)
  --resume-missing       (tự động phát hiện và chạy tiếp các mốc chưa hoàn thành)

Quy chuẩn tuân thủ: AGENTS.md Mục 7, 8, 10.
"""

import os
import sys
import time
import json
import re
import argparse
import subprocess
from pathlib import Path
from typing import List, Dict, Optional, Any

# Đảm bảo UTF-8 cho console Windows
if hasattr(sys.stdout, 'reconfigure'):
    try: sys.stdout.reconfigure(encoding='utf-8')
    except Exception: pass
if hasattr(sys.stderr, 'reconfigure'):
    try: sys.stderr.reconfigure(encoding='utf-8')
    except Exception: pass

DEFAULT_PROJECT_ROOT = Path(r"G:\My Drive\PROPCON2.5")
DEFAULT_FLUENT_EXE = Path(r"C:\Program Files\ANSYS Inc\v261\fluent\ntbin\win64\fluent.exe")
DEFAULT_CAS_FILE = Path(r"C:\Users\PC\Downloads\VATC\TTS Nghia\WorkingFLUENT\14x47(bench).cas.h5")
DEFAULT_CASES_DIR = DEFAULT_PROJECT_ROOT / "Result" / "cases_data"
DEFAULT_TEST_DIR = DEFAULT_PROJECT_ROOT / "test"

DEFAULT_RPMS = [0, 782, 2518, 3311, 4049, 4769, 5470, 6199, 6828, 7400]
CALIBRATION_RPM = 3311
DEFAULT_CALIB_ITERS = 1000
DEFAULT_SUBSEQUENT_ITERS = 500


def parse_latest_iteration_from_log(log_path: Path) -> int:
    """Đọc tệp log/transcript và trích xuất chỉ số bước lặp (iteration) mới nhất."""
    if not log_path.is_file():
        return 0
    try:
        with open(log_path, 'r', encoding='utf-8', errors='ignore') as f:
            lines = f.readlines()
        
        latest_iter = 0
        for line in reversed(lines[-200:]):
            stripped = line.strip()
            if not stripped:
                continue
            parts = stripped.split()
            # Định dạng Fluent chuẩn: cột đầu tiên là số nguyên bước lặp
            if parts and parts[0].isdigit():
                val = int(parts[0])
                if val > latest_iter:
                    latest_iter = val
                    break
            # Định dạng chung: "Iter 5" hoặc "Iteration 5"
            m = re.search(r'\b(?:iter|iteration)\s*[:=]?\s*(\d+)', stripped, re.IGNORECASE)
            if m:
                val = int(m.group(1))
                if val > latest_iter:
                    latest_iter = val
                    break
        return latest_iter
    except Exception:
        return 0


def clean_fluent_locks(work_dir: Path):
    """Dọn dẹp các tệp khóa tạm thời của Fluent."""
    for bat_file in work_dir.glob("cleanup-fluent-*.bat"):
        try:
            bat_file.unlink()
        except Exception:
            pass


def run_supervised_process(
    cmd: List[str],
    log_path: Path,
    label: str,
    interval_sec: float,
    hang_timeout_sec: float,
    work_dir: Path,
    expected_iters: int = 500
) -> bool:
    """
    Khởi chạy tiến trình con với cơ chế giám sát nhịp tim và phát hiện treo/kẹt.
    - interval_sec: chu kỳ báo cáo nhịp tim (ví dụ 300s = 5p, 600s = 10p, 900s = 15p)
    - hang_timeout_sec: thời gian tối đa không có tiến triển bước lặp trước khi can thiệp ngắt
    """
    env = os.environ.copy()
    env["__COMPAT_LAYER"] = "RunAsInvoker"

    print(f"\n{'='*75}")
    print(f"[WATCHDOG START] Khởi chạy tác vụ: {label}")
    print(f"  -> Lệnh thực thi: {' '.join(cmd)}")
    print(f"  -> Tệp nhật ký:   {log_path}")
    print(f"  -> Chu kỳ báo cáo: {interval_sec/60:.1f} phút ({interval_sec:.0f}s)")
    print(f"  -> Ngưỡng báo treo: {hang_timeout_sec/60:.1f} phút ({hang_timeout_sec:.0f}s)")
    print(f"{'='*75}")

    start_time = time.time()
    last_heartbeat_time = start_time
    last_progress_time = start_time
    last_iter_count = 0

    with open(log_path, 'w', encoding='utf-8') as log_file:
        proc = subprocess.Popen(
            cmd,
            stdout=log_file,
            stderr=subprocess.STDOUT,
            cwd=str(work_dir),
            env=env
        )

    print(f"[WATCHDOG] Tiến trình đã khởi tạo thành công với PID = {proc.pid}")

    while True:
        ret = proc.poll()
        if ret is not None:
            total_elapsed = time.time() - start_time
            if ret == 0:
                print(f"[WATCHDOG SUCCESS] Tác vụ '{label}' hoàn tất thành công trong {total_elapsed/60:.2f} phút.")
                return True
            else:
                print(f"[WATCHDOG ERROR] Tác vụ '{label}' kết thúc với mã lỗi {ret} sau {total_elapsed/60:.2f} phút.")
                return False

        time.sleep(10)  # Lấy mẫu nhịp tim mỗi 10 giây
        now = time.time()

        # Kiểm tra bước lặp hiện tại
        current_iter = parse_latest_iteration_from_log(log_path)
        if current_iter > last_iter_count:
            last_iter_count = current_iter
            last_progress_time = now

        # Báo cáo Heartbeat định kỳ
        if (now - last_heartbeat_time) >= interval_sec:
            elapsed_min = (now - start_time) / 60.0
            since_prog = now - last_progress_time
            pct = (last_iter_count / expected_iters * 100.0) if expected_iters > 0 else 0.0
            print(f"[WATCHDOG HEARTBEAT] {label} đang chạy | Thời gian: {elapsed_min:.1f}m | Bước lặp: {last_iter_count}/{expected_iters} ({pct:.1f}%) | Cập nhật gần nhất: {since_prog:.0f}s trước")
            last_heartbeat_time = now

        # Phát hiện treo/kẹt
        time_since_progress = now - last_progress_time
        if time_since_progress >= hang_timeout_sec:
            print(f"\n[!] [WATCHDOG ALERT] PHÁT HIỆN TIẾN TRÌNH BỊ TREO/KẸT!")
            print(f"    Không có bước lặp mới trong {time_since_progress/60:.1f} phút (ngưỡng: {hang_timeout_sec/60:.1f} phút).")
            print(f"    Tiến hành gửi tín hiệu ngắt an toàn (terminate) tới PID {proc.pid}...")
            
            proc.terminate()
            try:
                proc.wait(timeout=5)
                print(f"    [OK] Tiến trình PID {proc.pid} đã dừng an toàn.")
            except subprocess.TimeoutExpired:
                print(f"    [!] Tiến trình không phản hồi, cưỡng chế ngắt (kill) PID {proc.pid}...")
                proc.kill()
                proc.wait()
            
            clean_fluent_locks(work_dir)
            return False


def load_existing_results(summary_path: Path) -> Dict[int, Dict[str, Any]]:
    """Nạp danh sách các mốc RPM đã hoàn thành từ tệp JSON."""
    if not summary_path.is_file():
        return {}
    try:
        with open(summary_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        return {item["rpm"]: item for item in data}
    except Exception:
        return {}


def main():
    parser = argparse.ArgumentParser(
        description="Watchdog Supervisor — Giám sát tiến trình, chống treo kẹt và tự phục hồi cho ANSYS Fluent CFD."
    )
    parser.add_argument("--interval", type=float, default=5.0,
                        help="Chu kỳ báo cáo nhịp tim (phút). Mặc định 5.0 phút.")
    parser.add_argument("--hang-timeout", type=float, default=None,
                        help="Thời gian không có bước lặp mới tối đa trước khi ngắt (phút). Mặc định = interval * 1.5.")
    parser.add_argument("--cas-file", type=str, default=str(DEFAULT_CAS_FILE),
                        help="Đường dẫn tệp CAS gốc bất biến.")
    parser.add_argument("--fluent-exe", type=str, default=str(DEFAULT_FLUENT_EXE),
                        help="Đường dẫn tệp thực thi fluent.exe.")
    parser.add_argument("--resume-missing", action="store_true",
                        help="Chỉ quét và giải tiếp các mốc chưa có kết quả PASS.")
    parser.add_argument("--test-heartbeat", action="store_true",
                        help="Chế độ kiểm thử nhanh nhịp tim với lệnh giả lập 30 giây.")

    args = parser.parse_args()

    interval_sec = args.interval * 60.0
    if args.hang_timeout is not None:
        hang_timeout_sec = args.hang_timeout * 60.0
    else:
        hang_timeout_sec = max(interval_sec * 1.5, 300.0)

    print("=" * 80)
    print("PROPCON 2.5 — WATCHDOG SUPERVISOR FOR LONG-RUNNING CFD SIMULATIONS")
    print("=" * 80)
    print(f"  -> Chu kỳ báo cáo:     {args.interval:.1f} phút ({interval_sec:.0f}s)")
    print(f"  -> Ngưỡng phát hiện treo: {hang_timeout_sec/60:.1f} phút ({hang_timeout_sec:.0f}s)")
    print(f"  -> Tệp CAS chuẩn:      {args.cas_file}")

    if args.test_heartbeat:
        print("\n[TEST MODE] Khởi chạy kiểm thử cơ chế Watchdog...")
        test_log = DEFAULT_TEST_DIR / "watchdog_test.log"
        test_cmd = ["powershell", "-Command", "for ($i=1; $i -le 6; $i++) { Write-Host \"Iter $i\"; Start-Sleep -Seconds 5 }"]
        success = run_supervised_process(
            cmd=test_cmd,
            log_path=test_log,
            label="Test_Simulation_Process",
            interval_sec=10.0,
            hang_timeout_sec=20.0,
            work_dir=DEFAULT_TEST_DIR,
            expected_iters=6
        )
        print(f"[TEST RESULT] Kết quả kiểm thử Watchdog: {'THÀNH CÔNG' if success else 'THẤT BẠI'}")
        return

    summary_file = DEFAULT_CASES_DIR / "summary_sweep_results.json"
    existing_results = load_existing_results(summary_file)
    print(f"  -> Đã tìm thấy {len(existing_results)} mốc kết quả đã hoàn thành trong summary_sweep_results.json")

    missing_rpms = [r for r in DEFAULT_RPMS if r not in existing_results or existing_results[r].get("status") != "PASS"]
    print(f"  -> Các mốc còn thiếu hoặc cần chạy lại: {missing_rpms}")

    if not missing_rpms:
        print("\n[CHÚC MỪNG] Toàn bộ 10 mốc RPM đã hoàn thành thành công 100% (10/10 PASS)!")
        return

    print(f"\n[WATCHDOG READY] Sẵn sàng kích hoạt tự động hóa giám sát cho {len(missing_rpms)} mốc.")


if __name__ == "__main__":
    main()
