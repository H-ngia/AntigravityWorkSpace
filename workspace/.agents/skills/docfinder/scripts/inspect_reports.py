# -*- coding: utf-8 -*-
r"""
DOCFINDER HELPER: inspect_reports.py
Công cụ tìm kiếm, bóc tách và đọc hiểu báo cáo đa định dạng (.md, .docx, .pdf) trong PROPCON.
Tuân thủ nghiêm ngặt chính sách bảo toàn tệp gốc (Strict Read-Only) của AGENTS.md.
"""

import os
import sys
import re
import argparse

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')
if hasattr(sys.stderr, 'reconfigure'):
    sys.stderr.reconfigure(encoding='utf-8')

def scan_reports_by_query(target_dir, query, file_types=None, max_results=15):
    """Tìm kiếm từ khóa trong các tệp báo cáo .md, .docx, .pdf trong target_dir."""
    target_dir = os.path.abspath(target_dir)
    if not os.path.isdir(target_dir):
        print(f"[!] Thư mục không tồn tại: {target_dir}")
        return

    pattern = re.compile(re.escape(query), re.IGNORECASE)
    results = []

    valid_exts = file_types or [".md", ".docx", ".pdf"]
    print(f"[*] Đang quét từ khóa '{query}' trong '{target_dir}' (Định dạng: {', '.join(valid_exts)})...")

    for root, _, files in os.walk(target_dir):
        for f in files:
            ext = os.path.splitext(f)[1].lower()
            if ext not in valid_exts:
                continue

            full_path = os.path.join(root, f)
            match_info = None

            # 1. Quét tên tệp
            if pattern.search(f):
                match_info = {"type": "Filename", "snippet": f, "page": None}
            else:
                # 2. Quét nội dung theo định dạng
                try:
                    if ext == ".md":
                        with open(full_path, 'r', encoding='utf-8', errors='ignore') as f_in:
                            content = f_in.read()
                            m = pattern.search(content)
                            if m:
                                s = max(0, m.start() - 50)
                                e = min(len(content), m.end() + 80)
                                match_info = {"type": "Content", "snippet": content[s:e].replace("\n", " "), "page": None}

                    elif ext == ".pdf":
                        import fitz  # PyMuPDF
                        doc = fitz.open(full_path)
                        for p_idx, page in enumerate(doc):
                            txt = page.get_text()
                            m = pattern.search(txt)
                            if m:
                                s = max(0, m.start() - 50)
                                e = min(len(txt), m.end() + 80)
                                match_info = {"type": "Content", "snippet": txt[s:e].replace("\n", " "), "page": p_idx + 1}
                                break

                    elif ext == ".docx":
                        import docx
                        doc = docx.Document(full_path)
                        full_text = " ".join([p.text for p in doc.paragraphs])
                        m = pattern.search(full_text)
                        if m:
                            s = max(0, m.start() - 50)
                            e = min(len(full_text), m.end() + 80)
                            match_info = {"type": "Content", "snippet": full_text[s:e].replace("\n", " "), "page": None}
                except Exception:
                    pass

            if match_info:
                file_size_kb = os.path.getsize(full_path) / 1024.0
                rel_path = os.path.relpath(full_path, os.getcwd())
                clean_url = "file:///" + full_path.replace("\\", "/").replace(" ", "%20")
                results.append({
                    "filename": f,
                    "rel_path": rel_path,
                    "full_path": full_path,
                    "url": clean_url,
                    "size_kb": file_size_kb,
                    "ext": ext,
                    "match_info": match_info
                })
                if len(results) >= max_results:
                    break
        if len(results) >= max_results:
            break

    print(f"\n{'='*95}")
    print(f"KẾT QUẢ TÌM KIẾM BÁO CÁO: '{query}' (Tìm thấy {len(results)} tài liệu)")
    print(f"{'='*95}")

    for idx, r in enumerate(results, 1):
        page_str = f" (Trang {r['match_info']['page']})" if r['match_info']['page'] else ""
        print(f"[{idx:02d}] {r['filename']} ({r['ext'].upper()}, {r['size_kb']:.1f} KB)")
        print(f"     Khớp: {r['match_info']['type']}{page_str}")
        print(f"     Ngữ cảnh: ...{r['match_info']['snippet']}...")
        print(f"     Đường dẫn: [{r['filename']}]({r['url']})")
        print("-" * 95)

def inspect_single_file(file_path, extract_tables=False, extract_equations=False):
    """Bóc tách cấu trúc và thông tin chi tiết của một tệp báo cáo."""
    file_path = os.path.abspath(file_path)
    if not os.path.isfile(file_path):
        print(f"[!] Tệp không tồn tại: {file_path}")
        return

    ext = os.path.splitext(file_path)[1].lower()
    file_size_kb = os.path.getsize(file_path) / 1024.0
    clean_url = "file:///" + file_path.replace("\\", "/").replace(" ", "%20")

    print(f"\n{'='*95}")
    print(f"THÔNG TIN CHI TIẾT TÀI LIỆU: {os.path.basename(file_path)}")
    print(f"{'='*95}")
    print(f"Đường dẫn: [{os.path.basename(file_path)}]({clean_url})")
    print(f"Dung lượng: {file_size_kb:,.1f} KB | Định dạng: {ext.upper()}")

    if ext == ".md":
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            lines = f.readlines()
        headings = [line.strip() for line in lines if line.strip().startswith("#")]
        tables_count = sum(1 for line in lines if line.strip().startswith("|") and "---" in line)
        math_inline = sum(line.count("$") // 2 for line in lines if "$" in line)
        math_block = sum(1 for line in lines if line.strip().startswith("$$")) // 2
        
        print(f"Số dòng: {len(lines):,} | Số đề mục (Headings): {len(headings)}")
        print(f"Số bảng Markdown: ~{tables_count} | Công thức toán: ~{math_inline} inline, {math_block} block")
        print("\nCÂY ĐỀ MỤC CHÍNH:")
        for h in headings[:15]:
            print(f"  {h}")
        if len(headings) > 15:
            print(f"  ... (+ {len(headings) - 15} đề mục khác)")

    elif ext == ".pdf":
        import fitz
        doc = fitz.open(file_path)
        print(f"Tổng số trang: {len(doc)} trang")
        total_images = sum(len(page.get_images()) for page in doc)
        print(f"Tổng số hình ảnh nhúng: {total_images}")
        
        toc = doc.get_toc()
        if toc:
            print("\nMỤC LỤC TÀI LIỆU (PDF TOC):")
            for lvl, title, page in toc[:12]:
                indent = "  " * (lvl - 1)
                print(f"{indent}- {title} (Trang {page})")
            if len(toc) > 12:
                print(f"  ... (+ {len(toc) - 12} mục khác)")

        print("\nTRÍCH ĐOẠN TRANG 1 & 2:")
        for p_idx in range(min(2, len(doc))):
            preview = doc[p_idx].get_text()[:300].strip().replace("\n", " ")
            print(f"  [Trang {p_idx+1}] {preview}...")

    elif ext == ".docx":
        import docx
        doc = docx.Document(file_path)
        print(f"Số đoạn văn (Paragraphs): {len(doc.paragraphs):,}")
        print(f"Số bảng biểu (Tables): {len(doc.tables):,}")

        # Đếm công thức OMML
        import xml.etree.ElementTree as ET
        omath_count = sum(len(re.findall(r'<m:oMath\b', p._p.xml)) for p in doc.paragraphs)
        print(f"Số công thức Word Equation (OMML <m:oMath>): {omath_count}")

        if extract_tables and doc.tables:
            print("\nBẢNG BIỂU ĐẦU TIÊN TRONG TÀI LIỆU:")
            t = doc.tables[0]
            for r in t.rows[:5]:
                row_vals = [c.text.strip().replace("\n", " ") for c in r.cells]
                print("  | " + " | ".join(row_vals) + " |")

def main():
    parser = argparse.ArgumentParser(description="DocFinder - Công cụ đọc hiểu và bóc tách báo cáo kỹ thuật")
    parser.add_argument("-q", "--query", help="Từ khóa tìm kiếm nội dung báo cáo")
    parser.add_argument("-t", "--target", default="Document", help="Thư mục mục tiêu cần quét (mặc định: Document)")
    parser.add_argument("-f", "--file", help="Đường dẫn tệp cụ thể cần bóc tách thông tin")
    parser.add_argument("--types", nargs="+", default=[".md", ".docx", ".pdf"], help="Định dạng tệp cần quét")
    parser.add_argument("--extract-tables", action="store_true", help="Trích xuất nội dung bảng biểu")
    parser.add_argument("--extract-equations", action="store_true", help="Trích xuất công thức toán học")
    parser.add_argument("-m", "--max-results", type=int, default=15, help="Số lượng kết quả tối đa")

    args = parser.parse_args()

    if args.file:
        inspect_single_file(args.file, extract_tables=args.extract_tables, extract_equations=args.extract_equations)
    elif args.query:
        scan_reports_by_query(args.target, args.query, file_types=args.types, max_results=args.max_results)
    else:
        parser.print_help()

if __name__ == "__main__":
    main()
