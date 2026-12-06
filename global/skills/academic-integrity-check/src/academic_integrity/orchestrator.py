"""Core orchestrator coordinating ingestion, similarity, citation, AI writing, integrity, and reporting."""
import argparse
import json
import os
import sys
from typing import Any, Dict, List, Optional

from .ai_audit.detector_adapter import audit_paragraph
from .citation.citation_linker import link_citations_to_bibliography
from .citation.metadata_checker import verify_reference_metadata
from .citation.reference_parser import parse_references
from .ingestion import ingest_document
from .integrity.consistency import check_cross_section_consistency
from .integrity.figure_audit import audit_figures_and_tables
from .integrity.provenance import check_provenance
from .models import SimilarityFinding
from .profiles_loader import load_domain_profile
from .reporting import export_reports
from .similarity.corpus_index import CorpusIndex
from .similarity.overlap_classifier import classify_overlap


def run_audit(
    file_path: str,
    domain: Optional[str] = None,
    mode: str = "QUICK_CHECK",
    corpus_docs: Optional[List[Dict[str, Any]]] = None,
    reports_dir: Optional[str] = None,
    allow_network: bool = False,
    language: str = "en",
) -> Dict[str, Any]:
    """Run an end-to-end Academic Integrity & Similarity Audit."""
    profile = load_domain_profile(domain)
    doc = ingest_document(file_path)

    # 1. Similarity Audit (against local reference corpus if provided)
    index = CorpusIndex()
    for item in corpus_docs or []:
        index.add_document(
            doc_id=item["doc_id"],
            text=item["text"],
            title=item.get("title", item["doc_id"]),
            author=item.get("author", "Unknown"),
            year=item.get("year"),
            doi_or_url=item.get("doi_or_url", ""),
            is_self=bool(item.get("is_self", False)),
        )

    similarity_findings: List[Dict[str, Any]] = []
    if index.documents:
        for chunk in doc.chunks:
            matches = index.query_passage(chunk.text, top_k=3)
            for m in matches:
                cls = classify_overlap(chunk.text, m, profile)
                action = (
                    "No action required (legitimate academic/formula overlap)."
                    if cls in {"PROPER_QUOTATION", "COMMON_ACADEMIC_PHRASE", "TECHNICAL_DEFINITION", "FORMULA_OVERLAP"}
                    else "Review passage attribution, quotation, or paraphrasing."
                )
                sf = SimilarityFinding(
                    document_location=chunk.chunk_id,
                    original_passage=chunk.text[:250],
                    matched_passage=m["matched_passage"],
                    source_title=m["title"],
                    author=m["author"],
                    publication_year=m["year"],
                    doi_or_url=m["doi_or_url"],
                    matching_method=m["method"],
                    matching_score=m["score"],
                    classification=cls,
                    confidence="HIGH" if m["score"] >= 0.9 else ("MEDIUM" if m["score"] >= 0.6 else "LOW"),
                    recommended_review_action=action,
                )
                similarity_findings.append(sf.to_dict())

    # 2. Citation Audit
    parsed_refs = parse_references(doc.references_raw, fmt=doc.file_format)
    citation_findings = [
        verify_reference_metadata(r, allow_network=allow_network).to_dict() for r in parsed_refs
    ]
    citation_linking = link_citations_to_bibliography(doc, [r["ref_id"] for r in parsed_refs])

    # 3. AI Writing Audit (rule-based offline by default)
    ai_findings = [
        audit_paragraph(c.text, c.paragraph_index, c.chunk_id, language=language).to_dict()
        for c in doc.chunks
        if len(c.text.split()) >= 20
    ]

    # 4. Research Integrity Audit
    integrity_findings = [
        f.to_dict()
        for f in (
            check_provenance(doc)
            + audit_figures_and_tables(doc)
            + check_cross_section_consistency(doc)
        )
    ]

    result: Dict[str, Any] = {
        "document": {
            "source_path": doc.source_path,
            "file_format": doc.file_format,
            "title": doc.title,
            "chunk_count": len(doc.chunks),
            "equation_count": len(doc.equations),
            "figure_count": len(doc.figures),
            "table_count": len(doc.tables),
        },
        "domain_profile": profile.get("name", "GLOBAL"),
        "similarity_findings": similarity_findings,
        "citation_findings": citation_findings,
        "citation_linking": citation_linking,
        "ai_findings": ai_findings,
        "integrity_findings": integrity_findings,
    }

    if reports_dir:
        result["exported_reports"] = export_reports(result, reports_dir=reports_dir, mode=mode)

    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Academic Integrity & Similarity Checker")
    parser.add_argument("file", help="Path to manuscript (PDF, DOCX, TEX, MD, TXT, BIB, RIS, JSON)")
    parser.add_argument("--domain", default="global", help="Domain profile name")
    parser.add_argument("--mode", default="QUICK_CHECK", choices=["QUICK_CHECK", "DETAILED_AUDIT"])
    parser.add_argument("--reports-dir", default="reports", help="Directory to save reports")
    parser.add_argument("--allow-network", action="store_true", help="Allow DOI/title lookup via scholarly APIs")
    parser.add_argument("--language", default="en", help="Manuscript language code (e.g., en, vi)")
    args = parser.parse_args()

    out = run_audit(
        args.file,
        domain=args.domain,
        mode=args.mode,
        reports_dir=args.reports_dir,
        allow_network=args.allow_network,
        language=args.language,
    )
    print(json.dumps(out.get("exported_reports", out["document"]), indent=2, ensure_ascii=False))
    sys.exit(0)
