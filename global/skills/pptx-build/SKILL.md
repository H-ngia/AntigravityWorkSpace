---
name: pptx-build
description: >-
  HPDS Native Editable PPTX Producer & PPT Master Adapter (/pptx-build). Exports design_spec.md,
  semantic SVGs, and compiles 100% native editable PPTX presentations via PPT Master and python-pptx.
---

# `/pptx-build` — Native Editable PPTX Builder

- **Prerequisites:** Phase F Final Design Approval (`hpds_spec.yaml` with `phase_a_to_f_approved: true`).
- **Adapter:** `pptx-hpds/modules/ppt_master_adapter.py` + `ppt-master/scripts/svg_to_pptx.py`.
- **Two Native Compilation Paths:**
  1. **PPT Master SVG-first Native Pipeline (`compile_via_ppt_master(..., native_charts_and_tables=True)`):**
     - Exports `design_spec.md` (with `- **Native-ready**: <object-key>=yes`) and `spec_lock.md`.
     - Emits SVG-first `<g id="<key>" data-pptx-replace-with="chart|table">` groups with `<metadata type="application/json">` (`ppt-master.semantic-table.v2` for tables) and synchronized fallback geometry.
     - Runs `stamp_native_fallbacks.py <svg_output> --write` -> `svg_quality_checker.py --canonical-authoring --stage final --json` -> `svg_to_pptx.py --native-charts-and-tables`.
  2. **Direct `python-pptx` Builder (`build_native_editable_pptx()`):**
     - Generates native `<c:chart>`, `<a:tbl>`, `<p:grpSp>` textures, diagrams, and independent raster assets directly.
- **Strict Native Editability Contract:**
  - All text must be native `<a:t>` runs inside `<p:sp>`.
  - All decorative textures must be `<p:grpSp>` grouped native vector shapes.
  - All charts must be editable native Excel-backed `<c:chart>` objects (`ppt/embeddings/*.xlsx`) and tables must be `<a:tbl>` where structured data is provided.
  - Never export slides as single flattened full-page images.
