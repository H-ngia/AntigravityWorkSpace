"""
PyMuPDF Extraction Engine for /pdfanalyze
==========================================
Core foundation engine for:
- Precise bounding-box coordinate tracking
- Two-column reading order restoration
- Font size, style & heading hierarchy detection
- Embedded raster image extraction
- Vector drawing & technical diagram region rendering
- Math equation detection with image cropping for verification
- Full-page verification render generation (150-300 DPI)
"""

import os
import re
from typing import Dict, Any, List, Optional
import pymupdf

from .base import BaseExtractionEngine, ExtractedBlock, ExtractedImage, ExtractedEquation, ExtractionResult

class PyMuPDFEngine(BaseExtractionEngine):
    GREEK_SYMBOLS = set("αβγδεζηθικλμνξοπρστυφχψωΑΒΓΔΕΖΗΘΙΚΛΜΝΞΟΠΡΣΤΥΦΧΨΩ")
    MATH_SYMBOLS = set("±×÷≈≠≤≥∑∏∫∂∇√∞∈∉⊂⊃∪∩∧∨¬⇒⇔≡≈∝⊥∠+-/*=^~")

    def __init__(self):
        self.version = pymupdf.__version__

    def get_name(self) -> str:
        return "PyMuPDF"

    def get_version(self) -> str:
        return self.version

    def is_available(self) -> bool:
        return True

    def extract(self, pdf_path: str, classification: Dict[str, Any],
                traceability, options: Dict[str, Any]) -> ExtractionResult:
        traceability.record_engine_version(self.get_name(), self.get_version())
        doc = pymupdf.open(pdf_path)
        total_pages = len(doc)
        
        result = ExtractionResult(
            engine_name=self.get_name(),
            engine_version=self.get_version(),
            total_pages=total_pages,
            metadata=doc.metadata or {}
        )
        
        dpi = options.get("render_dpi", 150)
        zoom = dpi / 72.0
        mat = pymupdf.Matrix(zoom, zoom)
        
        reading_idx = 0
        md_lines = []
        
        for pno in range(total_pages):
            page = doc[pno]
            page_num = pno + 1
            rect = page.rect
            is_multi_col = False
            
            # Check classification for this page
            if "pages" in classification and pno < len(classification["pages"]):
                is_multi_col = classification["pages"][pno].get("multi_column", False)
                
            # 1. Render page image for QA verification
            render_filename = f"page_{page_num:04d}.png"
            render_path = os.path.join(traceability.page_renders_dir, render_filename)
            pix = page.get_pixmap(matrix=mat, alpha=False)
            pix.save(render_path)
            result.page_renders[page_num] = render_path
            
            md_lines.append(f"\n\n<!-- PAGE {page_num} START -->\n")
            
            # 2. Extract detailed text blocks with font & layout analysis
            page_dict = page.get_text("dict", flags=pymupdf.TEXTFLAGS_SEARCH)
            raw_blocks = page_dict.get("blocks", [])
            
            # Filter and sort text blocks by reading order
            text_blocks_meta = []
            for b in raw_blocks:
                if b.get("type") == 0: # text block
                    bbox = b["bbox"]
                    # Extract lines text and font size stats
                    block_text_lines = []
                    font_sizes = []
                    is_bold = False
                    is_italic = False
                    font_name = ""
                    
                    for line in b.get("lines", []):
                        line_text = "".join(span.get("text", "") for span in line.get("spans", []))
                        block_text_lines.append(line_text)
                        for span in line.get("spans", []):
                            font_sizes.append(span.get("size", 10.0))
                            flags = span.get("flags", 0)
                            if flags & 2: # italic
                                is_italic = True
                            if flags & 16: # bold
                                is_bold = True
                            if not font_name and span.get("font"):
                                font_name = span.get("font")
                                
                    full_text = "\n".join(block_text_lines).strip()
                    if full_text:
                        avg_font_size = sum(font_sizes) / len(font_sizes) if font_sizes else 10.0
                        text_blocks_meta.append({
                            "bbox": bbox,
                            "text": full_text,
                            "font_size": avg_font_size,
                            "font_name": font_name,
                            "is_bold": is_bold,
                            "is_italic": is_italic
                        })
                        
            # Sort blocks by column if multi-column
            if is_multi_col and len(text_blocks_meta) > 1:
                mid_x = rect.width / 2.0
                left_col = [b for b in text_blocks_meta if (b["bbox"][0] + b["bbox"][2]) / 2.0 < mid_x]
                right_col = [b for b in text_blocks_meta if (b["bbox"][0] + b["bbox"][2]) / 2.0 >= mid_x]
                left_col.sort(key=lambda b: b["bbox"][1])
                right_col.sort(key=lambda b: b["bbox"][1])
                sorted_blocks = left_col + right_col
            else:
                sorted_blocks = sorted(text_blocks_meta, key=lambda b: b["bbox"][1])
                
            # Classify block type (headings vs body)
            median_size = 10.0
            if sorted_blocks:
                all_sizes = sorted([b["font_size"] for b in sorted_blocks])
                median_size = all_sizes[len(all_sizes) // 2]
                
            for b in sorted_blocks:
                reading_idx += 1
                b_text = b["text"]
                b_size = b["font_size"]
                b_type = "text"
                
                if b_size >= median_size * 1.5 and len(b_text) < 120 and "\n" not in b_text:
                    b_type = "heading1"
                    md_lines.append(f"\n# {b_text}\n")
                elif b_size >= median_size * 1.25 and len(b_text) < 160:
                    b_type = "heading2"
                    md_lines.append(f"\n## {b_text}\n")
                elif b["is_bold"] and b_size >= median_size * 1.1 and len(b_text) < 180:
                    b_type = "heading3"
                    md_lines.append(f"\n### {b_text}\n")
                else:
                    md_lines.append(f"\n{b_text}\n")
                    
                ext_block = ExtractedBlock(
                    page=page_num,
                    bbox=[round(v, 2) for v in b["bbox"]],
                    text=b_text,
                    block_type=b_type,
                    font_name=b["font_name"],
                    font_size=round(b_size, 2),
                    is_bold=b["is_bold"],
                    is_italic=b["is_italic"],
                    reading_order_idx=reading_idx
                )
                result.blocks.append(ext_block)
                traceability.register_element(
                    element_type="text_block",
                    page=page_num,
                    bbox=ext_block.bbox,
                    content_ref=b_text[:60],
                    engine_source=self.get_name(),
                    quality_status="PASS",
                    metadata={"font_size": b_size, "type": b_type}
                )
                
                # Check for Math Equation inside block
                if self._is_math_block(b_text):
                    self._extract_equation_crop(page, ext_block, traceability, result, mat)

            # 3. Extract Embedded Raster Images
            img_list = page.get_images(full=True)
            for img_idx, img_info in enumerate(img_list):
                xref = img_info[0]
                base_image = doc.extract_image(xref)
                if base_image:
                    img_bytes = base_image["image"]
                    img_ext = base_image["ext"]
                    w = base_image["width"]
                    h = base_image["height"]
                    
                    # Filter out tiny icons / bullet points (< 32x32)
                    if w >= 32 and h >= 32:
                        img_id = f"img_p{page_num}_{img_idx+1:03d}"
                        img_filename = f"{img_id}.{img_ext}"
                        img_saved_path = os.path.join(traceability.images_dir, img_filename)
                        with open(img_saved_path, "wb") as f_img:
                            f_img.write(img_bytes)
                            
                        # Try to find bounding box on page
                        bbox = None
                        try:
                            rects = page.get_image_rects(xref)
                            if rects:
                                bbox = [round(v, 2) for v in rects[0]]
                        except Exception:
                            pass
                            
                        ext_img = ExtractedImage(
                            image_id=img_id,
                            page=page_num,
                            bbox=bbox,
                            image_type="embedded_raster",
                            saved_path=img_saved_path,
                            relative_path=f"images/{img_filename}",
                            width=w,
                            height=h,
                            format=img_ext.upper()
                        )
                        result.images.append(ext_img)
                        traceability.register_element(
                            element_type="image",
                            page=page_num,
                            bbox=bbox,
                            content_ref=f"images/{img_filename}",
                            engine_source=self.get_name(),
                            quality_status="PASS",
                            metadata={"width": w, "height": h, "format": img_ext}
                        )
                        md_lines.append(f"\n![Image {img_id}]({ext_img.relative_path})\n")

            # 4. Extract Vector Drawings & Technical Diagrams
            drawings = page.get_drawings()
            if len(drawings) >= 12: # Significant vector diagram on page
                try:
                    # Compute union bounding box of vector paths
                    d_rects = [d["rect"] for d in drawings if d.get("rect") and d["rect"].width > 5 and d["rect"].height > 5]
                    if d_rects:
                        u_rect = d_rects[0]
                        for r in d_rects[1:]:
                            u_rect = u_rect | r
                            
                        # If vector area is substantial (> 100x100 points)
                        if u_rect.width >= 80 and u_rect.height >= 60:
                            v_clip = u_rect & page.rect
                            v_pix = page.get_pixmap(matrix=mat, clip=v_clip, alpha=False)
                            v_id = f"diag_p{page_num}_001"
                            v_filename = f"{v_id}.png"
                            v_path = os.path.join(traceability.images_dir, v_filename)
                            v_pix.save(v_path)
                            
                            ext_v_img = ExtractedImage(
                                image_id=v_id,
                                page=page_num,
                                bbox=[round(v, 2) for v in v_clip],
                                image_type="vector_drawing_render",
                                saved_path=v_path,
                                relative_path=f"images/{v_filename}",
                                width=v_pix.width,
                                height=v_pix.height,
                                format="PNG",
                                caption=f"Vector Technical Diagram on Page {page_num}"
                            )
                            result.images.append(ext_v_img)
                            traceability.register_element(
                                element_type="diagram",
                                page=page_num,
                                bbox=ext_v_img.bbox,
                                content_ref=f"images/{v_filename}",
                                engine_source=self.get_name(),
                                quality_status="PASS",
                                metadata={"drawing_paths": len(drawings)}
                            )
                            md_lines.append(f"\n![Diagram {v_id}]({ext_v_img.relative_path})\n")
                except Exception as e:
                    traceability.log(f"Warning vector drawing render on page {page_num}: {e}")

            md_lines.append(f"\n<!-- PAGE {page_num} END -->\n")

        doc.close()
        result.full_markdown = "".join(md_lines)
        return result

    def _is_math_block(self, text: str) -> bool:
        # Heuristic: contains Greek symbol, math operator, or common formula structures
        has_symbol = any(c in self.GREEK_SYMBOLS or c in self.MATH_SYMBOLS for c in text)
        has_eq_sign = "=" in text and any(c.isalpha() for c in text)
        has_math_pattern = re.search(r'\b(d[xyz]/d[txyz]|sin|cos|tan|exp|lim|Re|Pr|Ma)\b', text) is not None
        return has_symbol and (has_eq_sign or has_math_pattern)

    def _extract_equation_crop(self, page: pymupdf.Page, block: ExtractedBlock,
                               traceability, result: ExtractionResult, mat: pymupdf.Matrix):
        try:
            bbox = pymupdf.Rect(block.bbox)
            # Expand bbox slightly for margins
            bbox.x0 = max(0, bbox.x0 - 5)
            bbox.y0 = max(0, bbox.y0 - 5)
            bbox.x1 = min(page.rect.width, bbox.x1 + 5)
            bbox.y1 = min(page.rect.height, bbox.y1 + 5)
            
            pix = page.get_pixmap(matrix=mat, clip=bbox, alpha=False)
            eq_idx = len(result.equations) + 1
            eq_id = f"eq_p{block.page}_{eq_idx:03d}"
            eq_filename = f"{eq_id}.png"
            eq_crop_path = os.path.join(traceability.equations_dir, eq_filename)
            pix.save(eq_crop_path)
            
            # Simple LaTeX formatter approximation
            latex_approx = block.text.replace(" ", "\\ ").replace("*", "\\cdot ")
            
            eq_elem = ExtractedEquation(
                equation_id=eq_id,
                page=block.page,
                bbox=block.bbox,
                raw_text=block.text,
                latex_repr=f"\\begin{{equation}}\n{latex_approx}\n\\end{{equation}}",
                is_display_math=True,
                symbols_detected=[c for c in block.text if c in self.GREEK_SYMBOLS or c in self.MATH_SYMBOLS],
                image_crop_path=eq_crop_path,
                quality_status="PASS"
            )
            result.equations.append(eq_elem)
            traceability.register_element(
                element_type="equation",
                page=block.page,
                bbox=block.bbox,
                content_ref=f"equations/{eq_filename}",
                engine_source=self.get_name(),
                quality_status="PASS",
                metadata={"raw_text": block.text[:60]}
            )
        except Exception as e:
            traceability.log(f"Equation crop error: {e}")
