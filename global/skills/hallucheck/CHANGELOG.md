# Changelog — `/hallucheck`

## [2.0.0] - 2026-11-15
### Added
- Configurable YAML architecture (`config/default.yaml`, `config/verification_sources.yaml`) defining Tier A, Tier B, and Tier C verification sources including PubMed E-utilities alongside Crossref, DOI Handle, OpenAlex, Semantic Scholar, and local corpus retrieval.
- Modular verification pipeline scripts while keeping 100% backward compatibility with v1.0.0:
  - `document_parser.py` (structured sections, numbered paragraphs, tables, figures, equations across PDF/DOCX/MD/TeX/BIB/TXT)
  - `claim_extractor.py` (13 PART III claim types with paragraph/section coordinates)
  - `reference_parser.py` (Unicode normalization, journal abbreviation normalization, author name ordering, DOI normalization, volume/issue/pages/publisher extraction)
  - `evidence_retriever.py` (claim-level evidence extraction with explicit `full_text` vs `abstract_only` tracking and zero quote/location fabrication)
  - `citation_context.py` (8-status support classification + 10 citation misuse detectors)
  - `evidence_matcher.py` (mandatory Evidence Matrix generator in Markdown, JSON, and HTML)
  - `contradiction_detector.py` (7-class contradiction engine with operating-condition context filtering)
  - `numerical_audit.py` (independent recomputation of $J, K_T, K_Q, \eta_0$, relative error, percentages, unit conversions)
  - `equation_audit.py` (4-axis equation integrity + 13-point CFD & Engineering Research Integrity Audit)
  - `audit_database.py` (SQLite + append-only JSONL audit database with version comparison via `compare_audits`)
  - `orchestrator.py` (unified `QUICK`, `FULL`, and `DEEP` modes + Hallucination Taxonomy A–G + Sections A–I)
- Formal JSON Schemas (`claim.schema.json`, `evidence.schema.json`, `reference.schema.json`, updated `audit_report.schema.json`) and templates (`evidence_matrix.md`, `audit_report.md`, `audit_report.html`).
- Ground-truth benchmark dataset and 6-metric evaluation in `tests/fixtures/` and `tests/test_*.py`.

## [1.0.0] - 2026-11-15
### Added
- Initial STEP 0 -> STEP 9 pipeline (`claim_registry.py`, `citation_parser.py`, `doi_checker.py`, `metadata_matcher.py`, `reference_verifier.py`, `hallucination_detector.py`, `report_generator.py`, `schema_validator.py`, `hallucheck_cli.py`).
- Live DOI Handle, Crossref, OpenAlex, and Semantic Scholar checks, 27 unit tests, and global installation.
