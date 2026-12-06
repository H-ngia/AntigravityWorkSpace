# Architecture (`academic-integrity-check`)

- `src/academic_integrity/orchestrator.py`: Coordinates ingestion, domain profile loading, 4 audit engines, and report generation.
- `src/academic_integrity/ingestion.py`: Extracts text, pages, sections, equations, citations, figures, and tables from PDF, DOCX, LaTeX, Markdown, TXT, BibTeX, RIS, and CSL-JSON.
- `src/academic_integrity/similarity/`: `exact_match.py`, `ngram.py`, `winnowing.py`, `fuzzy_match.py`, `semantic_match.py`, `corpus_index.py`, `overlap_classifier.py`.
- `src/academic_integrity/citation/`: `reference_parser.py`, `doi_resolver.py`, `metadata_checker.py`, `retraction_checker.py`, `citation_linker.py`, `claim_verifier.py`.
- `src/academic_integrity/ai_audit/`: `stylometry.py`, `pattern_analysis.py`, `detector_adapter.py`, `calibration.py`.
- `src/academic_integrity/integrity/`: `provenance.py`, `figure_audit.py`, `consistency.py`, `version_compare.py`.
- `src/academic_integrity/reporting.py`: Exports `QUICK_CHECK` and `DETAILED_AUDIT` in Markdown, JSON (`schema_version: 1.0.0`), and HTML.
