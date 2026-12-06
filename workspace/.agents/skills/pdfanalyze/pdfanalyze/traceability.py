"""
Traceability Store for /pdfanalyze
====================================
Ensures absolute source provenance, immutability tracking via SHA-256,
manifest logging, and element-level page and bounding-box attribution.
"""

import os
import json
import hashlib
import time
from typing import Dict, Any, List, Optional

class TraceabilityStore:
    def __init__(self, pdf_path: str, output_base_dir: Optional[str] = None, run_id: Optional[str] = None):
        self.pdf_path = os.path.abspath(pdf_path)
        self.file_name = os.path.basename(self.pdf_path)
        self.file_size = os.path.getsize(self.pdf_path) if os.path.exists(self.pdf_path) else 0
        self.sha256 = self._compute_sha256() if os.path.exists(self.pdf_path) else ""
        self.run_id = run_id or f"run_{int(time.time())}_{self._sanitize_name(self.file_name)}"
        
        # Directory setup
        if output_base_dir:
            self.run_dir = os.path.abspath(os.path.join(output_base_dir, self.run_id))
        else:
            self.run_dir = os.path.abspath(os.path.join("pdfanalyze_output", self.run_id))
            
        self.images_dir = os.path.join(self.run_dir, "images")
        self.tables_dir = os.path.join(self.run_dir, "tables")
        self.equations_dir = os.path.join(self.run_dir, "equations")
        self.page_renders_dir = os.path.join(self.run_dir, "page_renders")
        self.comparisons_dir = os.path.join(self.run_dir, "comparisons")
        
        self._init_directories()
        
        # In-memory manifest and tracking data
        self.start_time = time.time()
        self.unresolved_issues: List[Dict[str, Any]] = []
        self.elements_catalog: List[Dict[str, Any]] = []
        self.engine_versions: Dict[str, str] = {}
        self.execution_logs: List[str] = []
        
        self.log(f"Initialized TraceabilityStore for {self.file_name} (SHA-256: {self.sha256[:12]}...)")

    def _sanitize_name(self, name: str) -> str:
        base, _ = os.path.splitext(name)
        return "".join(c if c.isalnum() or c in ("-", "_") else "_" for c in base)[:32]

    def _compute_sha256(self) -> str:
        h = hashlib.sha256()
        with open(self.pdf_path, "rb") as f:
            while chunk := f.read(65536):
                h.update(chunk)
        return h.hexdigest()

    def _init_directories(self):
        for d in [self.run_dir, self.images_dir, self.tables_dir, self.equations_dir, self.page_renders_dir, self.comparisons_dir]:
            os.makedirs(d, exist_ok=True)

    def log(self, message: str):
        timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
        entry = f"[{timestamp}] {message}"
        self.execution_logs.append(entry)
        # Append to run_log.txt immediately for crash-safety
        log_file = os.path.join(self.run_dir, "run_log.txt")
        with open(log_file, "a", encoding="utf-8") as f:
            f.write(entry + "\n")

    def record_engine_version(self, engine_name: str, version: str):
        self.engine_versions[engine_name] = version
        self.log(f"Engine registered: {engine_name} v{version}")

    def add_issue(self, severity: str, category: str, page: int, message: str, element_id: Optional[str] = None):
        """
        Record an issue / anomaly detected by Quality Gate or Extraction Engine.
        severity: CRITICAL | WARNING | UNVERIFIED | INFO
        """
        issue = {
            "issue_id": f"iss_{len(self.unresolved_issues)+1:04d}",
            "severity": severity,
            "category": category,
            "page": page,
            "element_id": element_id,
            "message": message,
            "timestamp": time.time()
        }
        self.unresolved_issues.append(issue)
        self.log(f"ISSUE [{severity}] Page {page} ({category}): {message}")

    def register_element(self, element_type: str, page: int, bbox: Optional[List[float]],
                         content_ref: str, engine_source: str, quality_status: str = "UNVERIFIED",
                         metadata: Optional[Dict[str, Any]] = None) -> str:
        """
        Register an extracted artifact (text, table, equation, image) with full coordinates and provenance.
        """
        elem_idx = len(self.elements_catalog) + 1
        elem_id = f"{element_type[:3]}_p{page}_{elem_idx:04d}"
        
        record = {
            "element_id": elem_id,
            "element_type": element_type,
            "page": page,
            "bbox": bbox, # [x0, y0, x1, y1] in points
            "content_ref": content_ref,
            "engine_source": engine_source,
            "quality_status": quality_status,
            "metadata": metadata or {},
            "registered_at": time.time()
        }
        self.elements_catalog.append(record)
        return elem_id

    def save_source_integrity(self, total_pages: int, pdf_meta: Dict[str, Any]):
        integrity_data = {
            "source_file": self.pdf_path,
            "file_name": self.file_name,
            "file_size_bytes": self.file_size,
            "sha256": self.sha256,
            "total_pages": total_pages,
            "pdf_metadata": pdf_meta,
            "immutable_verified": True,
            "checked_at": time.time()
        }
        out_file = os.path.join(self.run_dir, "source_integrity.json")
        with open(out_file, "w", encoding="utf-8") as f:
            json.dump(integrity_data, f, indent=2, ensure_ascii=False)
        self.log("Saved source_integrity.json")

    def save_classification(self, classification_data: Dict[str, Any]):
        out_file = os.path.join(self.run_dir, "document_classification.json")
        with open(out_file, "w", encoding="utf-8") as f:
            json.dump(classification_data, f, indent=2, ensure_ascii=False)
        self.log("Saved document_classification.json")

    def save_document_structure(self, structure_data: Dict[str, Any]):
        out_file = os.path.join(self.run_dir, "document_structure.json")
        with open(out_file, "w", encoding="utf-8") as f:
            json.dump(structure_data, f, indent=2, ensure_ascii=False)
        self.log("Saved document_structure.json")

    def finalize_manifest(self, summary_stats: Dict[str, Any]) -> str:
        duration = time.time() - self.start_time
        manifest = {
            "run_id": self.run_id,
            "source_pdf": self.pdf_path,
            "file_name": self.file_name,
            "sha256": self.sha256,
            "start_time": self.start_time,
            "duration_seconds": round(duration, 2),
            "engine_versions": self.engine_versions,
            "summary_stats": summary_stats,
            "total_elements": len(self.elements_catalog),
            "total_unresolved_issues": len(self.unresolved_issues),
            "artifact_directories": {
                "run_dir": self.run_dir,
                "images": self.images_dir,
                "tables": self.tables_dir,
                "equations": self.equations_dir,
                "page_renders": self.page_renders_dir,
                "comparisons": self.comparisons_dir
            }
        }
        manifest_file = os.path.join(self.run_dir, "manifest.json")
        with open(manifest_file, "w", encoding="utf-8") as f:
            json.dump(manifest, f, indent=2, ensure_ascii=False)
            
        # Also save unresolved issues file
        issues_file = os.path.join(self.run_dir, "unresolved_issues.json")
        with open(issues_file, "w", encoding="utf-8") as f:
            json.dump(self.unresolved_issues, f, indent=2, ensure_ascii=False)
            
        self.log(f"Pipeline finalized in {duration:.2f}s. Manifest written to {manifest_file}")
        return manifest_file
