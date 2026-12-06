---
name: tester-eng-cfd
description: "Validate CFD/CAE/FEA simulations and meshes: skewness, orthogonal quality, aspect ratio, element count, y+, residuals, and mass conservation."
---

# tester-eng-cfd

- **name:** `tester-eng-cfd`
- **description:** Validate CFD/CAE/FEA simulations and meshes: skewness, orthogonal quality, aspect ratio, element count, y+, residuals, and mass conservation.
- **purpose:** Quantitatively audit mesh quality and solver convergence.
- **activation_conditions:** When testing PROPCON 2.5 mesh/, ANSYS Fluent, or CFD/FEA simulation outputs.
- **prerequisites:** Mesh/journal/transcript files or fluent.exe.
- **inputs:** mesh_metrics, fluent_transcript, target_y_plus.
- **workflow:** 1. Check mesh quality metrics against limits. 2. Parse solver residuals and force convergence. 3. Verify boundary conditions.
- **tools:** adapters/eng_cfd_fluent.py
- **outputs:** cfd_validation_report.json
- **validation_rules:** Respect L4 confirmation before launching heavy solver runs.
- **failure_handling:** Mark FAIL if residuals diverge or skewness exceeds standard limit.
- **limitations:** Full 3D solver execution depends on ANSYS license and compute resources.
- **related_skills:** tester-eng-cad, tester-eng-numerical

## Example Usage
- **Input:** `Run tester-eng-cfd on target project PROPCON-2.5`
- **Output:** Verified artifact `cfd_validation_report.json` linked to an Execution ID and Evidence ID.
