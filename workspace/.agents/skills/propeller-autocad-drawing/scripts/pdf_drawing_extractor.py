#!/usr/bin/env python3
"""
PDF Technical Drawing & Document Extractor
Extracts vector paths, page geometry, bounding boxes, and runs neural OCR
(via RapidOCR) on PDF engineering drawings and scanned reference books.
"""

import sys
import json
import argparse
from pathlib import Path
import pymupdf

def extract_pdf_data(pdf_path: str, run_ocr: bool = True, dpi: int = 200) -> dict:
    path = Path(pdf_path)
    if not path.is_file():
        raise FileNotFoundError(f"PDF not found: {pdf_path}")

    doc = pymupdf.open(str(path))
    result = {
        "filename": path.name,
        "page_count": len(doc),
        "pages": []
    }

    ocr = None
    if run_ocr:
        try:
            from rapidocr_onnxruntime import RapidOCR
            ocr = RapidOCR()
        except ImportError:
            print("Warning: rapidocr_onnxruntime not installed. Skipping OCR.", file=sys.stderr)

    for pno in range(len(doc)):
        page = doc[pno]
        rect = page.rect
        w_mm = rect.width * 25.4 / 72.0
        h_mm = rect.height * 25.4 / 72.0

        pdata = {
            "page_num": pno + 1,
            "size_pt": [round(rect.width, 2), round(rect.height, 2)],
            "size_mm": [round(w_mm, 2), round(h_mm, 2)],
            "vector_path_count": len(page.get_drawings()),
            "embedded_images_count": len(page.get_images()),
            "raw_text_lines": [l.strip() for l in page.get_text().splitlines() if l.strip()],
            "ocr_text": []
        }

        if ocr and (len(pdata["raw_text_lines"]) < 5 or pdata["embedded_images_count"] > 0):
            pix = page.get_pixmap(dpi=dpi)
            ocr_res, _ = ocr(pix.tobytes("png"))
            if ocr_res:
                for item in ocr_res:
                    pdata["ocr_text"].append({
                        "text": item[1],
                        "confidence": round(float(item[2]), 2),
                        "bbox": item[0]
                    })

        result["pages"].append(pdata)

    return result

def main():
    parser = argparse.ArgumentParser(description="Extract geometry and text from PDF drawings")
    parser.add_argument("--input", "-i", required=True, help="Path to PDF")
    parser.add_argument("--output-json", "-o", help="Output JSON path")
    parser.add_argument("--no-ocr", action="store_true", help="Disable OCR")
    args = parser.parse_args()

    data = extract_pdf_data(args.input, run_ocr=not args.no_ocr)
    if args.output_json:
        Path(args.output_json).write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"Extraction saved to {args.output_json}")
    else:
        print(f"PDF: {data['filename']} ({data['page_count']} pages)")
        for p in data["pages"]:
            print(f"  Page {p['page_num']}: {p['size_mm'][0]}x{p['size_mm'][1]} mm | {p['vector_path_count']} vector paths | {len(p['raw_text_lines'])} raw lines | {len(p['ocr_text'])} OCR items")

if __name__ == "__main__":
    main()
