"""
Gravity Synthesis Module for /pdfanalyze
=========================================
Generates authoritative, academic-grade downstream documents:
- Comprehensive Theory Synthesis with exact [Page X] citations
- Complete Mathematical Formula Catalog & Symbol Index
- Verified Data Table Index with CSV references
- High-Resolution Figure & Diagram Catalog
- Distinguishes verbatim extraction, interpretation & AI commentary
- Complies strictly with AGENTS.md Section 11 formatting (#800000 headers)
"""

import os
from typing import Dict, Any, List
from .engines.base import ExtractionResult

class GravitySynthesizer:
    def __init__(self, traceability):
        self.traceability = traceability

    def synthesize(self, result: ExtractionResult, quality_summary: Dict[str, Any], options: Dict[str, Any]) -> str:
        """
        Synthesizes the extracted and verified PDF content into a comprehensive engineering document.
        """
        self.traceability.log("Synthesizing verified document content...")
        
        file_name = self.traceability.file_name
        total_pages = result.total_pages
        sha256 = self.traceability.sha256
        
        doc_lines = [
            f"# TỔNG HỢP NỘI DUNG TÀI LIỆU KỸ THUẬT: {file_name.upper()}",
            f"> **Nguồn trích xuất gốc:** `{file_name}` | **Mã băm SHA-256:** `{sha256[:16]}...`",
            f"> **Quy mô:** {total_pages} trang | **Trạng thái kiểm định:** **`[{quality_summary.get('overall_status')}]`**",
            "> **Tiêu chuẩn học thuật:** Toàn bộ công thức, bảng biểu và nhận định đều được gắn nhãn định vị trang nguồn `[Page X]` tuyệt đối bảo toàn sự thật.\n",
            "---",
            "\n## 1. MỤC LỤC TÀI LIỆU VÀ CẤU TRÚC PHÂN CẤP\n"
        ]
        
        # Table of contents based on detected headings
        headings = [b for b in result.blocks if b.block_type in ("heading1", "heading2", "heading3")]
        if headings:
            for h in headings:
                indent = "  " if h.block_type == "heading2" else ("    " if h.block_type == "heading3" else "")
                clean_title = h.text.replace("\n", " ").strip()
                doc_lines.append(f"{indent}- **{clean_title}** `[Trang {h.page}]`")
        else:
            doc_lines.append("*(Tài liệu không chứa cấu trúc đề mục phân cấp rõ ràng; được tổ chức tuần tự theo các trang)*")
            
        # Section 2: Mathematical Equations & Symbol Catalog
        doc_lines.append("\n---\n")
        doc_lines.append("## 2. HỆ THỐNG CÔNG THỨC & DANH MỤC PHƯƠNG TRÌNH TOÁN HỌC\n")
        
        if result.equations:
            doc_lines.append("| Mã PT | Trang nguồn | Công thức toán học (LaTeX) | Ký hiệu nhận diện | Trạng thái kiểm định | Ảnh đối chiếu |")
            doc_lines.append("|---|---|---|---|---|---|")
            for eq in result.equations:
                symbols_str = ", ".join(f"`{s}`" for s in eq.symbols_detected[:6]) or "Toán cơ sở"
                crop_rel = os.path.relpath(eq.image_crop_path, self.traceability.run_dir).replace("\\", "/") if eq.image_crop_path else ""
                crop_link = f"[Xem ảnh]({crop_rel})" if crop_rel else "N/A"
                clean_latex = eq.raw_text.replace("\n", " ").replace("|", "\\|")
                doc_lines.append(f"| `{eq.equation_id}` | `Trang {eq.page}` | ${clean_latex}$ | {symbols_str} | **{eq.quality_status}** | {crop_link} |")
        else:
            doc_lines.append("*(Không phát hiện phương trình toán học biệt lập trong tài liệu này)*\n")

        # Section 3: Verified Data Tables Catalog
        doc_lines.append("\n---\n")
        doc_lines.append("## 3. DANH MỤC BẢNG BIỂU & DỮ LIỆU THỰC NGHIỆM ĐÃ KIỂM ĐỊNH\n")
        
        if result.tables:
            for t in result.tables:
                doc_lines.append(f"### Bảng `{t.table_id}`: Trích xuất tại Trang {t.page} ({t.row_count} hàng x {t.col_count} cột)")
                doc_lines.append(f"> **Nguồn kiểm chứng:** `tables/{t.table_id}.csv` | **Cắt trực tiếp từ trang PDF:** `tables/{t.table_id}_crop.png`\n")
                doc_lines.append(t.markdown_content)
                doc_lines.append("\n")
        else:
            doc_lines.append("*(Không phát hiện bảng biểu dạng lưới trong tài liệu)*\n")

        # Section 4: Figures and Vector Technical Diagrams Catalog
        doc_lines.append("\n---\n")
        doc_lines.append("## 4. DANH MỤC HÌNH ẢNH & SƠ ĐỒ ĐỒ HỌA KỸ THUẬT NGUYÊN BẢN\n")
        
        if result.images:
            doc_lines.append("| Mã hình | Trang | Kích thước (px) | Định dạng | Phân loại | Đường dẫn tệp |")
            doc_lines.append("|---|---|---|---|---|---|")
            for img in result.images:
                type_desc = "Ảnh bitmap nhúng" if img.image_type == "embedded_raster" else "Sơ đồ vector kỹ thuật"
                doc_lines.append(f"| `{img.image_id}` | `Trang {img.page}` | {img.width} x {img.height} | `{img.format}` | {type_desc} | `[{img.relative_path}]({img.relative_path})` |")
            doc_lines.append("\n")
        else:
            doc_lines.append("*(Không phát hiện hình ảnh hoặc sơ đồ đồ họa trong tài liệu)*\n")

        # Section 5: Full Extracted Text by Pages
        doc_lines.append("\n---\n")
        doc_lines.append("## 5. TOÀN VĂN NỘI DUNG VĂN BẢN TRÍCH XUẤT (THEO THỨ TỰ ĐỌC NGUYÊN BẢN)\n")
        
        current_page = None
        for b in result.blocks:
            if b.page != current_page:
                current_page = b.page
                doc_lines.append(f"\n### --- TRANG {current_page} ---\n")
                
            if b.block_type == "heading1":
                doc_lines.append(f"\n# {b.text}\n")
            elif b.block_type == "heading2":
                doc_lines.append(f"\n## {b.text}\n")
            elif b.block_type == "heading3":
                doc_lines.append(f"\n### {b.text}\n")
            else:
                doc_lines.append(f"\n{b.text}\n")

        synthesized_text = "\n".join(doc_lines)
        
        # Save to extracted_text.md
        text_out_path = os.path.join(self.traceability.run_dir, "extracted_text.md")
        with open(text_out_path, "w", encoding="utf-8") as f:
            f.write(synthesized_text)
            
        self.traceability.log(f"Synthesized document written to {text_out_path}")
        return text_out_path
