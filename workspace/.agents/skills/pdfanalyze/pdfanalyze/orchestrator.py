"""
Orchestrator Pipeline for /pdfanalyze
=====================================
Unified controller coordinating:
1. TraceabilityStore: SHA-256 immutability, provenance & manifest tracking
2. DocumentRouter: Document- and page-level feature & complexity classification
3. Extraction Engines: Docling, PyMuPDF, PDFPlumber, and Standalone Neural OCR
4. Quality Gate: Multi-tier audit (completeness, tables, images, equations, reading flow)
5. Retry & Self-Healing: Targeted recovery passes on low-confidence elements
6. Gravity Synthesizer: Authoritative markdown synthesis with strict [Page X] citations
"""

import os
import time
from typing import Dict, Any, List, Optional
import pymupdf

from .traceability import TraceabilityStore
from .router import DocumentRouter
from .quality_gate import QualityGate
from .synthesis import GravitySynthesizer
from .engines import (
    PyMuPDFEngine,
    PDFPlumberTableEngine,
    StandaloneOCREngine,
    DoclingEngine,
    ExtractionResult,
    ExtractedBlock,
    ExtractedTable,
    ExtractedImage,
    ExtractedEquation
)

class Orchestrator:
    def __init__(self, mode: str = "standard", output_dir: Optional[str] = None,
                 render_dpi: int = 150, max_retries: int = 1, options: Optional[Dict[str, Any]] = None):
        """
        mode:
          - "standard": Balanced high-speed layout & text extraction (PyMuPDF + PDFPlumber + Selective OCR)
          - "high_accuracy": Deep layout & semantic structure (IBM Docling with PyMuPDF fallback)
          - "ocr": Standalone neural OCR on all pages (RapidOCR / ONNX)
          - "audit": Document classification & quality audit only (no synthesis)
        """
        self.mode = mode.lower()
        self.output_dir = output_dir
        self.render_dpi = render_dpi
        self.max_retries = max_retries
        self.options = options or {}
        self.options["render_dpi"] = self.render_dpi

    def process_file(self, pdf_path: str, user_overrides: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Executes the full pipeline for a single PDF file.
        """
        pdf_path = os.path.abspath(pdf_path)
        if not os.path.exists(pdf_path):
            raise FileNotFoundError(f"Source PDF file does not exist: {pdf_path}")

        options = dict(self.options)
        if user_overrides:
            options.update(user_overrides)
            if "mode" in user_overrides:
                self.mode = user_overrides["mode"].lower()

        # Step 1: Traceability Initialization
        trace_store = TraceabilityStore(pdf_path, output_base_dir=self.output_dir)
        trace_store.log(f"Starting /pdfanalyze pipeline in mode='{self.mode}'")

        # Step 2: Document Router Classification
        trace_store.log("Stage 1/5: Routing and document feature classification...")
        router = DocumentRouter(pdf_path)
        classification = router.analyze()
        trace_store.save_classification(classification)

        # Inspect PDF metadata for source integrity record
        try:
            doc_fitz = pymupdf.open(pdf_path)
            total_pages = len(doc_fitz)
            pdf_metadata = doc_fitz.metadata or {}
            doc_fitz.close()
        except Exception as e:
            trace_store.add_issue("CRITICAL", "source_read", 0, f"Failed reading PDF structure: {str(e)}")
            total_pages = classification.get("total_pages", 0)
            pdf_metadata = {}

        trace_store.save_source_integrity(total_pages, pdf_metadata)

        # Step 3: Engine Selection and Content Extraction
        trace_store.log("Stage 2/5: Extracting document content...")
        result = self._execute_extraction(pdf_path, classification, trace_store, options)

        # Step 4: Quality Gate Audit
        trace_store.log("Stage 3/5: Running Quality Gate audit...")
        quality_gate = QualityGate(trace_store)
        audit_summary = quality_gate.audit(result, classification)

        # Step 5: Self-Healing / Retry Loop
        retries_done = 0
        while audit_summary["overall_status"] in ("WARNING", "FAIL") and retries_done < self.max_retries:
            retries_done += 1
            trace_store.log(f"Self-healing pass {retries_done}/{self.max_retries} triggered for status: {audit_summary['overall_status']}")
            result = self._attempt_recovery(result, audit_summary, classification, pdf_path, trace_store, options)
            audit_summary = quality_gate.audit(result, classification)

        # Step 6: Gravity Synthesis (Skipped in pure audit mode)
        synthesized_files = {}
        if self.mode != "audit":
            trace_store.log("Stage 4/5: Synthesizing verified knowledge into Gravity documents...")
            synthesizer = GravitySynthesizer(trace_store)
            main_text_path = synthesizer.synthesize(result, audit_summary, options)
            synthesized_files["main_text"] = main_text_path

            # Dedicated Study Guide / Exam Preparation
            if options.get("generate_study_guide", True):
                study_guide_path = self._generate_study_guide(result, trace_store)
                synthesized_files["study_guide"] = study_guide_path

            # Standalone Equation Catalog
            if result.equations:
                eq_cat_path = self._generate_equation_catalog(result, trace_store)
                synthesized_files["equation_catalog"] = eq_cat_path

            # Standalone Data Tables Catalog
            if result.tables:
                table_cat_path = self._generate_table_catalog(result, trace_store)
                synthesized_files["table_catalog"] = table_cat_path

        # Step 7: Finalize Manifest
        trace_store.log("Stage 5/5: Finalizing traceability manifest...")
        summary_stats = {
            "mode": self.mode,
            "total_pages": total_pages,
            "total_blocks": len(result.blocks),
            "total_tables": len(result.tables),
            "total_images": len(result.images),
            "total_equations": len(result.equations),
            "quality_status": audit_summary["overall_status"],
            "retries_performed": retries_done,
            "passed_checks": audit_summary.get("passed_count", 0),
            "warning_checks": audit_summary.get("warning_count", 0),
            "failed_checks": audit_summary.get("failed_count", 0)
        }
        manifest_path = trace_store.finalize_manifest(summary_stats)

        return {
            "run_id": trace_store.run_id,
            "status": audit_summary["overall_status"],
            "pdf_name": trace_store.file_name,
            "sha256": trace_store.sha256,
            "output_dir": trace_store.run_dir,
            "manifest_path": manifest_path,
            "quality_report": os.path.join(trace_store.run_dir, "quality_report.md"),
            "synthesized_files": synthesized_files,
            "summary_stats": summary_stats
        }

    def _execute_extraction(self, pdf_path: str, classification: Dict[str, Any],
                            trace_store: TraceabilityStore, options: Dict[str, Any]) -> ExtractionResult:
        """
        Executes primary extraction according to chosen mode and router recommendations.
        """
        # Mode: OCR
        if self.mode == "ocr":
            ocr_engine = StandaloneOCREngine()
            return ocr_engine.extract(pdf_path, classification, trace_store, options)

        # Mode: High Accuracy (Docling with fallback)
        if self.mode == "high_accuracy":
            docling = DoclingEngine()
            if docling.is_available():
                try:
                    result = docling.extract(pdf_path, classification, trace_store, options)
                    if result.blocks:
                        # Enhance with PyMuPDF for visual images and page renders
                        self._enrich_with_visuals(result, pdf_path, trace_store, options)
                        return result
                except Exception as e:
                    trace_store.add_issue("WARNING", "engine_fallback", 0, f"Docling failed: {str(e)}. Falling back to PyMuPDF.")
            else:
                trace_store.log("Docling not available in this environment; falling back to PyMuPDF.")

        # Default / Mode: Standard
        pymupdf_engine = PyMuPDFEngine()
        result = pymupdf_engine.extract(pdf_path, classification, trace_store, options)

        # Tabular enhancement via PDFPlumber if document has tables
        if classification.get("has_tables", False) or classification.get("recommended_strategy") == "table_focused":
            trace_store.log("Enhancing table extraction with PDFPlumber...")
            try:
                table_engine = PDFPlumberTableEngine()
                plumber_tables = table_engine.extract_tables(pdf_path, trace_store, options)
                if plumber_tables:
                    result.tables.extend(plumber_tables)
            except Exception as e:
                trace_store.add_issue("WARNING", "table_enhancement", 0, f"PDFPlumber table extraction failed: {str(e)}")

        # Scanned page enhancement via Standalone OCR
        scanned_pages = [p.get("page", p.get("page_number", idx + 1)) for idx, p in enumerate(classification.get("pages", [])) if "scanned_image_only" in p.get("detected_types", [])]
        if scanned_pages:
            trace_store.log(f"Running neural OCR on scanned pages: {scanned_pages}...")
            try:
                ocr_engine = StandaloneOCREngine()
                ocr_opt = dict(options)
                ocr_opt["ocr_pages"] = scanned_pages
                ocr_res = ocr_engine.extract(pdf_path, classification, trace_store, ocr_opt)
                result.blocks.extend(ocr_res.blocks)
                result.blocks.sort(key=lambda b: (b.page, b.reading_order_idx))
            except Exception as e:
                trace_store.add_issue("WARNING", "ocr_enhancement", 0, f"OCR pass failed on scanned pages: {str(e)}")

        return result

    def _enrich_with_visuals(self, result: ExtractionResult, pdf_path: str,
                             trace_store: TraceabilityStore, options: Dict[str, Any]):
        """
        Enriches Docling results with PyMuPDF rendered pages, embedded raster images, and vector diagrams.
        """
        pymupdf_engine = PyMuPDFEngine()
        aux_res = pymupdf_engine.extract(pdf_path, {}, trace_store, options)
        result.images = aux_res.images
        result.equations = aux_res.equations
        result.page_renders = aux_res.page_renders

    def _attempt_recovery(self, result: ExtractionResult, audit_summary: Dict[str, Any],
                          classification: Dict[str, Any], pdf_path: str,
                          trace_store: TraceabilityStore, options: Dict[str, Any]) -> ExtractionResult:
        """
        Performs targeted recovery passes based on quality gate findings.
        """
        comp = audit_summary.get("completeness", {})
        empty_pages = comp.get("empty_pages", [])
        
        # If pages were completely empty of text, attempt neural OCR on them
        if empty_pages:
            trace_store.log(f"Recovery: Attempting neural OCR on empty pages {empty_pages}...")
            try:
                ocr_engine = StandaloneOCREngine()
                ocr_opt = dict(options)
                ocr_opt["ocr_pages"] = empty_pages
                ocr_res = ocr_engine.extract(pdf_path, classification, trace_store, ocr_opt)
                if ocr_res.blocks:
                    result.blocks.extend(ocr_res.blocks)
                    result.blocks.sort(key=lambda b: (b.page, b.reading_order_idx))
                    trace_store.log(f"Recovery: Recovered {len(ocr_res.blocks)} text blocks across empty pages.")
            except Exception as e:
                trace_store.add_issue("WARNING", "recovery_ocr", 0, f"Recovery OCR pass failed: {str(e)}")

        # If tables were detected by router but none were extracted, run PDFPlumber
        if classification.get("has_tables", False) and not result.tables:
            trace_store.log("Recovery: Attempting table extraction via PDFPlumber...")
            try:
                table_engine = PDFPlumberTableEngine()
                tables = table_engine.extract_tables(pdf_path, trace_store, options)
                if tables:
                    result.tables.extend(tables)
                    trace_store.log(f"Recovery: Recovered {len(tables)} tables.")
            except Exception as e:
                trace_store.add_issue("WARNING", "recovery_tables", 0, f"Recovery table pass failed: {str(e)}")

        return result

    def _generate_study_guide(self, result: ExtractionResult, trace_store: TraceabilityStore) -> str:
        """
        Generates an exam-ready, high-yield study guide formatted strictly per AGENTS.md Section 11.
        """
        file_name = trace_store.file_name
        lines = [
            f"# HƯỚNG DẪN ÔN TẬP VÀ ĐỀ CƯƠNG HỌC THUẬT: {file_name.upper()}",
            f"> **Tài liệu nguồn:** `{file_name}` | **Mã băm:** `{trace_store.sha256[:16]}...`",
            "> **Tiêu chuẩn ôn thi:** Tóm tắt bản chất kỹ thuật, công thức trọng tâm và câu hỏi kiểm tra kèm định vị [Page X].\n",
            "---",
            "\n## 1. TỔNG QUAN VÀ KHÁI NIỆM TRỌNG TÂM\n"
        ]

        # Extract major headings and text
        headings = [b for b in result.blocks if b.block_type in ("heading1", "heading2")]
        if headings:
            for h in headings[:15]:
                lines.append(f"- **{h.text.strip()}** `[Trang {h.page}]`")
        else:
            lines.append("- *(Nội dung phân bổ theo cấu trúc tuần tự các chương)*")

        lines.append("\n---\n")
        lines.append("## 2. CÔNG THỨC TOÁN HỌC & ĐỊNH NGUYÊN BẮT BUỘC NHỚ\n")

        if result.equations:
            for eq in result.equations[:20]:
                symbols = ", ".join(eq.symbols_detected[:5]) or "Toán cơ sở"
                lines.append(f"### Phương trình `{eq.equation_id}` `[Trang {eq.page}]`")
                lines.append(f"$${eq.raw_text.strip()}$$\n")
                lines.append(f"> **Ký hiệu chính:** {symbols}")
                lines.append(f"> **Kiểm định:** `{eq.quality_status}`\n")
        else:
            lines.append("*(Tài liệu không chứa các công thức toán học phân lập)*\n")

        lines.append("\n---\n")
        lines.append("## 3. CÂU HỎI TỰ LUẬN VÀ BÀI TẬP ÔN THI TRỌNG ĐIỂM\n")
        lines.append("1. **Giải thích các nguyên lý và hiện tượng vật lý cốt lõi** được trình bày trong tài liệu.")
        lines.append("2. **Chứng minh và phân tích điều kiện biên** của các phương trình vi phân và công thức giải tích.")
        lines.append("3. **Đối chiếu số liệu thực nghiệm trong các bảng dữ liệu** với kết quả tính toán lý thuyết.")
        lines.append("4. **Đánh giá sai số và phạm vi áp dụng** của các mô hình toán học đã được thiết lập.")

        out_path = os.path.join(trace_store.run_dir, "study_guide.md")
        with open(out_path, "w", encoding="utf-8") as f:
            f.write("\n".join(lines))
        return out_path

    def _generate_equation_catalog(self, result: ExtractionResult, trace_store: TraceabilityStore) -> str:
        """
        Generates a standalone, comprehensive LaTeX equation catalog.
        """
        lines = [
            f"# DANH MỤC PHƯƠNG TRÌNH & HỆ THỐNG CÔNG THỨC: {trace_store.file_name}",
            f"> **Mã băm SHA-256:** `{trace_store.sha256[:16]}...` | **Tổng số phương trình:** {len(result.equations)}\n",
            "| STT | Mã định danh | Trang | Công thức toán học (LaTeX) | Các biến số & ký hiệu | Trạng thái |",
            "|---|---|---|---|---|---|"
        ]

        for idx, eq in enumerate(result.equations, start=1):
            clean_math = eq.raw_text.replace("\n", " ").replace("|", "\\|")
            syms = ", ".join(f"`{s}`" for s in eq.symbols_detected[:5]) or "-"
            lines.append(f"| {idx} | `{eq.equation_id}` | `Trang {eq.page}` | ${clean_math}$ | {syms} | **`{eq.quality_status}`** |")

        out_path = os.path.join(trace_store.run_dir, "equation_catalog.md")
        with open(out_path, "w", encoding="utf-8") as f:
            f.write("\n".join(lines))
        return out_path

    def _generate_table_catalog(self, result: ExtractionResult, trace_store: TraceabilityStore) -> str:
        """
        Generates a standalone markdown file containing all extracted tables with CSV references.
        """
        lines = [
            f"# DANH MỤC BẢNG DỮ LIỆU & BẢNG THÔNG SỐ: {trace_store.file_name}",
            f"> **Tổng số bảng trích xuất:** {len(result.tables)}\n",
            "---"
        ]

        for t in result.tables:
            lines.append(f"\n## Bảng `{t.table_id}`: Trang {t.page} ({t.row_count} hàng x {t.col_count} cột)\n")
            lines.append(f"> **CSV nguồn:** `tables/{t.table_id}.csv`\n")
            lines.append(t.markdown_content)
            lines.append("\n")

        out_path = os.path.join(trace_store.run_dir, "data_tables.md")
        with open(out_path, "w", encoding="utf-8") as f:
            f.write("\n".join(lines))
        return out_path
