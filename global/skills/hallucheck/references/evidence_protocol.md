# Evidence Retrieval, Grounding & Evidence Matrix Protocol (`/hallucheck` v2.0.0)

## 1. Core Grounding Principles
- Every scientific claim extracted in the **Claim Registry** (`CLM-xxx`) must be traced to concrete evidence before any verification label (`DIRECT_SUPPORT`, `PARTIAL_SUPPORT`, etc.) is assigned.
- **Zero Fabrication Rule:** Never invent page numbers, section numbers, tables, figures, equations, or verbatim quotations that do not appear in the retrieved source text.
- **Evidence Level Disclosure:** Explicitly label retrieved evidence as one of:
  - `full_text` — retrieved from an inspected full-text PDF, DOCX, Markdown, or OA full-text source.
  - `abstract_only` — retrieved only from a verified database abstract (Crossref, OpenAlex, Semantic Scholar, PubMed).
  - `metadata_only` — only bibliographic title/authors/year/journal were reachable (paywall or no abstract).
  - `none` — no source record or local evidence could be located.

## 2. Mandatory Evidence Record Fields
Conforming to `schemas/evidence.schema.json`:
- `evidence_id` (`EVD-001`, ...), `claim_id`, `reference_id`
- `source_url`, `doi`, `source_title`, `source_author`, `source_publication_date`, `source_access_date`
- `evidence_text` (exact snippet extracted from inspected source)
- `page_or_section` (exact `Page N`, heading, or `"Abstract"`)
- `element_location` (`Table X`, `Figure X`, `Eq. (X)`, or `Prose`)
- `retrieval_method` (`LocalPDF`, `OpenAlex Abstract`, `Crossref Abstract`, `SemanticScholar Abstract`, etc.)
- `verification_status`

## 3. Evidence Matrix Structure
Every FULL and DEEP audit must produce an **Evidence Matrix** in JSON, Markdown, and HTML mapping:
1. Tabular row per `(Claim, Reference)` pair (`Claim ID | Claim | Reference | Evidence Location | Support | Status`).
2. Hierarchical traceability tree:
```text
Claim
  ├── Reference A
  │    ├── Evidence snippet
  │    ├── Source location
  │    └── Support assessment
  └── Final claim assessment
```
