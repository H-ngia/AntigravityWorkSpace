---
name: pptx-hpds
description: >-
  Global Hybrid Presentation Design System (HPDS) Mother Skill integrated with Hugo He's PPT Master.
  Orchestrates Design Analysis, Style Intelligence (Auto/Suggest), Visual Library, Layout Intelligence,
  Domain Packs (Marine/PROPCON CFD, Aerospace, Academic, Business), Mandatory 6-Phase Design Alignment,
  and Strict Native Editable PPTX generation & validation. Invoke via /pptx-hpds or when creating presentations.
---

# `/pptx-hpds` — Hybrid Presentation Design System (Mother Skill)

## Core Principle
- **PPT Master** (`C:\Users\PC\.gemini\config\skills\ppt-master`) determines **how** to compile PowerPoint.
- **HPDS** (`C:\Users\PC\.gemini\config\skills\pptx-hpds`) determines **how** PowerPoint should look.
- **The User** determines **which** design direction is approved via Mandatory Design Alignment.

## Mandatory Execution Pipeline
1. **Verify PPT Master Integrity:** Run `python "C:\Users\PC\.gemini\config\skills\ppt-master\scripts\attribution_guard.py"`. Never edit files inside `ppt-master/`.
2. **Analyze Request (`modules/design_analyzer.py`):** Classify presentation type, audience, domain, and technical complexity.
3. **⛔ BLOCKING — Mandatory Design Alignment (`/pptx-align`):**
   - Execute Phases A through F (`references/design-alignment.md`).
   - Support **Auto Mode** (propose optimal style + rationale for confirmation) or **Suggest Mode** (3 genuinely distinct design directions).
   - **MUST ask user for Consistency Mode** (`Strict`, `Adaptive`, `Creative`, `Custom`).
   - Wait for Phase F Final Design Approval before generating slides.
4. **Produce Native Editable PPTX (`/pptx-build`):**
   - Export `design_spec.md`, `hpds_spec.yaml`, `svg_output/*.svg`, and compile editable `.pptx` via `modules/ppt_master_adapter.py` and `ppt-master/scripts/svg_to_pptx.py`.
   - Enforce grouped native vector decorative textures, native text, native charts, native tables, and independent image assets.
5. **Audit & Verify Editability (`/pptx-audit`):**
   - Run `validators/design_validator.py` and `validators/editability_validator.py`. Reject any flattened slide.
