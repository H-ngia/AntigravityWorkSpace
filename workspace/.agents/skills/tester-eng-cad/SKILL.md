---
name: tester-eng-cad
description: "Validate 3D CAD geometry and topology: volume, surface area, bounding box, solid count, watertightness, and PROPCON STEP/IGES exports."
---

# tester-eng-cad

- **name:** `tester-eng-cad`
- **description:** Validate 3D CAD geometry and topology: volume, surface area, bounding box, solid count, watertightness, and PROPCON STEP/IGES exports.
- **purpose:** Quantitatively verify CAD models instead of relying solely on visual renders.
- **activation_conditions:** When testing PROPCON 2.5 cad/, geometry/, FreeCAD, AutoCAD, or STEP files.
- **prerequisites:** STEP/IGES file and Python OCP/CadQuery or FreeCADCmd.
- **inputs:** step_file_path, expected_solid_count, expected_bbox.
- **workflow:** 1. Load B-Rep via Python adapter. 2. Measure solid count, watertightness, volume, area, bbox. 3. Compare against Golden Dataset.
- **tools:** adapters/eng_propcon_cad.py
- **outputs:** cad_validation_metrics.json
- **validation_rules:** Use freecad-validator integrity gate concepts; never invent geometric tolerances.
- **failure_handling:** Flag open shells, multi-body failures (solid_count != 1), or zero volume as FAIL.
- **limitations:** Proprietary .dwg/.scdocx requires native AutoCAD/SpaceClaim bridge.
- **related_skills:** tester-eng-cfd, tester-eng-numerical

## Example Usage
- **Input:** `Run tester-eng-cad on target project PROPCON-2.5`
- **Output:** Verified artifact `cad_validation_metrics.json` linked to an Execution ID and Evidence ID.
