"""
Base Extraction Engine & Unified Data Models for /pdfanalyze
============================================================
Defines the standard data structures for all extracted elements,
ensuring engine interoperability, bounding box coordinates, and source attribution.
"""

from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
from dataclasses import dataclass, field

@dataclass
class ExtractedBlock:
    page: int
    bbox: List[float] # [x0, y0, x1, y1]
    text: str
    block_type: str = "text" # "heading1", "heading2", "heading3", "text", "list_item", "caption"
    font_name: Optional[str] = None
    font_size: Optional[float] = None
    is_bold: bool = False
    is_italic: bool = False
    reading_order_idx: int = 0

@dataclass
class ExtractedTable:
    table_id: str
    page: int
    bbox: List[float]
    headers: List[str]
    rows: List[List[str]]
    csv_content: str
    markdown_content: str
    row_count: int
    col_count: int
    caption: Optional[str] = None
    has_merged_cells: bool = False
    image_crop_path: Optional[str] = None

@dataclass
class ExtractedImage:
    image_id: str
    page: int
    bbox: Optional[List[float]]
    image_type: str # "embedded_raster" | "vector_drawing_render" | "page_render_crop"
    saved_path: str
    relative_path: str
    width: int
    height: int
    format: str # PNG, JPEG
    caption: Optional[str] = None

@dataclass
class ExtractedEquation:
    equation_id: str
    page: int
    bbox: Optional[List[float]]
    raw_text: str
    latex_repr: str
    is_display_math: bool # display formula vs inline
    symbols_detected: List[str]
    has_subscript: bool = False
    has_superscript: bool = False
    has_fraction: bool = False
    image_crop_path: Optional[str] = None
    quality_status: str = "UNVERIFIED"

@dataclass
class ExtractionResult:
    engine_name: str
    engine_version: str
    total_pages: int
    blocks: List[ExtractedBlock] = field(default_factory=list)
    tables: List[ExtractedTable] = field(default_factory=list)
    images: List[ExtractedImage] = field(default_factory=list)
    equations: List[ExtractedEquation] = field(default_factory=list)
    page_renders: Dict[int, str] = field(default_factory=dict)
    full_markdown: str = ""
    metadata: Dict[str, Any] = field(default_factory=dict)

class BaseExtractionEngine(ABC):
    @abstractmethod
    def get_name(self) -> str:
        pass

    @abstractmethod
    def get_version(self) -> str:
        pass

    @abstractmethod
    def is_available(self) -> bool:
        pass

    @abstractmethod
    def extract(self, pdf_path: str, classification: Dict[str, Any],
                traceability, options: Dict[str, Any]) -> ExtractionResult:
        pass
