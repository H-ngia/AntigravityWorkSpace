---
name: tester-eng-numerical
description: "Verify numerical solvers, BEMT/LLT equations, dimensional consistency, benchmark comparisons, and version-aware simulation regression."
---

# tester-eng-numerical

- **name:** `tester-eng-numerical`
- **description:** Verify numerical solvers, BEMT/LLT equations, dimensional consistency, benchmark comparisons, and version-aware simulation regression.
- **purpose:** Validate engineering calculations against golden datasets and physical laws.
- **activation_conditions:** When testing PROPCON 2.5 bemt/, airfoil/, or scientific computing code.
- **prerequisites:** Target Python solver module and Golden Dataset YAML.
- **inputs:** golden_dataset_yaml, solver_module.
- **workflow:** 1. Run solver on golden inputs. 2. Check SI units and physical bounds. 3. Compare outputs vs previous version and reference data.
- **tools:** adapters/eng_propcon_cad.py, projects/PROPCON-2.5/golden-datasets/
- **outputs:** numerical_regression_report.json
- **validation_rules:** Distinguish PROPCON computed data from experimental reference data; never invent error tolerances.
- **failure_handling:** Report exact numerical delta and responsible module on mismatch.
- **limitations:** Requires verified reference dataset.
- **related_skills:** tester-eng-cad, tester-report-final

## Example Usage
- **Input:** `Run tester-eng-numerical on target project PROPCON-2.5`
- **Output:** Verified artifact `numerical_regression_report.json` linked to an Execution ID and Evidence ID.
