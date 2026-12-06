#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
print_dispatcher.py
===================
Engine điều phối in ấn tự động trực tiếp ra máy in vật lý Brother DCP-L3551CDW series.
Thuộc Workspace Skill: "print" (PROPCON 2.5).

Mặc định hệ thống:
  - Máy in đích: Brother DCP-L3551CDW series (IP: 192.168.1.123, Port: 515/9100)
  - Số mặt in: 2 mặt (Duplex - lật cạnh dài)
  - Chế độ màu: Tự động nhận diện màu (Color)
  - Thực thi tức thì: Tự động chạy mà không cần hỏi thêm người dùng
"""

import os
import sys
import time
import socket
import argparse
import subprocess
from pathlib import Path

# Đảm bảo xuất chuẩn UTF-8 trên Windows console
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

# Cố gắng nạp các thư viện Windows native nếu có
try:
    import win32print
    import win32api
    import win32con
    import win32com.client
    HAS_WIN32 = True
except ImportError:
    HAS_WIN32 = False

DEFAULT_PRINTER = "Brother DCP-L3551CDW series"
DEFAULT_HOST = "192.168.1.123"
DEFAULT_PORT = 515  # LPR port (cũng có thể mở port 9100 RAW)
PDFXEDIT_PATH = r"C:\Program Files\Tracker Software\PDF Editor\PDFXEdit.exe"


def check_printer_connectivity(host: str = DEFAULT_HOST, port: int = DEFAULT_PORT, timeout: float = 1.5) -> bool:
    """Kiểm tra máy in có đang online và kết nối mạng nội bộ hay không."""
    # 1. Thử socket connection tới cổng in
    for test_port in [port, 9100, 80]:
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                s.settimeout(timeout)
                s.connect((host, test_port))
                return True
        except (socket.timeout, OSError):
            continue

    # 2. Thử ICMP ping qua lệnh hệ thống
    try:
        res = subprocess.run(
            ["ping", "-n", "1", "-w", "1000", host],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL
        )
        return res.returncode == 0
    except Exception:
        return False


def get_printer_status(printer_name: str = DEFAULT_PRINTER) -> dict:
    """Lấy thông tin chi tiết trạng thái máy in và hàng đợi từ Windows Spooler."""
    status_info = {
        "name": printer_name,
        "online": False,
        "jobs_count": 0,
        "duplex_default": 2,  # 2: Duplex
        "color_default": 2,   # 2: Color
        "error_msg": None
    }
    
    if not HAS_WIN32:
        status_info["error_msg"] = "Thư viện pywin32 chưa được cài đặt."
        return status_info

    try:
        hPrinter = win32print.OpenPrinter(printer_name)
        try:
            p_info = win32print.GetPrinter(hPrinter, 2)
            status_info["jobs_count"] = p_info.get("cJobs", 0)
            devmode = p_info.get("pDevMode")
            if devmode:
                status_info["duplex_default"] = getattr(devmode, "Duplex", 2)
                status_info["color_default"] = getattr(devmode, "Color", 2)
            status_info["online"] = (p_info.get("Status", 0) == 0) and not (p_info.get("Attributes", 0) & 0x00000400) # PRINTER_ATTRIBUTE_WORK_OFFLINE
        finally:
            win32print.ClosePrinter(hPrinter)
    except Exception as e:
        status_info["error_msg"] = str(e)

    return status_info


def configure_devmode(printer_name: str, duplex: str = "duplex", color: str = "color"):
    """
    Tạm thời thiết lập thuộc tính Duplex và Color cho máy in nếu người dùng yêu cầu khác mặc định.
    duplex: 'duplex' (2 mặt cạnh dài), 'duplex_short' (2 mặt cạnh ngắn), 'simplex' (1 mặt)
    color: 'color' (màu), 'mono' (trắng đen)
    """
    if not HAS_WIN32:
        return None

    try:
        hPrinter = win32print.OpenPrinter(printer_name)
        p_info = win32print.GetPrinter(hPrinter, 2)
        devmode = p_info.get("pDevMode")
        if devmode:
            # Duplex mapping
            if duplex == "simplex":
                devmode.Duplex = win32con.DMDUP_SIMPLEX
            elif duplex == "duplex_short":
                devmode.Duplex = win32con.DMDUP_HORIZONTAL
            else:
                devmode.Duplex = win32con.DMDUP_VERTICAL  # Mặc định 2 mặt lật cạnh dài

            # Color mapping
            if color in ["mono", "grayscale", "bw"]:
                devmode.Color = win32con.DMCOLOR_MONOCHROME
            else:
                devmode.Color = win32con.DMCOLOR_COLOR  # Mặc định Màu

            # Áp dụng cho DocumentProperties
            p_info["pDevMode"] = devmode
            try:
                win32print.SetPrinter(hPrinter, 2, p_info, 0)
            except Exception:
                # Bỏ qua nếu tài khoản thường không có quyền admin sửa DEVMODE hệ thống
                pass
        win32print.ClosePrinter(hPrinter)
    except Exception:
        pass


def print_pdf(file_path: Path, printer_name: str, copies: int = 1, pages: str = "all", duplex: str = "duplex", color: str = "color") -> bool:
    """In tệp PDF sử dụng Word COM (nếu có DOCX tương ứng) hoặc PDF-XChange Editor CLI / ShellExecute."""
    abs_path = str(file_path.resolve())

    # 1. Tìm kiếm thông minh tệp DOCX gốc đồng bộ:
    # Trong cấu trúc chuẩn PROPCON: Tệp PDF thường ở 'pdf/' còn DOCX gốc tương ứng ở 'doc/'
    # Ưu tiên in qua Microsoft Word COM Engine để đạt 100% độ nét, chuẩn duplex, phông chữ và công thức OMML
    potential_docx = [
        file_path.with_suffix('.docx'),
        file_path.parent.parent / "doc" / (file_path.stem + ".docx"),
        file_path.parent / (file_path.stem + ".docx"),
        file_path.parent.parent / (file_path.stem + ".docx")
    ]
    for docx_path in potential_docx:
        if docx_path.exists():
            print(f"[NATIVE] Phát hiện tệp DOCX gốc đồng bộ: {docx_path.name} (tại '{docx_path.parent}').")
            print(f"         Sử dụng Microsoft Word COM Engine (Background=False) để đạt độ nét và ổn định tuyệt đối...")
            return print_word(docx_path, printer_name, copies=copies, pages=pages, duplex=duplex, color=color)

    # 2. Thử dùng PDF-XChange Editor với cú pháp /printto chuẩn
    if os.path.exists(PDFXEDIT_PATH):
        try:
            print(f"[EXEC] Đang gửi lệnh in PDF qua PDF-XChange Editor (/printto)...")
            success_all = True
            for copy_idx in range(copies):
                if copies > 1:
                    print(f"       -> Đang gửi bản in {copy_idx + 1}/{copies}...")
                cmd = [PDFXEDIT_PATH, "/printto", printer_name, abs_path]
                p = subprocess.Popen(cmd)
                start_t = time.time()
                spooled = False
                while time.time() - start_t < 12:
                    time.sleep(1)
                    st = get_printer_status(printer_name)
                    if st.get("jobs_count", 0) > 0:
                        spooled = True
                        break
                    if p.poll() is not None:
                        break

                # Đệm thời gian tối thiểu 2 giây để giải phóng tiến trình, chống tranh chấp giữa 2 lệnh in liên tiếp
                time.sleep(2)
                if not (spooled or (p.poll() is not None and p.returncode == 0)):
                    success_all = False

            if success_all:
                return True
        except Exception as e:
            print(f"[CẢNH BÁO] PDF-XChange Editor CLI gặp lỗi: {e}", file=sys.stderr)

    # 3. Fallback qua Word COM (Word 2016+ hỗ trợ mở và in PDF trực tiếp)
    if HAS_WIN32:
        try:
            print(f"[FALLBACK] Đang gửi lệnh in PDF qua Word COM engine...")
            word = win32com.client.Dispatch("Word.Application")
            word.Visible = False
            doc = word.Documents.Open(abs_path, ReadOnly=True)
            word.ActivePrinter = printer_name
            doc.PrintOut(Background=False, Copies=copies)
            doc.Close(False)
            word.Quit()
            return True
        except Exception as e:
            print(f"[CẢNH BÁO] Word COM fallback lỗi: {e}", file=sys.stderr)

    # 4. Fallback qua ShellExecute
    if HAS_WIN32:
        try:
            print(f"[FALLBACK] Đang gửi lệnh in qua Windows ShellExecute...")
            win32api.ShellExecute(0, "printto", abs_path, f'"{printer_name}"', ".", 0)
            return True
        except Exception as e:
            print(f"[LỖI] ShellExecute lỗi: {e}", file=sys.stderr)

    return False


def print_word(file_path: Path, printer_name: str, copies: int = 1, pages: str = "all", duplex: str = "duplex", color: str = "color") -> bool:
    """In tệp Word (.docx, .doc) ngầm qua Word COM Automation."""
    abs_path = str(file_path.resolve())
    if not HAS_WIN32:
        raise RuntimeError("Cần pywin32 để in tệp Word qua COM.")

    print(f"[EXEC] Đang mở tệp Word và in ngầm bằng Microsoft Word...")
    word = win32com.client.Dispatch("Word.Application")
    word.Visible = False
    try:
        doc = word.Documents.Open(abs_path, ReadOnly=True)
        word.ActivePrinter = printer_name
        
        # Thiết lập trang in nếu có
        if pages and pages.lower() != "all":
            doc.PrintOut(Background=False, Copies=copies, Range=4, Pages=pages) # wdPrintRangeOfPages = 4
        else:
            doc.PrintOut(Background=False, Copies=copies)
            
        doc.Close(False)
        return True
    finally:
        word.Quit()


def print_excel(file_path: Path, printer_name: str, copies: int = 1) -> bool:
    """In tệp Excel (.xlsx, .xls) ngầm qua Excel COM Automation."""
    abs_path = str(file_path.resolve())
    if not HAS_WIN32:
        raise RuntimeError("Cần pywin32 để in tệp Excel qua COM.")

    print(f"[EXEC] Đang mở tệp Excel và in ngầm bằng Microsoft Excel...")
    excel = win32com.client.Dispatch("Excel.Application")
    excel.Visible = False
    try:
        wb = excel.Workbooks.Open(abs_path, ReadOnly=True)
        wb.PrintOut(Copies=copies, ActivePrinter=printer_name)
        wb.Close(False)
        return True
    finally:
        excel.Quit()


def print_image(file_path: Path, printer_name: str, copies: int = 1) -> bool:
    """In tệp hình ảnh (.png, .jpg) căn giữa trang in A4 chuẩn."""
    abs_path = str(file_path.resolve())
    
    # Cách tốt nhất và chuẩn A4 nhất là nhúng vào một file Word tạm và in ngầm
    if HAS_WIN32:
        try:
            print(f"[EXEC] Đang định dạng ảnh vào khung A4 và in qua Word engine...")
            word = win32com.client.Dispatch("Word.Application")
            word.Visible = False
            doc = word.Documents.Add()
            word.ActivePrinter = printer_name
            
            # Căn lề hẹp
            doc.PageSetup.TopMargin = word.InchesToPoints(0.5)
            doc.PageSetup.BottomMargin = word.InchesToPoints(0.5)
            doc.PageSetup.LeftMargin = word.InchesToPoints(0.5)
            doc.PageSetup.RightMargin = word.InchesToPoints(0.5)
            
            # Chèn ảnh
            shape = doc.InlineShapes.AddPicture(FileName=abs_path)
            shape.Select()
            word.Selection.ParagraphFormat.Alignment = 1 # wdAlignParagraphCenter
            
            doc.PrintOut(Background=False, Copies=copies)
            doc.Close(False)
            word.Quit()
            return True
        except Exception as e:
            print(f"[CẢNH BÁO] Không thể in ảnh qua Word, chuyển sang ShellExecute: {e}", file=sys.stderr)

    if HAS_WIN32:
        win32api.ShellExecute(0, "printto", abs_path, f'"{printer_name}"', ".", 0)
        return True

    return False


def print_text_or_markdown(file_path: Path, printer_name: str, copies: int = 1) -> bool:
    """In tệp văn bản hoặc Markdown định dạng chuẩn."""
    abs_path = str(file_path.resolve())
    if HAS_WIN32:
        try:
            word = win32com.client.Dispatch("Word.Application")
            word.Visible = False
            doc = word.Documents.Open(abs_path, ReadOnly=True)
            word.ActivePrinter = printer_name
            doc.PrintOut(Background=False, Copies=copies)
            doc.Close(False)
            word.Quit()
            return True
        except Exception as e:
            print(f"[CẢNH BÁO] Không thể in text qua Word: {e}", file=sys.stderr)

    # Fallback Notepad /p
    res = subprocess.run(["notepad.exe", "/p", abs_path], timeout=10)
    return res.returncode == 0


def main():
    parser = argparse.ArgumentParser(
        description="Dispatch print jobs directly to physical printer Brother DCP-L3551CDW series."
    )
    parser.add_argument("-f", "--file", type=str, help="Đường dẫn tệp cần in.")
    parser.add_argument("-c", "--copies", type=int, default=1, help="Số bản in (mặc định: 1).")
    parser.add_argument("-p", "--pages", type=str, default="all", help="Khoảng trang in (ví dụ: 1-3, hoặc 'all').")
    parser.add_argument("-d", "--duplex", choices=["duplex", "simplex", "duplex_short"], default="duplex",
                        help="Chế độ in 2 mặt (mặc định: duplex - 2 mặt lật cạnh dài).")
    parser.add_argument("-m", "--color", choices=["color", "mono", "grayscale", "bw"], default="color",
                        help="Chế độ màu (mặc định: color - tự động nhận diện màu).")
    parser.add_argument("--printer", type=str, default=DEFAULT_PRINTER, help="Tên máy in đích.")
    parser.add_argument("--host", type=str, default=DEFAULT_HOST, help="Địa chỉ IP mạng của máy in.")
    parser.add_argument("--check-only", action="store_true", help="Chỉ kiểm tra kết nối máy in và thoát.")

    args = parser.parse_args()

    print("=" * 65)
    print("  PROPCON 2.5 — PHYSICAL PRINTER DISPATCHER")
    print(f"  Target: {args.printer} ({args.host})")
    print("=" * 65)

    # 1. Pre-flight Network & Status Check
    print(f"[1/3] Đang kiểm tra kết nối tới máy in ({args.host})...")
    is_online = check_printer_connectivity(args.host)
    if not is_online:
        print(f"[LỖI NGHIÊM TRỌNG] Máy in {args.printer} tại IP {args.host} KHÔNG phản hồi mạng!", file=sys.stderr)
        print("Vui lòng kiểm tra:")
        print("  - Nguồn máy in đã bật chưa?")
        print("  - Dây mạng LAN hoặc kết nối Wi-Fi của máy in có ổn định không?")
        sys.exit(1)

    status = get_printer_status(args.printer)
    print(f"  -> Kết nối mạng: TỐT (Online)")
    print(f"  -> Hàng đợi Windows Spooler: {status['jobs_count']} lệnh đang chờ")
    print(f"  -> Mặc định phần cứng: Duplex={status['duplex_default']}, Color={status['color_default']}")

    if args.check_only:
        print("[THÀNH CÔNG] Máy in hoàn toàn sẵn sàng nhận lệnh in.")
        sys.exit(0)

    if not args.file:
        print("[LỖI] Thiếu tham số đường dẫn tệp cần in (--file).", file=sys.stderr)
        sys.exit(1)

    file_path = Path(args.file)
    if not file_path.exists():
        print(f"[LỖI] Tệp '{args.file}' không tồn tại trên đĩa!", file=sys.stderr)
        sys.exit(1)

    # 2. Cấu hình Duplex / Color nếu có yêu cầu tùy biến
    print(f"[2/3] Thiết lập thông số in: Duplex={args.duplex}, Color={args.color}, Copies={args.copies}, Pages={args.pages}")
    configure_devmode(args.printer, duplex=args.duplex, color=args.color)

    # 3. Phân loại định dạng và gửi lệnh in
    ext = file_path.suffix.lower()
    print(f"[3/3] Đang gửi tệp sang máy in ({ext})...")
    success = False
    
    try:
        if ext == ".pdf":
            success = print_pdf(file_path, args.printer, copies=args.copies, pages=args.pages, duplex=args.duplex, color=args.color)
        elif ext in [".docx", ".doc"]:
            success = print_word(file_path, args.printer, copies=args.copies, pages=args.pages, duplex=args.duplex, color=args.color)
        elif ext in [".xlsx", ".xls"]:
            success = print_excel(file_path, args.printer, copies=args.copies)
        elif ext in [".png", ".jpg", ".jpeg", ".bmp", ".tiff"]:
            success = print_image(file_path, args.printer, copies=args.copies)
        elif ext in [".txt", ".md", ".log", ".csv"]:
            success = print_text_or_markdown(file_path, args.printer, copies=args.copies)
        else:
            # Định dạng khác: Thử ShellExecute printto
            if HAS_WIN32:
                win32api.ShellExecute(0, "printto", str(file_path.resolve()), f'"{args.printer}"', ".", 0)
                success = True
            else:
                print(f"[LỖI] Định dạng tệp '{ext}' không được hỗ trợ in tự động.", file=sys.stderr)
                sys.exit(1)
    except Exception as e:
        print(f"[LỖI THỰC THI] Quá trình in phát sinh lỗi: {e}", file=sys.stderr)
        sys.exit(1)

    if success:
        time.sleep(1) # Chờ Spooler cập nhật
        new_status = get_printer_status(args.printer)
        print("=" * 65)
        print(f"[THÀNH CÔNG] Đã gửi lệnh in tệp '{file_path.name}' tới '{args.printer}'!")
        print(f"Trạng thái Spooler hiện tại: {new_status['jobs_count']} job(s) đang xử lý/in.")
        print("=" * 65)
    else:
        print(f"[THẤT BẠI] Không thể gửi lệnh in tệp '{file_path.name}'.", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
