# Repository Audit & License Compliance (`ACADEMIC INTEGRITY & SIMILARITY CHECKER`)

**Audit Date:** 2026-12-01  
**Target Scope:** Global Antigravity Skill (`academic-integrity-check`) — Core Python implementation.

## 1. Candidate Repository Evaluation Matrix

| Repository | License | Features | Dependencies | Decision | Reason |
|---|---|---|---|---|---|
| [sunilgentyala/academicguard](https://github.com/sunilgentyala/academicguard) | `MIT` | AI detection, plagiarism, grammar, IEEE/Elsevier/ACM/IET/BCS style checking | Python | **ADAPT** | MIT license, active (`2026-09-25`), Python-based; useful style & integrity patterns to adapt cleanly into modular engine. |
| [sunilgentyala/aegis-integrity](https://github.com/sunilgentyala/aegis-integrity) | `AGPL-3.0` | Local-first integrity checker & MCP server, citation hallucination, AI/plagiarism signals | Python | **REFERENCE** | **AGPL-3.0** copyleft license is incompatible with permissive custom integration without relicensing; used strictly as architectural reference. |
| [iuri/plagiarileaks](https://github.com/iuri/plagiarileaks) | `GPL-3.0` | AI content evaluator vs published articles | Python | **REJECT** | **GPL-3.0** copyleft incompatibility, 0 stars, limited test/maintenance signals. |
| [tobiasosDev/citecheck](https://github.com/tobiasosDev/citecheck) | `MIT` | `.bib`/`.ris`/`CSL-JSON` existence & retraction check via Crossref, OpenAlex, DOAJ | TypeScript / Node | **REFERENCE** | MIT license, clean retraction & DOAJ verification logic; written in TypeScript so logic is referenced for our Python `citation/` engine. |
| [tvquynh/citation-verifier](https://github.com/tvquynh/citation-verifier) | `MIT` | Dependency-free BibTeX verifier against Crossref, OpenAlex, arXiv, Semantic Scholar | Python (stdlib) | **ADOPT** | MIT license, zero external dependencies, pure Python, directly aligns with our `citation/` engine goals. |
| [kazilab/xRef](https://github.com/kazilab/xRef) | `MIT` | Single-HTML metadata checker for DOI, PubMed, Crossref, OpenAlex, Semantic Scholar, Europe PMC | HTML / JS | **REFERENCE** | MIT license; useful multi-API query normalization reference for PubMed & Europe PMC endpoints. |
| [lucadagati/ai-text-detector](https://github.com/lucadagati/ai-text-detector) | `MIT` | Ensemble of domain-tuned DeBERTa models, sentence highlighting, RAID benchmark | Python, PyTorch, Transformers | **ADAPT (Optional Adapter)** | MIT license, strong academic benchmark; heavy model weights (~GBs), so integrated strictly as an optional `detector_adapter.py` backend without mandatory weight downloads. |
| [Yash-Kavaiya/research-scholar-agent-skills](https://github.com/Yash-Kavaiya/research-scholar-agent-skills) | `NONE` | Research scholar agent skills | Python | **REJECT** | No explicit open-source license (`NONE`); cannot legally copy or adapt code. |
| [scdenney/open-science-skills](https://github.com/scdenney/open-science-skills) | `NOASSERTION` | Experimental design, computational text analysis, manuscript QA, transparent reporting | Markdown | **REFERENCE** | Useful workflow & QA checklist reference for research integrity & skill structure. |
| [HyPlag (Uni Göttingen)](https://gipplab.uni-goettingen.de/projects/hyplag/) | Academic Research | Hybrid similarity: lexical + citation-based + math/figure similarity | N/A (Method) | **REFERENCE** | Core architectural inspiration for multi-signal similarity + formula/citation-aware overlap classification. |

## 2. License Compliance Summary

- **No AGPL-3.0 (`aegis-integrity`) or GPL-3.0 (`plagiarileaks`) code is copied** into this repository.
- **No unlicensed code (`research-scholar-agent-skills`) is copied.**
- **Heavy ML model weights (`ai-text-detector` DeBERTa) are NOT bundled or auto-downloaded**; they are supported only via an opt-in adapter interface.
- All custom modules in `academic-integrity-check` are clean-room Python implementations under `MIT`.
