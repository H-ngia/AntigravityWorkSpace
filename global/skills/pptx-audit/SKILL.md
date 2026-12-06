---
name: pptx-audit
description: >-
  HPDS Design Auditor & Strict Native Editability Validator (/pptx-audit). Inspects generated PPTX
  OpenXML structure to reject flattened slides and audit design diversity, typography, and consistency.
---

# `/pptx-audit` — Design & Native Editability Auditor

- **Validators:**
  - OpenXML Native Editability: `python "C:\Users\PC\.gemini\config\skills\pptx-hpds\validators\editability_validator.py" <deck.pptx>`
  - Visual Slide Renderer (PowerPoint Desktop COM, default `1920x1080`): `python "C:\Users\PC\.gemini\config\skills\pptx-hpds\validators\visual_renderer.py" <deck.pptx> --out <dir>`
  - Design Spec Governance: `pptx-hpds/validators/design_validator.py`
- **Hard Checks:**
  - Verifies editable text runs > 0 on every slide, presence of grouped decorative vector textures, absence of full-bleed single-image slide flattening, and compliance with the approved `hpds_spec.yaml`.
  - For `--native-charts-and-tables` builds, confirms `<c:chart>` + `ppt/embeddings/*.xlsx` and `<a:tbl>` exist inside the `.pptx` archive.
  - Exports per-slide PNGs (`1920x1080`) + `contact_sheet.png` via isolated `PowerPoint.Application` COM (`WithWindow=False` + strict `Quit()` cleanup), verifies non-blank pixel ratios, and visually inspects `contact_sheet.png`.
