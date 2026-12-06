"""
PDFAnalyze Package
==================
Production-grade Document Intelligence Pipeline for Antigravity & Gravity.
"""

from .orchestrator import Orchestrator
from .traceability import TraceabilityStore
from .router import DocumentRouter
from .quality_gate import QualityGate
from .synthesis import GravitySynthesizer
from .engines import (
    BaseExtractionEngine,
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

__all__ = [
    "Orchestrator",
    "TraceabilityStore",
    "DocumentRouter",
    "QualityGate",
    "GravitySynthesizer",
    "BaseExtractionEngine",
    "PyMuPDFEngine",
    "PDFPlumberTableEngine",
    "StandaloneOCREngine",
    "DoclingEngine",
    "ExtractionResult",
    "ExtractedBlock",
    "ExtractedTable",
    "ExtractedImage",
    "ExtractedEquation"
]
