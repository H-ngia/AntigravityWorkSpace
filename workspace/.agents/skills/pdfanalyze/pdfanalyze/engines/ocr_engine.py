"""
Standalone Neural OCR Engine for /pdfanalyze
=============================================
Provides pure neural-network text detection and recognition for:
- Scanned PDF documents
- Image-only pages
- Text embedded within raster charts and diagrams
- Corrupted text layers (recovering actual visual text)
Powered by RapidOCR (ONNX Runtime, runs 100% offline).
"""

import os
from typing import Dict, Any, List, Optional
import pymupdf
import numpy as np

from .base import BaseExtractionEngine, ExtractedBlock, ExtractionResult

class StandaloneOCREngine(BaseExtractionEngine):
    def __init__(self):
        self._ocr = None
        self.version = "1.2.3"

    def _get_ocr(self):
        if self._ocr is None:
            from rapidocr_onnxruntime import RapidOCR
            self._ocr = RapidOCR()
        return self._ocr

    def get_name(self) -> str:
        return "RapidOCR-NeuralEngine"

    def get_version(self) -> str:
        return self.version

    def is_available(self) -> bool:
        try:
            import rapidocr_onnxruntime
            return True
        except ImportError:
            return False

    def extract_page_ocr(self, page_pixmap: pymupdf.Pixmap, page_num: int) -> List[ExtractedBlock]:
        """
        Runs OCR on a single rendered page pixmap.
        """
        ocr = self._get_ocr()
        # Convert pixmap to numpy array (RGB)
        img_array = np.frombuffer(page_pixmap.samples, dtype=np.uint8).reshape(
            (page_pixmap.height, page_pixmap.width, page_pixmap.n)
        )
        if page_pixmap.n == 4: # RGBA -> RGB
            img_array = img_array[:, :, :3]
            
        result, _ = ocr(img_array)
        blocks = []
        if not result:
            return blocks
            
        # Scaling factor from render pixmap back to PDF points
        scale_x = page_pixmap.width / 595.0 # default reference, or caller handles
        
        for idx, item in enumerate(result):
            # item = [box_points, text, confidence]
            box_points = item[0]
            text = item[1].strip()
            conf = float(item[2])
            
            if not text:
                continue
                
            xs = [pt[0] for pt in box_points]
            ys = [pt[1] for pt in box_points]
            bbox = [round(min(xs), 2), round(min(ys), 2), round(max(xs), 2), round(max(ys), 2)]
            
            block = ExtractedBlock(
                page=page_num,
                bbox=bbox,
                text=text,
                block_type="text",
                reading_order_idx=idx + 1
            )
            blocks.append(block)
            
        return blocks

    def extract(self, pdf_path: str, classification: Dict[str, Any],
                traceability, options: Dict[str, Any]) -> ExtractionResult:
        traceability.record_engine_version(self.get_name(), self.get_version())
        doc = pymupdf.open(pdf_path)
        total_pages = len(doc)
        
        result = ExtractionResult(
            engine_name=self.get_name(),
            engine_version=self.get_version(),
            total_pages=total_pages
        )
        
        dpi = options.get("render_dpi", 200) # Higher DPI for OCR
        zoom = dpi / 72.0
        mat = pymupdf.Matrix(zoom, zoom)
        
        ocr_pages = options.get("ocr_pages")
        if not ocr_pages:
            # Default to all pages if not specified
            ocr_pages = list(range(1, total_pages + 1))
            
        md_lines = []
        for pno in range(total_pages):
            page_num = pno + 1
            page = doc[pno]
            
            # Render page
            pix = page.get_pixmap(matrix=mat, alpha=False)
            render_filename = f"page_{page_num:04d}.png"
            render_path = os.path.join(traceability.page_renders_dir, render_filename)
            pix.save(render_path)
            result.page_renders[page_num] = render_path
            
            if page_num in ocr_pages:
                traceability.log(f"Running Neural OCR on Page {page_num}...")
                blocks = self.extract_page_ocr(pix, page_num)
                result.blocks.extend(blocks)
                
                md_lines.append(f"\n\n<!-- PAGE {page_num} OCR START -->\n")
                for b in blocks:
                    md_lines.append(f"{b.text}\n")
                    traceability.register_element(
                        element_type="ocr_text_block",
                        page=page_num,
                        bbox=b.bbox,
                        content_ref=b.text[:60],
                        engine_source=self.get_name(),
                        quality_status="PASS"
                    )
                md_lines.append(f"<!-- PAGE {page_num} OCR END -->\n")
                
        doc.close()
        result.full_markdown = "\n".join(md_lines)
        return result
