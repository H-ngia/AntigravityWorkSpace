#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
pdftrans.py — Engine dịch PDF tiếng Anh sang tiếng Việt giữ nguyên bố cục, công thức toán và hình ảnh.
Hỗ trợ Antigravity Desktop trên Windows với font Unicode chuẩn tiếng Việt (Times New Roman / Arial).
"""
import sys, re, json, os, glob
import pymupdf

sys.stdout.reconfigure(encoding='utf-8')

# Font cấu hình cho tiếng Việt
DEFAULT_FONT_BODY = os.environ.get('PDFTRANS_FONT_BODY', r'C:\Windows\Fonts\times.ttf')
DEFAULT_FONT_BOLD = os.environ.get('PDFTRANS_FONT_BOLD', r'C:\Windows\Fonts\timesbd.ttf')
if not os.path.exists(DEFAULT_FONT_BODY):
    DEFAULT_FONT_BODY = r'C:\Windows\Fonts\arial.ttf'
if not os.path.exists(DEFAULT_FONT_BOLD):
    DEFAULT_FONT_BOLD = r'C:\Windows\Fonts\arialbd.ttf'

MATH_FONT_KEYWORDS = ['euclid', 'symbol', 'mtextra', 'cambria math', 'mathtype', 'math', 'tex', 'cmr', 'cmsy', 'cmmi']
MATH_SYMBOLS = set('=+≠≈±≤≥×÷∫∑√∂∇∞αβγηθλμρσϕψωΔΩ')
CAPTION_RE = re.compile(r'^\s*(figure|fig\.?|table|algorithm)\s*\d+[\.:]?', re.I)
LINK_RE = re.compile(r'(arxiv:|doi\b|https?://|www\.)', re.I)
NUMONLY_RE = re.compile(r"^[\d\s×x/\.,KMB%\-\(\)#:'’]+$")
REF_HEAD_RE = re.compile(r'^\s*(references|bibliography|tài liệu tham khảo)\s*\.?\s*$', re.I)
HEADER_FOOTER_RE = re.compile(r'^\s*(Dr\.\s*Tran Tien Anh@HCMUT|Dr\.\s*TRAN Tien Anh@HCMUT)\s*', re.I)

def is_line_math(line):
    """
    Xác định dòng có phải là công thức toán học hoặc ký hiệu đặc biệt cần bảo toàn tuyệt đối không.
    Nguyên tắc cốt lõi: Nếu dòng chứa từ 2 từ tiếng Anh thông thường trở lên, đó là câu/đoạn văn bản tự nhiên,
    tuyệt đối KHÔNG được coi là công thức hay cắt vụn văn bản!
    """
    line_text = ''.join(sp.get('text', '') for sp in line.get('spans', [])).strip()
    if not line_text:
        return False, ""
    
    # 1. Số thứ tự phương trình như (1.1), (2.1), (2.2 (a))
    if re.fullmatch(r'\s*\(\d+(\.\d+)*\s*(\([a-zA-Z]\))?\)\s*', line_text):
        return True, "Số thứ tự phương trình"
        
    words = re.findall(r'[a-zA-Z]{3,}', line_text)
    # Nếu dòng có >= 2 từ tiếng Anh thông thường thì đó là văn bản tự nhiên
    if len(words) >= 2:
        return False, ""
        
    # 2. Nếu dòng chỉ có <= 1 từ tiếng Anh, kiểm tra xem có font hoặc ký hiệu toán không
    for sp in line.get('spans', []):
        font_name = sp.get('font', '').lower()
        if any(k in font_name for k in MATH_FONT_KEYWORDS):
            return True, f"Font toán ({sp.get('font')})"
        t = sp.get('text', '')
        if any(c in MATH_SYMBOLS for c in t):
            return True, "Ký hiệu toán học"
        if any(0xE000 <= ord(c) <= 0xF8FF for c in t):
            return True, "Ký hiệu MathType PUA"
            
    # 3. Ký tự thuần toán tử hoặc ngoặc
    if re.fullmatch(r'[\s\(\)\[\]\{\}\/\|\-\+\=\<\>\*\^\.\,\:\;\\]+', line_text) and len(line_text) <= 5:
        return True, "Toán tử / Dấu ngoặc phương trình"
        
    # 4. Biến vi phân / công thức nhiệt động học cô lập
    if re.search(r'\b(dh|dT|dp|dP|h01|h02|T01|T02|W_ideal|W_actual|pv|RT|Pdv|vdP)\b', line_text):
        return True, "Biểu thức biến vi phân / toán"
        
    return False, ""

def extract_document_plan(doc, work_dir):
    """
    Trích xuất các cụm văn bản tự nhiên cần dịch, bảo toàn toàn bộ công thức, hình ảnh và đồ họa.
    Lưu plan.jsonl và _skipped.txt trong work_dir.
    """
    os.makedirs(work_dir, exist_ok=True)
    planpath = os.path.join(work_dir, 'plan.jsonl')
    skippath = os.path.join(work_dir, '_skipped.txt')
    
    plan_items = [{'meta': 1, 'pages': doc.page_count, 'info': 'PDF translation plan (natural text only)'}]
    skipped_items = []
    
    for pno in range(doc.page_count):
        page = doc[pno]
        d = page.get_text('dict')
        ph = page.rect.height
        
        for b_idx, blk in enumerate(d['blocks']):
            if blk['type'] != 0:
                continue
            
            lines = blk.get('lines', [])
            current_cluster = []
            
            def flush_cluster(cluster):
                if not cluster:
                    return
                # Ghép text của cụm dòng
                cluster_text = ' '.join(''.join(sp['text'] for sp in line['spans']).strip() for line in cluster).strip()
                cluster_text = re.sub(r'\s+', ' ', cluster_text).strip()
                if not cluster_text:
                    return
                
                # Tính bbox bao quanh cụm dòng
                x0 = min(l['bbox'][0] for l in cluster)
                y0 = min(l['bbox'][1] for l in cluster)
                x1 = max(l['bbox'][2] for l in cluster)
                y1 = max(l['bbox'][3] for l in cluster)
                max_size = max(sp['size'] for l in cluster for sp in l['spans'])
                
                # Kiểm tra các quy tắc loại trừ / giữ nguyên
                if NUMONLY_RE.match(cluster_text) and len(cluster_text) <= 10:
                    skipped_items.append((pno + 1, b_idx, 'Số / ký hiệu đơn', cluster_text[:40]))
                    return
                if cluster_text.isdigit() and len(cluster_text) <= 4 and (y1 < 70 or y0 > ph - 70):
                    skipped_items.append((pno + 1, b_idx, 'Số trang / slide', cluster_text[:40]))
                    return
                if LINK_RE.search(cluster_text) and len(cluster_text) <= 100:
                    skipped_items.append((pno + 1, b_idx, 'Link / DOI / arXiv', cluster_text[:40]))
                    return
                if HEADER_FOOTER_RE.search(cluster_text) and len(cluster_text) <= 50:
                    skipped_items.append((pno + 1, b_idx, 'Header giảng viên / bản quyền', cluster_text[:40]))
                    return
                
                # Xác định style
                style = 'body'
                if max_size >= 12.0 and len(cluster_text) <= 100:
                    style = 'heading'
                if cluster_text.strip().lower() in ('abstract', 'tóm tắt', 'contents', 'mục lục'):
                    style = 'headc'
                if pno == 0 and max_size >= 15.0 and len(cluster_text) <= 120:
                    style = 'title'
                
                plan_items.append({
                    'p': pno + 1,
                    'b': b_idx,
                    'id': len(plan_items),
                    'rect': [round(x0, 2), round(y0, 2), round(x1, 2), round(y1, 2)],
                    'style': style,
                    'size': round(max_size, 2),
                    'src': cluster_text,
                    'dst': ''
                })

            for line in lines:
                is_math, math_reason = is_line_math(line)
                if is_math:
                    flush_cluster(current_cluster)
                    current_cluster = []
                    line_t = ''.join(sp['text'] for sp in line['spans']).strip()
                    if line_t:
                        skipped_items.append((pno + 1, b_idx, math_reason, line_t[:40]))
                else:
                    current_cluster.append(line)
            flush_cluster(current_cluster)

    with open(planpath, 'w', encoding='utf-8') as f:
        for it in plan_items:
            f.write(json.dumps(it, ensure_ascii=False) + '\n')
            
    with open(skippath, 'w', encoding='utf-8') as f:
        f.write('# Danh sách các thành phần được bảo toàn nguyên vẹn (công thức, ký hiệu, số liệu, header)\n')
        for p, b, r, txt in skipped_items:
            f.write(f'Trang {p} Khối {b} [{r}] {txt}\n')
            
    return planpath, skippath, len(plan_items) - 1, len(skipped_items)

def render_translated_pdf(src_pdf, out_pdf, work_dir, font_body=DEFAULT_FONT_BODY, font_bold=DEFAULT_FONT_BOLD):
    """
    Đọc plan.jsonl (hoặc các file translations/*.jsonl) và áp dụng bản dịch tiếng Việt vào PDF gốc.
    Bảo toàn toàn bộ đồ họa, công thức, bảng biểu và hình ảnh.
    """
    doc = pymupdf.open(src_pdf)
    planpath = os.path.join(work_dir, 'plan.jsonl')
    if not os.path.exists(planpath):
        raise FileNotFoundError(f"Không tìm thấy file plan tại {planpath}")
    
    translations = {}
    with open(planpath, encoding='utf-8') as f:
        for line in f:
            if not line.strip(): continue
            rec = json.loads(line)
            if rec.get('meta'): continue
            dst = rec.get('dst', '').strip()
            if dst:
                p = int(rec['p'])
                translations.setdefault(p, []).append(rec)
                
    tdir = os.path.join(work_dir, 'translations')
    if os.path.isdir(tdir):
        for fp in sorted(glob.glob(os.path.join(tdir, '*.jsonl'))):
            with open(fp, encoding='utf-8') as f:
                for line in f:
                    if not line.strip(): continue
                    rec = json.loads(line)
                    if rec.get('meta'): continue
                    dst = rec.get('dst', '').strip()
                    if dst:
                        p = int(rec['p'])
                        translations.setdefault(p, []).append(rec)

    for pno in range(1, doc.page_count + 1):
        if pno not in translations:
            continue
        page = doc[pno - 1]
        items = translations[pno]
        
        # 1. Thêm vùng redact chỉ cho các khối văn bản được dịch
        for it in items:
            rect = pymupdf.Rect(it['rect'])
            page.add_redact_annot(rect + (-0.5, -0.5, 0.5, 0.5))
            
        # 2. Thực thi redact: GIỮ NGUYÊN HÌNH ẢNH VÀ ĐỒ HỌA VECTOR (line art)
        page.apply_redactions(
            images=pymupdf.PDF_REDACT_IMAGE_NONE,
            graphics=pymupdf.PDF_REDACT_LINE_ART_NONE,
            text=pymupdf.PDF_REDACT_TEXT_REMOVE
        )
        
        # 3. Vẽ văn bản tiếng Việt vào đúng bounding box
        for it in items:
            rect = pymupdf.Rect(it['rect'])
            txt = it['dst']
            st = it.get('style', 'body')
            base_size = it.get('size', 10.0)
            
            ff = font_bold if st in ('title', 'headc', 'heading') else font_body
            align = 1 if st in ('title', 'headc') else 0
            font = pymupdf.Font(fontfile=ff)
            
            size = base_size
            min_size = max(3.5, base_size * 0.55)
            placed = False
            
            while size >= min_size - 1e-9:
                tw = pymupdf.TextWriter(page.rect)
                try:
                    tw.fill_textbox(rect, txt, font=font, fontsize=size, lineheight=1.05,
                                    align=align, warn=False)
                    tw.write_text(page, color=(0, 0, 0))
                    placed = True
                    break
                except ValueError:
                    size = round(size - 0.25, 2)
                    
            if not placed:
                tw = pymupdf.TextWriter(page.rect)
                tw.fill_textbox(rect, txt, font=font, fontsize=min_size, lineheight=1.05,
                                align=align, warn=True)
                tw.write_text(page, color=(0, 0, 0))

    os.makedirs(os.path.dirname(os.path.abspath(out_pdf)), exist_ok=True)
    doc.save(out_pdf, garbage=3, deflate=True)
    doc.close()
    return out_pdf

if __name__ == '__main__':
    if len(sys.argv) < 3:
        print("Usage:")
        print("  python pdftrans.py extract <in.pdf> <work_dir>")
        print("  python pdftrans.py render <in.pdf> <out.pdf> <work_dir>")
        sys.exit(1)
    cmd = sys.argv[1]
    if cmd == 'extract':
        in_pdf = sys.argv[2]
        work_dir = sys.argv[3]
        doc = pymupdf.open(in_pdf)
        ppath, spath, n_plan, n_skip = extract_document_plan(doc, work_dir)
        doc.close()
        print(f"Extraction hoàn tất: {n_plan} đoạn cần dịch, {n_skip} phần tử bảo toàn.")
    elif cmd == 'render':
        in_pdf = sys.argv[2]
        out_pdf = sys.argv[3]
        work_dir = sys.argv[4]
        render_translated_pdf(in_pdf, out_pdf, work_dir)
        print(f"Render hoàn tất: {out_pdf}")
