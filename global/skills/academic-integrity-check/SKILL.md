---
name: academic-integrity-check
description: >-
  Global Academic Integrity & Similarity Checker (/integrity-check, /similarity-audit,
  /citation-audit, /ai-writing-audit, /integrity-quick, /integrity-deep, /integrity-compare,
  /integrity-report). Audits manuscripts (PDF, DOCX, LaTeX, Markdown, TXT, BibTeX, RIS, CSL-JSON)
  for similarity, citation validity, AI writing review signals, and research integrity across all
  academic fields using a modular, privacy-first Python engine.
---

# `academic-integrity-check` — Global Academic Integrity & Similarity Checker

## 1. Purpose & Scope
- **Scope:** GLOBAL — all academic disciplines (`global`, `engineering`, `natural_science`, `computer_science`, `biomedical`, `social_science`, `humanities`).
- **Role:** Independent pre-submission review assistant. It **does NOT** replace Turnitin, iThenticate, Crossref Similarity Check, or human academic judgment.

## 2. Trigger Conditions & Command Aliases
Activate when the user asks to check a manuscript/paper/thesis or invokes:
- `/integrity-check`, `/similarity-audit`, `/citation-audit`, `/ai-writing-audit`
- `/integrity-quick` (Quick Check), `/integrity-deep` (Detailed Audit)
- `/integrity-compare` (Cross-version comparison), `/integrity-report`

## 3. Execution Workflow
1. **Identify Input & Format:** Locate manuscript (`.pdf`, `.docx`, `.tex`, `.md`, `.txt`, `.bib`, `.ris`, `.json`).
2. **Select Domain Profile:** Detect discipline or default to `GLOBAL` (`profiles/global.yaml`).
3. **Select Mode:** `QUICK_CHECK` (summary) or `DETAILED_AUDIT` (passage-by-passage).
4. **Privacy & Consent Gate:** Local-first by default (`allow_network=False`). Only pass `--allow-network` after explaining to the user that only DOIs/titles (never the full manuscript) will be queried against Crossref/OpenAlex.
5. **Run CLI Orchestrator:**
   ```powershell
   $env:PYTHONPATH = "C:\Users\PC\.gemini\config\skills\academic-integrity-check\src"
   python -m academic_integrity.orchestrator "<manuscript_path>" --domain <domain> --mode <QUICK_CHECK|DETAILED_AUDIT> --reports-dir "<reports_dir>"
   ```
6. **Return Findings & Report Paths:** Present evidence-based findings and links to generated `.md`, `.html`, and `.json` reports.

## 4. Guardrails & Limitations
- Never conclude plagiarism or AI authorship from a single score.
- Never rewrite manuscripts or build AI humanizer features.
- Mark uncalibrated languages as `NOT VALIDATED`.
- Separate `API_ERROR` from `UNVERIFIED` citations.
