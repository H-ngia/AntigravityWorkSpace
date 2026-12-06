"""Core data models for Academic Integrity & Similarity Checker."""
from dataclasses import dataclass, field, asdict
from typing import Any, Dict, List, Optional


@dataclass
class DocumentChunk:
    chunk_id: str
    text: str
    page: Optional[int] = None
    paragraph_index: int = 0
    section: str = "Body"
    equations: List[str] = field(default_factory=list)
    citations: List[str] = field(default_factory=list)


@dataclass
class ParsedDocument:
    source_path: str
    file_format: str
    title: str
    chunks: List[DocumentChunk] = field(default_factory=list)
    references_raw: List[str] = field(default_factory=list)
    figures: List[Dict[str, Any]] = field(default_factory=list)
    tables: List[Dict[str, Any]] = field(default_factory=list)
    equations: List[str] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)

    @property
    def full_text(self) -> str:
        return "\n\n".join(c.text for c in self.chunks)


@dataclass
class SimilarityFinding:
    document_location: str
    original_passage: str
    matched_passage: str
    source_title: str
    author: str
    publication_year: Optional[int]
    doi_or_url: str
    matching_method: str
    matching_score: float
    classification: str  # DIRECT_COPYING, PARAPHRASED_OVERLAP, SELF_OVERLAP, PROPER_QUOTATION, COMMON_ACADEMIC_PHRASE, TECHNICAL_DEFINITION, FORMULA_OVERLAP, UNCERTAIN
    confidence: str
    recommended_review_action: str

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class CitationFinding:
    ref_id: str
    raw_text: str
    doi: Optional[str]
    status: str  # VERIFIED, PARTIALLY_VERIFIED, MISMATCH, UNVERIFIED, RETRACTED, API_ERROR
    resolved_title: Optional[str] = None
    resolved_authors: List[str] = field(default_factory=list)
    resolved_year: Optional[int] = None
    is_retracted: bool = False
    in_text_count: int = 0
    details: str = ""
    source_api: str = "local"

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class AIWritingFinding:
    paragraph_index: int
    location: str
    word_count: int
    signals: Dict[str, Any]
    flagged_for_review: bool
    detector_provenance: str
    language_status: str  # VALIDATED or NOT VALIDATED
    note: str

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class IntegrityFinding:
    category: str  # PROVENANCE, FIGURE_AUDIT, CONSISTENCY, VERSION_COMPARE
    severity: str  # CRITICAL, HIGH, MEDIUM, LOW, INFO
    location: str
    evidence: str
    recommendation: str

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)
