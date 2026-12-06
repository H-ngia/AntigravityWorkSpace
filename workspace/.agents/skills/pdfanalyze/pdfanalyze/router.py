"""
Document Router for /pdfanalyze
================================
Classifies PDF documents at both document-level and page-level.
Detects:
- Text layer presence & quality
- Scanned / Image-only pages
- Multi-column reading orders
- Table-heavy layouts
- Math-heavy pages (formulas, Greek symbols, integrals, super/subscripts)
- Vector graphics, technical diagrams & charts
- Corrupted text layer (mojibake / bad ToUnicode)
- Mixed document structures
"""

import os
import re
from typing import Dict, Any, List
import pymupdf

class DocumentRouter:
    # Common math symbols & Greek alphabet patterns in technical documents
    GREEK_SYMBOLS = set("αβγδεζηθικλμνξοπρστυφχψωΑΒΓΔΕΖΗΘΙΚΛΜΝΞΟΠΡΣΤΥΦΧΨΩ")
    GREEK_WORDS = {"alpha", "beta", "gamma", "delta", "epsilon", "zeta", "eta", "theta", "iota", "kappa",
                   "lambda", "mu", "nu", "xi", "pi", "rho", "sigma", "tau", "phi", "chi", "psi", "omega"}
    MATH_OPERATORS = set("±×÷≈≠≤≥∑∏∫∂∇√∞∈∉⊂⊃∪∩∧∨¬⇒⇔≡≈∝⊥∠")
    MATH_KEYWORDS = {"sin", "cos", "tan", "log", "exp", "lim", "det", "dx", "dt", "dz", "Re", "Pr", "Nu", "Ma",
                     "partial", "nabla", "div", "grad", "curl", "sum", "int", "arctan", "arcsin", "arccos"}

    def __init__(self, pdf_path: str):
        self.pdf_path = os.path.abspath(pdf_path)
        if not os.path.exists(self.pdf_path):
            raise FileNotFoundError(f"PDF not found: {self.pdf_path}")

    def analyze(self) -> Dict[str, Any]:
        doc = pymupdf.open(self.pdf_path)
        total_pages = len(doc)
        
        pages_analysis: List[Dict[str, Any]] = []
        overall_types = set()
        total_text_chars = 0
        total_images = 0
        total_drawings = 0
        
        for pno in range(total_pages):
            page = doc[pno]
            p_res = self._analyze_page(page, pno + 1)
            pages_analysis.append(p_res)
            
            for t in p_res["detected_types"]:
                overall_types.add(t)
            total_text_chars += p_res["char_count"]
            total_images += p_res["image_count"]
            total_drawings += p_res["drawing_count"]
            
        doc.close()
        
        # Determine primary strategy
        strategy = self._select_strategy(overall_types, total_pages, pages_analysis)
        
        classification = {
            "file_name": os.path.basename(self.pdf_path),
            "total_pages": total_pages,
            "overall_types": sorted(list(overall_types)),
            "is_mixed": len(overall_types) > 1,
            "has_scanned_pages": "scanned_image_only" in overall_types,
            "has_equations": "math_heavy" in overall_types,
            "has_tables": "table_heavy" in overall_types,
            "has_multi_column": "multi_column" in overall_types,
            "total_text_chars": total_text_chars,
            "total_images": total_images,
            "total_drawings": total_drawings,
            "recommended_strategy": strategy,
            "pages": pages_analysis
        }
        return classification

    def _analyze_page(self, page: pymupdf.Page, page_num: int) -> Dict[str, Any]:
        rect = page.rect
        page_area = rect.width * rect.height
        
        # 1. Text analysis
        text = page.get_text("text")
        char_count = len(text.strip())
        blocks = page.get_text("blocks") # (x0, y0, x1, y1, text, block_no, block_type)
        text_blocks = [b for b in blocks if b[6] == 0] # type 0 = text
        
        # Check corrupted text (replacement chars \ufffd, control chars)
        corrupted = False
        if char_count > 0:
            bad_chars = sum(1 for c in text if c == '\ufffd' or (ord(c) < 32 and c not in '\n\r\t'))
            if bad_chars / char_count > 0.08:
                corrupted = True
                
        # 2. Images analysis
        images = page.get_images(full=True)
        image_count = len(images)
        image_area_sum = 0
        for img in images:
            try:
                # Attempt to get image rect on page
                img_rects = page.get_image_rects(img[0])
                for r in img_rects:
                    image_area_sum += r.width * r.height
            except Exception:
                pass
                
        # 3. Vector drawings
        drawings = page.get_drawings()
        drawing_count = len(drawings)
        
        # 4. Multi-column heuristic: check distribution of block left coordinates (x0)
        multi_column = False
        if len(text_blocks) >= 4:
            mid_x = rect.width / 2.0
            left_col = sum(1 for b in text_blocks if b[2] < mid_x + 20 and b[0] < mid_x - 40)
            right_col = sum(1 for b in text_blocks if b[0] > mid_x - 20 and b[2] > mid_x + 40)
            if left_col >= 2 and right_col >= 2:
                multi_column = True
                
        # 5. Math heuristic: count Greek symbols, math operators, equation keywords
        math_score = 0
        for char in text:
            if char in self.GREEK_SYMBOLS:
                math_score += 2
            elif char in self.MATH_OPERATORS:
                math_score += 3
                
        for kw in self.MATH_KEYWORDS:
            math_score += len(re.findall(r'\b' + re.escape(kw) + r'\b', text, re.IGNORECASE)) * 2

        for gw in self.GREEK_WORDS:
            math_score += len(re.findall(r'\b' + re.escape(gw) + r'\b', text, re.IGNORECASE)) * 2

        # Subscripts (e.g., K_T, V_A) and superscripts (e.g., n^2, D^4)
        subscripts = len(re.findall(r'\b[A-Za-z]_[A-Za-z0-9]+\b', text))
        superscripts = len(re.findall(r'\b[A-Za-z0-9]+\^[0-9]+\b', text))
        math_score += (subscripts * 2) + (superscripts * 2)
            
        math_heavy = (math_score >= 10) or (math_score >= 5 and char_count < 800)
        
        # 6. Table heuristic: horizontal/vertical lines in drawings + tabular alignment
        table_heavy = False
        h_lines = 0
        v_lines = 0
        for d in drawings:
            r = d.get("rect")
            if r:
                if abs(r.height) <= 3 and r.width > 60:
                    h_lines += 1
                if abs(r.width) <= 3 and r.height > 40:
                    v_lines += 1
            for it in d.get("items", []):
                if it[0] == "l":
                    p1, p2 = it[1], it[2]
                    if abs(p1.y - p2.y) <= 3 and abs(p1.x - p2.x) > 40:
                        h_lines += 1
                    elif abs(p1.x - p2.x) <= 3 and abs(p1.y - p2.y) > 30:
                        v_lines += 1
                elif it[0] == "re":
                    r_it = it[1]
                    if abs(r_it.height) <= 3 and r_it.width > 60:
                        h_lines += 1
                    elif abs(r_it.width) <= 3 and r_it.height > 40:
                        v_lines += 1
                        
        if (h_lines >= 3 and v_lines >= 2) or (h_lines >= 4):
            table_heavy = True
            
        # 7. Scanned detection: negligible text + large image covering > 60% of page
        scanned = False
        if char_count < 60 and (image_count >= 1 or (image_area_sum / max(1, page_area) > 0.5)):
            scanned = True
        elif char_count == 0:
            scanned = True

        # Classify detected types
        detected = []
        if corrupted:
            detected.append("corrupted_text")
        if scanned:
            detected.append("scanned_image_only")
        else:
            detected.append("text_clean")
            if multi_column:
                detected.append("multi_column")
            if math_heavy:
                detected.append("math_heavy")
            if table_heavy:
                detected.append("table_heavy")
            if drawing_count >= 8 and not table_heavy:
                detected.append("vector_graphics")
                
        return {
            "page": page_num,
            "page_number": page_num,
            "width": round(rect.width, 2),
            "height": round(rect.height, 2),
            "char_count": char_count,
            "block_count": len(text_blocks),
            "image_count": image_count,
            "drawing_count": drawing_count,
            "math_score": math_score,
            "detected_types": detected,
            "multi_column": multi_column,
            "is_scanned": scanned,
            "is_corrupted": corrupted
        }

    def _select_strategy(self, overall_types: set, total_pages: int, pages: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Dynamically recommends the optimal extraction strategy & engine.
        """
        strategy = {
            "primary_engine": "pymupdf_enhanced",
            "secondary_engine": "pdfplumber",
            "ocr_required": "scanned_image_only" in overall_types or "corrupted_text" in overall_types,
            "ocr_pages": [p["page"] for p in pages if p["is_scanned"] or p["is_corrupted"]],
            "deep_table_mode": "table_heavy" in overall_types,
            "math_preservation_mode": "math_heavy" in overall_types,
            "column_reading_order": "multi_column" in overall_types
        }
        
        if strategy["ocr_required"] and len(strategy["ocr_pages"]) == total_pages:
            strategy["primary_engine"] = "neural_ocr_pipeline"
            
        return strategy
