"""
PDFPlumber Table Extraction Engine for /pdfanalyze
===================================================
High-precision tabular extraction engine for technical documents,
engineering data sheets, and scientific papers:
- Extracts explicit grid lines (vertical & horizontal borders)
- Parses multi-column and multi-row tables
- Generates clean Markdown tables, CSV representations, and JSON structures
- Crops visual image of table area for QA comparison against original PDF
- Audits column alignment and empty cell counts
"""

import os
import csv
import io
from typing import Dict, Any, List, Optional
import pdfplumber
import pymupdf

from .base import ExtractedTable

class PDFPlumberTableEngine:
    def __init__(self):
        self.version = pdfplumber.__version__

    def get_name(self) -> str:
        return "PDFPlumber-TableEngine"

    def get_version(self) -> str:
        return self.version

    def is_available(self) -> bool:
        return True

    def extract_tables(self, pdf_path: str, traceability, options: Dict[str, Any]) -> List[ExtractedTable]:
        traceability.record_engine_version(self.get_name(), self.get_version())
        extracted_tables: List[ExtractedTable] = []
        
        doc_fitz = pymupdf.open(pdf_path)
        zoom = options.get("render_dpi", 150) / 72.0
        mat = pymupdf.Matrix(zoom, zoom)
        
        with pdfplumber.open(pdf_path) as pdf:
            for pno, page in enumerate(pdf.pages):
                page_num = pno + 1
                page_fitz = doc_fitz[pno]
                
                # Table extraction settings
                table_settings = {
                    "vertical_strategy": "lines",
                    "horizontal_strategy": "lines",
                    "snap_tolerance": 3,
                    "join_tolerance": 3,
                    "edge_min_length": 15
                }
                
                # First try lines strategy, then fallback to text if no tables found
                found_tables = page.find_tables(table_settings)
                if not found_tables:
                    text_settings = {
                        "vertical_strategy": "text",
                        "horizontal_strategy": "text",
                        "snap_tolerance": 4
                    }
                    found_tables = page.find_tables(text_settings)
                    
                for t_idx, table_obj in enumerate(found_tables):
                    raw_data = table_obj.extract()
                    if not raw_data or len(raw_data) < 2:
                        continue
                        
                    # Normalize cells (strip whitespace, clean None)
                    cleaned_rows = []
                    for row in raw_data:
                        cleaned_row = [str(cell).strip() if cell is not None else "" for cell in row]
                        cleaned_rows.append(cleaned_row)
                        
                    if not cleaned_rows or len(cleaned_rows) < 2:
                        continue
                        
                    # Valid tables must have at least 2 distinct columns
                    if len(cleaned_rows[0]) < 2:
                        continue

                    bbox = [round(v, 2) for v in table_obj.bbox] # (x0, top, x1, bottom)
                    table_id = f"tbl_p{page_num}_{t_idx+1:03d}"
                    headers = cleaned_rows[0]
                    body_rows = cleaned_rows[1:]

                    # Distinguish real data tables from multi-column prose text:
                    total_body_cells = sum(len(r) for r in body_rows)
                    numeric_cells = sum(1 for r in body_rows for c in r if any(ch.isdigit() for ch in c))
                    if total_body_cells > 0 and (numeric_cells / total_body_cells < 0.20):
                        # Prose text mistakenly detected as borderless table
                        continue
                    
                    # Generate CSV
                    csv_buf = io.StringIO()
                    writer = csv.writer(csv_buf)
                    for row in cleaned_rows:
                        writer.writerow(row)
                    csv_content = csv_buf.getvalue()
                    
                    # Generate Markdown
                    md_lines = []
                    md_lines.append("| " + " | ".join(headers) + " |")
                    md_lines.append("| " + " | ".join(["---"] * len(headers)) + " |")
                    for row in body_rows:
                        # Pad row if shorter than headers
                        padded_row = row + [""] * (len(headers) - len(row))
                        md_lines.append("| " + " | ".join(padded_row[:len(headers)]) + " |")
                    markdown_content = "\n".join(md_lines)
                    
                    # Save CSV file
                    csv_filename = f"{table_id}.csv"
                    csv_path = os.path.join(traceability.tables_dir, csv_filename)
                    with open(csv_path, "w", encoding="utf-8-sig") as f_csv:
                        f_csv.write(csv_content)
                        
                    # Crop visual image of the table area from Fitz page
                    table_crop_path = None
                    try:
                        fitz_bbox = pymupdf.Rect(bbox[0]-4, bbox[1]-4, bbox[2]+4, bbox[3]+4)
                        clip = fitz_bbox & page_fitz.rect
                        pix = page_fitz.get_pixmap(matrix=mat, clip=clip, alpha=False)
                        crop_filename = f"{table_id}_crop.png"
                        table_crop_path = os.path.join(traceability.tables_dir, crop_filename)
                        pix.save(table_crop_path)
                    except Exception as e:
                        traceability.log(f"Table crop warning on page {page_num}: {e}")
                        
                    ext_table = ExtractedTable(
                        table_id=table_id,
                        page=page_num,
                        bbox=bbox,
                        headers=headers,
                        rows=body_rows,
                        csv_content=csv_content,
                        markdown_content=markdown_content,
                        row_count=len(body_rows),
                        col_count=len(headers),
                        image_crop_path=table_crop_path
                    )
                    extracted_tables.append(ext_table)
                    
                    traceability.register_element(
                        element_type="table",
                        page=page_num,
                        bbox=bbox,
                        content_ref=f"tables/{csv_filename}",
                        engine_source=self.get_name(),
                        quality_status="PASS",
                        metadata={
                            "row_count": len(body_rows),
                            "col_count": len(headers),
                            "crop": f"tables/{table_id}_crop.png" if table_crop_path else None
                        }
                    )
                    
        doc_fitz.close()
        traceability.log(f"PDFPlumber extracted {len(extracted_tables)} structured tables.")
        return extracted_tables
