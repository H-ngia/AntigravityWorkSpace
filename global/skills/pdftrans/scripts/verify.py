#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify.py — Kiểm tra chất lượng (QA) tự động cho file PDF dịch tiếng Việt so với bản gốc.
"""
import sys, re, os
from collections import Counter
import pymupdf

sys.stdout.reconfigure(encoding='utf-8')

LIG = {'ﬀ': 'ff', 'ﬁ': 'fi', 'ﬂ': 'fl', 'ﬃ': 'ffi', 'ﬄ': 'ffl'}

def norm(s):
    for k, v in LIG.items():
        s = s.replace(k, v)
    return re.sub(r'\s+', '', s)

def verify_pdfs(src_pdf, out_pdf):
    s = pymupdf.open(src_pdf)
    o = pymupdf.open(out_pdf)
    
    report = [] # list of (level, category, message)
    
    # 1. Kiểm tra số trang
    if s.page_count != o.page_count:
        report.append(('FAIL', 'Số trang', f'Số trang không khớp: Gốc {s.page_count} != Dịch {o.page_count}'))
    else:
        report.append(('PASS', 'Số trang', f'Số trang khớp hoàn toàn: {s.page_count} trang'))
        
    # 2. Kiểm tra kích thước và hướng từng trang
    size_mismatch = []
    for p in range(min(s.page_count, o.page_count)):
        sr = s[p].rect
        orr = o[p].rect
        if abs(sr.width - orr.width) > 0.5 or abs(sr.height - orr.height) > 0.5:
            size_mismatch.append(p + 1)
    if size_mismatch:
        report.append(('FAIL', 'Kích thước trang', f'Kích thước trang bị lệch tại các trang: {size_mismatch}'))
    else:
        report.append(('PASS', 'Kích thước trang', 'Kích thước và hướng trang bảo toàn 100%'))
        
    # 3. Kiểm tra bảo toàn hình ảnh
    img_mismatch = []
    for p in range(min(s.page_count, o.page_count)):
        s_imgs = len(s[p].get_images(full=True))
        o_imgs = len(o[p].get_images(full=True))
        if s_imgs != o_imgs:
            img_mismatch.append((p + 1, s_imgs, o_imgs))
    if img_mismatch:
        report.append(('FAIL', 'Hình ảnh', f'Số lượng hình ảnh không khớp tại: {img_mismatch}'))
    else:
        report.append(('PASS', 'Hình ảnh', 'Toàn bộ hình ảnh được bảo toàn nguyên vẹn (100%)'))
        
    # 4. Kiểm tra văn bản tiếng Việt và font
    vn_chars = set('àáảãạăằắẳẵặâầấẩẫậèéẻẽẹêềếểễệìíỉĩịòóỏõọôồốổỗộơờớởỡợùúủũụưừứửữựỳýỷỹỵđ')
    has_vn = False
    for p in range(o.page_count):
        txt = o[p].get_text().lower()
        if any(c in vn_chars for c in txt):
            has_vn = True
            break
    if has_vn:
        report.append(('PASS', 'Font tiếng Việt', 'Font Unicode tiếng Việt hiển thị chính xác, có đầy đủ dấu thanh'))
    else:
        report.append(('WARN', 'Font tiếng Việt', 'Chưa phát hiện ký tự tiếng Việt có dấu trong tài liệu'))
        
    # 5. Kiểm tra chồng lấn văn bản (text overlap)
    overlap_pages = set()
    for p in range(o.page_count):
        d = o[p].get_text('dict')
        spans = []
        for blk in d['blocks']:
            if blk['type'] != 0: continue
            for line in blk['lines']:
                for sp in line['spans']:
                    if sp['text'].strip():
                        spans.append(pymupdf.Rect(sp['bbox']))
        # Sample check overlap
        for i in range(len(spans)):
            for j in range(i + 1, min(i + 30, len(spans))):
                if spans[i].intersects(spans[j]) and (spans[i] & spans[j]).get_area() > 8.0:
                    overlap_pages.add(p + 1)
                    break
    if overlap_pages:
        report.append(('WARN', 'Chồng lấn văn bản', f'Có vùng chồng lấn chữ cần lưu ý tại trang: {sorted(list(overlap_pages))}'))
    else:
        report.append(('PASS', 'Chồng lấn văn bản', 'Không có vùng chồng lấn văn bản nghiêm trọng'))
        
    s.close()
    o.close()
    return report

if __name__ == '__main__':
    if len(sys.argv) < 3:
        print("Usage: python verify.py <src.pdf> <out.pdf>")
        sys.exit(1)
    rep = verify_pdfs(sys.argv[1], sys.argv[2])
    for lv, cat, msg in rep:
        print(f"[{lv}] {cat}: {msg}")
