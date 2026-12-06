"""
Comprehensive Test Suite & Benchmark for /pdfanalyze
====================================================
Tests:
1. Synthetic multi-feature PDF creation (multi-column, math formulas, tables, vector drawings, scanned image)
2. Router classification accuracy
3. PyMuPDF layout & visual extraction
4. PDFPlumber tabular extraction
5. Standalone Neural OCR extraction on scanned page
6. Quality Gate audit execution
7. Orchestrator end-to-end integration & artifact generation
"""

import os
import sys
import unittest
import pymupdf

# Add package root to sys.path
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PACKAGE_ROOT = os.path.dirname(CURRENT_DIR)
sys.path.insert(0, PACKAGE_ROOT)

from pdfanalyze.traceability import TraceabilityStore
from pdfanalyze.router import DocumentRouter
from pdfanalyze.quality_gate import QualityGate
from pdfanalyze.synthesis import GravitySynthesizer
from pdfanalyze.orchestrator import Orchestrator
from pdfanalyze.engines import (
    PyMuPDFEngine,
    PDFPlumberTableEngine,
    StandaloneOCREngine
)

def create_synthetic_test_pdf(output_path: str):
    """
    Generates a 5-page test PDF incorporating:
    - Page 1: Heading hierarchy & standard single-column text
    - Page 2: Two-column layout
    - Page 3: Complex mathematical formulas & Greek symbols
    - Page 4: Data table with borders
    - Page 5: Scanned / raster-only page (text rendered as bitmap without text layer)
    """
    doc = pymupdf.open()
    
    # --- Page 1: Title & Single Column ---
    p1 = doc.new_page(width=595, height=842) # A4
    p1.insert_text((50, 60), "HỌC VIỆN KỸ THUẬT QUÂN SỰ", fontsize=16, fontname="helv", color=(0.5, 0, 0))
    p1.insert_text((50, 90), "Chương 1: Cơ Sở Thủy Khí Động Lực Học Chân Vịt Tàu Thủy", fontsize=14, fontname="helv")
    p1.insert_text((50, 130), 
        "Tài liệu này trình bày các nguyên lý cơ bản của lý thuyết dòng chảy bao quanh cánh chân vịt. "
        "Mục tiêu là xác định trường vận tốc, áp suất và các đặc trưng lực thủy động học tác dụng lên bề mặt cánh.",
        fontsize=11, fontname="helv"
    )
    p1.insert_text((50, 180), "1.1. Các Giả Thiết Thủy Động Cơ Bản", fontsize=12, fontname="helv")
    p1.insert_text((50, 205),
        "Dòng chất lỏng được xem là không nén được, đồng nhất và đẳng nhiệt. "
        "Số Reynolds đủ lớn để bỏ qua ảnh hưởng của ma sát phân tử trong vùng xa bề mặt cánh.",
        fontsize=11, fontname="helv"
    )

    # --- Page 2: Two-Column Layout ---
    p2 = doc.new_page(width=595, height=842)
    p2.insert_text((50, 50), "1.2. Phân Tích Trường Dòng Đa Cột", fontsize=13, fontname="helv")
    
    # Left column (x: 50 to 280)
    left_lines = [
        "Cột 1: Lý Thuyết Vận Tốc Cảm Ứng",
        "Khi chân vịt quay trong nước, các cánh",
        "tạo ra sự thay đổi động lượng.",
        "Dòng xoáy được hình thành tại mép sau",
        "và phát triển về phía hạ lưu.",
        "Áp suất mặt hút giảm xuống rất thấp,",
        "có thể dẫn đến hiện tượng bọt khí."
    ]
    for i, line in enumerate(left_lines):
        p2.insert_text((50, 80 + i * 20), line, fontsize=10, fontname="helv")

    # Right column (x: 320 to 550)
    right_lines = [
        "Cột 2: Lực Nâng Và Lực Cản Cánh",
        "Lực nâng sinh ra chủ yếu do chênh lệch",
        "áp suất giữa mặt đẩy và mặt hút.",
        "Hệ số lực nâng CL phụ thuộc vào góc tới",
        "và hình dạng profin cánh.",
        "Hiệu suất chân vịt đạt cực đại khi",
        "tổn hao cảm ứng và ma sát nhỏ nhất."
    ]
    for i, line in enumerate(right_lines):
        p2.insert_text((320, 80 + i * 20), line, fontsize=10, fontname="helv")

    # --- Page 3: Math Formulas & Vector Drawing ---
    p3 = doc.new_page(width=595, height=842)
    p3.insert_text((50, 50), "1.3. Hệ Thống Phương Trình Thủy Động", fontsize=13, fontname="helv")
    
    # Mathematical equations
    p3.insert_text((50, 90), "Hệ số lực đẩy không thứ nguyên:", fontsize=11, fontname="helv")
    p3.insert_text((70, 120), "K_T = T / (rho * n^2 * D^4)", fontsize=13, fontname="helv")
    
    p3.insert_text((50, 160), "Hệ số mô men quay không thứ nguyên:", fontsize=11, fontname="helv")
    p3.insert_text((70, 190), "K_Q = Q / (rho * n^2 * D^5)", fontsize=13, fontname="helv")
    
    p3.insert_text((50, 230), "Phương trình liên tục với ký hiệu Hy Lạp:", fontsize=11, fontname="helv")
    p3.insert_text((70, 260), "div(V) = partial(rho) / partial(t) + nabla * (rho * V) = 0", fontsize=12, fontname="helv")
    p3.insert_text((70, 285), "Góc trượt alpha = theta - arctan(V_A / (2 * pi * n * r))", fontsize=12, fontname="helv")

    # Vector technical drawing (Airfoil shape approximation)
    shape = p3.new_shape()
    shape.draw_rect(pymupdf.Rect(50, 340, 540, 500))
    shape.finish(color=(0.8, 0, 0), width=1)
    
    # Airfoil contour
    shape.draw_line(pymupdf.Point(80, 420), pymupdf.Point(200, 370))
    shape.draw_line(pymupdf.Point(200, 370), pymupdf.Point(500, 420))
    shape.draw_line(pymupdf.Point(500, 420), pymupdf.Point(200, 450))
    shape.draw_line(pymupdf.Point(200, 450), pymupdf.Point(80, 420))
    shape.finish(color=(0, 0, 0.8), fill=(0.9, 0.95, 1.0), width=1.5)
    shape.commit()
    p3.insert_text((220, 520), "Hình 1.1: Sơ đồ profin cánh thủy động học và góc tới", fontsize=10, fontname="helv")

    # --- Page 4: Data Table ---
    p4 = doc.new_page(width=595, height=842)
    p4.insert_text((50, 50), "1.4. Bảng Phân Bố Hình Học Cánh Chân Vịt B-Series", fontsize=13, fontname="helv")
    
    # Draw table borders
    t_shape = p4.new_shape()
    top_y = 90
    row_h = 25
    col_xs = [50, 120, 220, 320, 420, 520]
    
    # Horizontal grid lines
    for r in range(6):
        y = top_y + r * row_h
        t_shape.draw_line(pymupdf.Point(col_xs[0], y), pymupdf.Point(col_xs[-1], y))
        
    # Vertical grid lines
    for x in col_xs:
        t_shape.draw_line(pymupdf.Point(x, top_y), pymupdf.Point(x, top_y + 5 * row_h))
    t_shape.finish(color=(0.2, 0.2, 0.2), width=1)
    t_shape.commit()

    # Table headers
    headers = ["Bán kính r/R", "Dây cánh c/D", "Bước P/D", "Góc nghiêng", "Chiều dày t/c"]
    for c, h in enumerate(headers):
        p4.insert_text((col_xs[c] + 6, top_y + 17), h, fontsize=9, fontname="helv")
        
    # Table rows
    table_data = [
        ["0.20", "0.156", "1.000", "0.00", "0.205"],
        ["0.40", "0.210", "1.000", "2.15", "0.142"],
        ["0.60", "0.245", "1.000", "5.30", "0.088"],
        ["0.80", "0.220", "1.000", "8.70", "0.045"],
    ]
    for r_idx, row in enumerate(table_data):
        y_text = top_y + (r_idx + 1) * row_h + 17
        for c_idx, val in enumerate(row):
            p4.insert_text((col_xs[c_idx] + 15, y_text), val, fontsize=9, fontname="helv")

    # --- Page 5: Scanned / Raster-Only Page ---
    # Create an image containing text, then insert only as an image (no text layer)
    p5 = doc.new_page(width=595, height=842)
    # Temporary page to render to pixmap
    temp_doc = pymupdf.open()
    temp_p = temp_doc.new_page(width=595, height=842)
    temp_p.insert_text((60, 100), "TÀI LIỆU SCAN LỊCH SỬ - THỬ NGHIỆM MÔ HÌNH", fontsize=15, fontname="helv")
    temp_p.insert_text((60, 150), "Kết quả đo lực kéo tại bể thử Wageningen Marin 1984.", fontsize=12, fontname="helv")
    temp_p.insert_text((60, 190), "Hệ số lực đẩy đo được KT = 0.245, KQ = 0.0385 tại J = 0.6.", fontsize=12, fontname="helv")
    temp_p.insert_text((60, 230), "Hiện tượng xâm thực bắt đầu xuất hiện tại mép hút khi sigma = 1.25.", fontsize=12, fontname="helv")
    pix = temp_p.get_pixmap(dpi=150)
    temp_doc.close()
    
    # Insert pixmap as bitmap image on Page 5
    p5.insert_image(p5.rect, pixmap=pix)

    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
    doc.save(output_path)
    doc.close()
    print(f"Synthetic test PDF created at: {output_path}")

class TestPDFAnalyzePipeline(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.test_dir = os.path.join(PACKAGE_ROOT, "tests", "fixtures")
        os.makedirs(cls.test_dir, exist_ok=True)
        cls.test_pdf = os.path.join(cls.test_dir, "synthetic_propeller_doc.pdf")
        create_synthetic_test_pdf(cls.test_pdf)
        cls.output_dir = os.path.join(PACKAGE_ROOT, "tests", "output")

    def test_01_router_classification(self):
        router = DocumentRouter(self.test_pdf)
        classification = router.analyze()
        
        self.assertEqual(classification["total_pages"], 5)
        self.assertTrue(classification["has_tables"])
        self.assertTrue(classification["has_equations"])
        self.assertTrue(classification["has_multi_column"])
        self.assertTrue(classification["has_scanned_pages"])
        self.assertGreater(classification["total_drawings"], 0)
        print("[TEST PASSED] DocumentRouter classification accuracy.")

    def test_02_traceability_store(self):
        store = TraceabilityStore(self.test_pdf, output_base_dir=self.output_dir, run_id="test_run_traceability")
        self.assertTrue(len(store.sha256) == 64)
        self.assertTrue(os.path.isdir(store.run_dir))
        self.assertTrue(os.path.isdir(store.images_dir))
        self.assertTrue(os.path.isdir(store.tables_dir))
        
        elem_id = store.register_element("table", 4, [50, 90, 520, 215], "tables/tab_01.csv", "PDFPlumber")
        self.assertTrue(elem_id.startswith("tab_p4_"))
        
        manifest_path = store.finalize_manifest({"test": True})
        self.assertTrue(os.path.exists(manifest_path))
        print("[TEST PASSED] TraceabilityStore SHA-256 and manifest tracking.")

    def test_03_pymupdf_extraction(self):
        store = TraceabilityStore(self.test_pdf, output_base_dir=self.output_dir, run_id="test_run_pymupdf")
        engine = PyMuPDFEngine()
        result = engine.extract(self.test_pdf, {}, store, {"render_dpi": 150})
        
        self.assertEqual(result.total_pages, 5)
        self.assertGreater(len(result.blocks), 10)
        self.assertGreater(len(result.equations), 0)
        self.assertGreater(len(result.images), 0)
        self.assertEqual(len(result.page_renders), 5)
        print(f"[TEST PASSED] PyMuPDF extracted {len(result.blocks)} blocks, {len(result.equations)} equations, {len(result.images)} graphics.")

    def test_04_pdfplumber_tables(self):
        store = TraceabilityStore(self.test_pdf, output_base_dir=self.output_dir, run_id="test_run_plumber")
        table_engine = PDFPlumberTableEngine()
        tables = table_engine.extract_tables(self.test_pdf, store, {"render_dpi": 150})
        
        self.assertGreaterEqual(len(tables), 1)
        tab = tables[0]
        self.assertEqual(tab.page, 4)
        self.assertGreaterEqual(tab.row_count, 4)
        self.assertIn("Bán kính", tab.markdown_content)
        self.assertTrue(os.path.exists(os.path.join(store.tables_dir, f"{tab.table_id}.csv")))
        print(f"[TEST PASSED] PDFPlumber extracted table on Page {tab.page} with {tab.row_count} rows.")

    def test_05_standalone_ocr(self):
        store = TraceabilityStore(self.test_pdf, output_base_dir=self.output_dir, run_id="test_run_ocr")
        ocr_engine = StandaloneOCREngine()
        self.assertTrue(ocr_engine.is_available())
        
        # Run OCR specifically on Page 5 (the scanned raster page)
        ocr_res = ocr_engine.extract(self.test_pdf, {}, store, {"ocr_pages": [5], "render_dpi": 150})
        self.assertGreater(len(ocr_res.blocks), 0)
        full_text = " ".join(b.text for b in ocr_res.blocks)
        self.assertTrue("SCAN" in full_text or "THỬ NGHIỆM" in full_text or "Wageningen" in full_text or "KT" in full_text)
        print(f"[TEST PASSED] Standalone RapidOCR successfully extracted text from scanned Page 5: '{full_text[:60]}...'")

    def test_06_orchestrator_end_to_end(self):
        orchestrator = Orchestrator(
            mode="standard",
            output_dir=self.output_dir,
            render_dpi=150,
            max_retries=1
        )
        res = orchestrator.process_file(self.test_pdf)
        
        self.assertIn(res["status"], ("PASS", "WARNING"))
        self.assertTrue(os.path.exists(res["manifest_path"]))
        self.assertTrue(os.path.exists(res["quality_report"]))
        self.assertTrue(os.path.exists(res["synthesized_files"]["main_text"]))
        self.assertTrue(os.path.exists(res["synthesized_files"]["study_guide"]))
        self.assertTrue(os.path.exists(res["synthesized_files"]["equation_catalog"]))
        self.assertTrue(os.path.exists(res["synthesized_files"]["table_catalog"]))
        print("[TEST PASSED] Orchestrator end-to-end executed successfully with all synthesized artifacts.")

if __name__ == "__main__":
    unittest.main()
