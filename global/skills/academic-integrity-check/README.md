# Academic Integrity & Similarity Checker (`academic-integrity-check`)

Global, modular, privacy-first Python system and Gravity Agent Skill for pre-submission academic integrity review.

## Features
- **Document Ingestion:** PDF (PyMuPDF + optional OCR hook), DOCX, LaTeX, Markdown, TXT, BibTeX, RIS, CSL-JSON.
- **Similarity Engine:** Exact match, N-gram, Winnowing fingerprints, Fuzzy match, Local TF-IDF cosine semantic similarity, and 8-class overlap classification.
- **Citation Engine:** BibTeX/RIS/CSL-JSON parser, Crossref DOI resolver, retraction check, in-text vs bibliography linking, claim-source overlap check.
- **AI Writing Audit:** Rule-based stylometry + pattern repetition + optional detector adapter with provenance & `NOT VALIDATED` language guard.
- **Research Integrity:** Novelty-claim provenance, figure/table mention audit, cross-section consistency, version comparison.
- **Reporting:** `QUICK_CHECK` and `DETAILED_AUDIT` exported to Markdown, JSON (`schema_version: 1.0.0`), and HTML.

## Quick Run
```powershell
$env:PYTHONPATH = "C:\Users\PC\.gemini\config\skills\academic-integrity-check\src"
python -m academic_integrity.orchestrator path/to/paper.pdf --domain engineering --mode DETAILED_AUDIT --reports-dir ./reports
```
