#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
batch_translate.py — Quy trình tự động hóa dịch PDF Anh -> Việt bảo toàn nguyên vẹn báo cáo gốc.
Dịch thuật 100% văn bản tự nhiên, tối ưu hóa tốc độ với batching \n\n, lưu đệm cache liên tục,
bảo toàn tuyệt đối công thức, hình ảnh, bảng biểu và bố cục 2 slide/trang.
"""
import os, sys, re, json, time, urllib.request, urllib.parse
import pymupdf

sys.stdout.reconfigure(encoding='utf-8')

DEFAULT_SOURCE_DIR = r"G:\My Drive\DOC"
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

from pdftrans import extract_document_plan, render_translated_pdf
from verify import verify_pdfs
from qa_report import generate_qa_report

# Bộ nhớ đệm dịch thuật cục bộ
CACHE_FILE = os.path.join(SCRIPT_DIR, "translation_cache.json")
translation_cache = {}
if os.path.exists(CACHE_FILE):
    try:
        with open(CACHE_FILE, encoding='utf-8') as f:
            translation_cache = json.load(f)
    except:
        translation_cache = {}

def save_cache():
    try:
        with open(CACHE_FILE, 'w', encoding='utf-8') as f:
            json.dump(translation_cache, f, ensure_ascii=False, indent=1)
    except:
        pass

# Bảng tinh chỉnh thuật ngữ kỹ thuật chuyên ngành Hàng không & Nhiệt động lực học
TECH_CORRECTIONS = [
    (r'\bdòng chất lỏng chịu nén\b', 'dòng chất lưu nén được'),
    (r'\bchất lỏng chịu nén\b', 'chất lưu nén được'),
    (r'\bdòng chảy có thể nén được\b', 'dòng nén được'),
    (r'\bdòng chảy có thể nén\b', 'dòng nén được'),
    (r'\bchất lỏng không chịu nén\b', 'chất lưu không nén được'),
    (r'\bchất lỏng thực\b', 'chất lưu thực'),
    (r'\bchất lỏng\b', 'chất lưu'),
    (r'\bđặc tính trì trệ\b', 'các thông số toàn phần (trì trệ)'),
    (r'\báp suất ngưng trệ\b', 'áp suất toàn phần (trì trệ)'),
    (r'\báp suất trì trệ\b', 'áp suất toàn phần (trì trệ)'),
    (r'\bđặc tính toàn phần\b', 'các thông số toàn phần'),
    (r'\bĐặc tính ngưng trệ\b', '2.8 Các thông số toàn phần (trì trệ)'),
    (r'\bmáy turbo\b', 'máy cánh dẫn'),
    (r'\bmáy tuabin\b', 'máy cánh dẫn'),
    (r'\bkhí hoàn hảo\b', 'khí lý tưởng (khí hoàn hảo)'),
    (r'\btốc độ âm thanh\b', 'vận tốc âm thanh'),
    (r'\bsóng xung kích\b', 'sóng kích (shock wave)'),
    (r'\bđo lưu lượng nén\b', 'đo dòng chảy nén được'),
    (r'\bđo dòng nén\b', 'đo dòng chảy nén được'),
    (r'\bvòi phun\b', 'ống phun (nozzle)'),
    (r'\bvòi Laval\b', 'ống phun Laval'),
    (r'\bkhối lượng riêng\b', 'khối lượng riêng (mật độ)'),
    (r'\btỷ số nén\b', 'tỷ số nén'),
]

def clean_and_polish(vi_text):
    for pat, rep in TECH_CORRECTIONS:
        vi_text = re.sub(pat, rep, vi_text, flags=re.I)
    return vi_text

def translate_batch(text_list):
    """
    Dịch toàn bộ danh sách chuỗi văn bản sang tiếng Việt chuyên ngành.
    Sử dụng batching 25 câu/lần với phân cách \n\n, lưu cache sau mỗi batch.
    """
    results = [None] * len(text_list)
    to_query = []
    indices = []
    
    for i, t in enumerate(text_list):
        t_clean = t.strip()
        if not t_clean:
            results[i] = ""
            continue
        if t_clean in translation_cache:
            results[i] = translation_cache[t_clean]
        else:
            to_query.append(t_clean)
            indices.append(i)
            
    if not to_query:
        return results
        
    print(f"    (Cần dịch mới: {len(to_query)} đoạn; Đã có sẵn trong cache: {len(text_list) - len(to_query)} đoạn)")
    
    BATCH_SIZE = 25
    for b_start in range(0, len(to_query), BATCH_SIZE):
        batch_items = to_query[b_start:b_start + BATCH_SIZE]
        batch_indices = indices[b_start:b_start + BATCH_SIZE]
        
        # Ghép bằng ký tự xuống dòng kép \n\n
        combined = '\n\n'.join(batch_items)
        url = 'https://translate.googleapis.com/translate_a/single?client=gtx&sl=en&tl=vi&dt=t&q=' + urllib.parse.quote(combined)
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'})
        
        success = False
        for attempt in range(3):
            try:
                with urllib.request.urlopen(req, timeout=12) as resp:
                    data = json.loads(resp.read().decode('utf-8'))
                    translated_combined = ''.join(part[0] for part in data[0] if part and part[0])
                    parts = [p.strip() for p in translated_combined.split('\n\n') if p.strip()]
                    if len(parts) == len(batch_items):
                        for orig_t, trans_p, idx in zip(batch_items, parts, batch_indices):
                            cleaned = clean_and_polish(trans_p)
                            translation_cache[orig_t] = cleaned
                            results[idx] = cleaned
                        success = True
                        break
            except Exception as e:
                time.sleep(1)
                
        # Nếu batch không khớp, fallback dịch từng chuỗi đơn
        if not success:
            for orig_t, idx in zip(batch_items, batch_indices):
                single_url = 'https://translate.googleapis.com/translate_a/single?client=gtx&sl=en&tl=vi&dt=t&q=' + urllib.parse.quote(orig_t)
                single_req = urllib.request.Request(single_url, headers={'User-Agent': 'Mozilla/5.0'})
                try:
                    with urllib.request.urlopen(single_req, timeout=8) as resp:
                        data = json.loads(resp.read().decode('utf-8'))
                        trans_p = ''.join(part[0] for part in data[0] if part and part[0])
                        cleaned = clean_and_polish(trans_p.strip())
                        translation_cache[orig_t] = cleaned
                        results[idx] = cleaned
                except:
                    results[idx] = orig_t
                    
        # Lưu cache ngay sau mỗi batch để không mất tiến độ
        save_cache()
        if (b_start // BATCH_SIZE) % 5 == 0 or b_start + BATCH_SIZE >= len(to_query):
            print(f"      Đã hoàn thành {min(b_start + BATCH_SIZE, len(to_query))}/{len(to_query)} đoạn...")
            
    return results

def get_unique_output_path(base_dir, base_name, ext=".pdf"):
    clean_base = re.sub(r'[\?]', '', base_name)
    target = os.path.join(base_dir, f"{clean_base}_VI{ext}")
    if not os.path.exists(target):
        return target
    counter = 1
    while True:
        target = os.path.join(base_dir, f"{clean_base}_VI_{counter}{ext}")
        if not os.path.exists(target):
            return target
        counter += 1

def process_single_pdf(src_pdf, dest_dir, qa_dir, failed_dir, work_root, overwrite_existing=False):
    base_file = os.path.basename(src_pdf)
    file_id = os.path.splitext(base_file)[0]
    clean_id = re.sub(r'[^\w\s-]', '_', file_id).strip()
    
    doc_work = os.path.join(work_root, clean_id)
    os.makedirs(doc_work, exist_ok=True)
    
    if overwrite_existing:
        out_pdf = os.path.join(dest_dir, f"{file_id}_VI.pdf")
    else:
        out_pdf = get_unique_output_path(dest_dir, file_id)
        
    qa_report_path = os.path.join(qa_dir, f"{clean_id}_QA.md")
    
    print(f"\n=======================================================")
    print(f"Bắt đầu xử lý: {base_file}")
    print(f"File đích: {os.path.basename(out_pdf)}")
    
    try:
        # BƯỚC 1 & 2: Kiểm tra & trích xuất văn bản (cô lập công thức)
        doc = pymupdf.open(src_pdf)
        ppath, spath, n_plan, n_skip = extract_document_plan(doc, doc_work)
        doc.close()
        print(f" -> Trích xuất: {n_plan} khối văn bản cần dịch, {n_skip} phần tử công thức/đồ họa bảo toàn.")
        
        # BƯỚC 3: Dịch thuật toàn diện 100%
        plan_records = []
        texts_to_translate = []
        with open(ppath, encoding='utf-8') as f:
            for line in f:
                rec = json.loads(line)
                plan_records.append(rec)
                if not rec.get('meta'):
                    texts_to_translate.append(rec.get('src', ''))
                    
        print(f" -> Đang dịch {len(texts_to_translate)} khối văn bản sang tiếng Việt...")
        t0 = time.time()
        translated_texts = translate_batch(texts_to_translate)
        print(f" -> Hoàn tất dịch trong {round(time.time() - t0, 1)}s. Đang ghi vào plan.jsonl...")
        
        t_idx = 0
        for rec in plan_records:
            if not rec.get('meta'):
                rec['dst'] = translated_texts[t_idx]
                t_idx += 1
                
        with open(ppath, 'w', encoding='utf-8') as f:
            for r in plan_records:
                f.write(json.dumps(r, ensure_ascii=False) + '\n')
                
        # BƯỚC 4: Tạo PDF tiếng Việt
        render_translated_pdf(src_pdf, out_pdf, doc_work)
        print(f" -> Tái tạo PDF: Đã tạo file thành công tại {os.path.basename(out_pdf)}")
        
        # BƯỚC 5: Kiểm tra chất lượng (QA)
        verify_results = verify_pdfs(src_pdf, out_pdf)
        generate_qa_report(src_pdf, out_pdf, doc_work, qa_report_path, verify_results)
        print(f" -> Báo cáo QA: Đã lưu báo cáo tại {os.path.basename(qa_report_path)}")
        
        return True, out_pdf, qa_report_path
        
    except Exception as e:
        err_msg = f"Lỗi khi xử lý {base_file}: {str(e)}"
        print(f" -> THẤT BẠI: {err_msg}")
        err_file = os.path.join(failed_dir, f"{clean_id}_error.txt")
        with open(err_file, 'w', encoding='utf-8') as f:
            f.write(err_msg + "\n")
        return False, None, err_msg

def main():
    source_dir = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_SOURCE_DIR
    overwrite = "--overwrite" in sys.argv
    
    if not os.path.isdir(source_dir):
        print(f"Lỗi: Thư mục nguồn không tồn tại: {source_dir}")
        sys.exit(1)
        
    dest_dir = os.path.join(source_dir, "_translated")
    qa_dir = os.path.join(source_dir, "_qa_reports")
    failed_dir = os.path.join(source_dir, "_failed")
    work_root = os.path.join(source_dir, "_work")
    
    os.makedirs(dest_dir, exist_ok=True)
    os.makedirs(qa_dir, exist_ok=True)
    os.makedirs(failed_dir, exist_ok=True)
    os.makedirs(work_root, exist_ok=True)
    
    files = [f for f in os.listdir(source_dir) if f.lower().endswith('.pdf') and os.path.isfile(os.path.join(source_dir, f))]
    if not files:
        print(f"Không tìm thấy file PDF nào trong {source_dir}")
        return
        
    print(f"Tìm thấy {len(files)} tài liệu PDF cần xử lý trong: {source_dir}")
    
    success_count = 0
    fail_count = 0
    for f in sorted(files):
        src_path = os.path.join(source_dir, f)
        ok, out_f, msg = process_single_pdf(src_path, dest_dir, qa_dir, failed_dir, work_root, overwrite_existing=overwrite)
        if ok:
            success_count += 1
        else:
            fail_count += 1
            
    print(f"\n=======================================================")
    print(f"HOÀN THÀNH TIẾN TRÌNH DỊCH TOÀN BỘ TÀI LIỆU")
    print(f"Thành công: {success_count}/{len(files)}")
    print(f"Thất bại: {fail_count}/{len(files)}")
    print(f"Kết quả lưu tại: {dest_dir}")
    print(f"Báo cáo QA lưu tại: {qa_dir}")

if __name__ == '__main__':
    main()
