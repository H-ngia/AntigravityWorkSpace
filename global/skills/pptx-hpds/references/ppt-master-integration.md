# PPT Master Integration Contract
- Upstream PPT Master lives untouched at `C:\Users\PC\.gemini\config\skills\ppt-master`.
- HPDS writes `design_spec.md`, `hpds_spec.yaml`, and semantic `svg_output/*.svg` via `modules/ppt_master_adapter.py`.
- Both PPT Master's `scripts/svg_to_pptx.py` and HPDS's `build_native_editable_pptx()` produce 100% native editable `.pptx` files.
