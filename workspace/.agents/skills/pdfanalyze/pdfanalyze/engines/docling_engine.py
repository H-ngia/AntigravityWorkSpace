"""
Docling Engine Adapter for /pdfanalyze
=======================================
Deep document layout and structure understanding using IBM Docling:
- Hierarchical headings and reading order
- Structural paragraph and list item parsing
- Document structure representation JSON
- Graceful fallback mechanism if Docling is unavailable
"""

import os
from typing import Dict, Any, List, Optional

from .base import BaseExtractionEngine, ExtractedBlock, ExtractedTable, ExtractionResult

class DoclingEngine(BaseExtractionEngine):
    def __init__(self):
        self._available = False
        self._converter = None
        self.version = "unknown"
        try:
            import docling
            self.version = getattr(docling, "__version__", "2.140.0")
            self._available = True
        except ImportError:
            self._available = False

    def get_name(self) -> str:
        return "Docling"

    def get_version(self) -> str:
        return self.version

    def is_available(self) -> bool:
        return self._available

    def _get_converter(self):
        if self._converter is None and self._available:
            from docling.document_converter import DocumentConverter
            self._converter = DocumentConverter()
        return self._converter

    def extract(self, pdf_path: str, classification: Dict[str, Any],
                traceability, options: Dict[str, Any]) -> ExtractionResult:
        traceability.record_engine_version(self.get_name(), self.get_version())
        
        result = ExtractionResult(
            engine_name=self.get_name(),
            engine_version=self.get_version(),
            total_pages=classification.get("total_pages", 0)
        )
        
        if not self.is_available():
            traceability.log("Docling is not installed or available in this environment. Skipping.")
            return result
            
        try:
            traceability.log(f"Running Docling DocumentConverter on {os.path.basename(pdf_path)}...")
            converter = self._get_converter()
            conv_result = converter.convert(pdf_path)
            docling_doc = conv_result.document
            
            # Export structured markdown
            result.full_markdown = docling_doc.export_to_markdown()
            
            # Export document structure JSON
            try:
                struct_dict = docling_doc.export_to_dict()
                traceability.save_document_structure(struct_dict)
            except Exception as e:
                traceability.log(f"Warning exporting docling dict: {e}")
                
            traceability.log("Docling document conversion completed successfully.")
            return result
        except Exception as e:
            traceability.log(f"Docling extraction encountered an exception: {e}. Falling back to PyMuPDF/PDFPlumber.")
            return result
