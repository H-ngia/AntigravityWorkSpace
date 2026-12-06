---
name: tester-design-case
description: "Generate structured test cases, BDD scenarios, golden/boundary test data, and exploratory charters."
---

# tester-design-case

- **name:** `tester-design-case`
- **description:** Generate structured test cases, BDD scenarios, golden/boundary test data, and exploratory charters.
- **purpose:** Create concrete, reproducible test cases ready for execution.
- **activation_conditions:** Stage 07 before execution.
- **prerequisites:** test_plan.md, golden datasets (if PROPCON).
- **inputs:** test_plan, golden_dataset_path.
- **workflow:** 1. Write positive, negative, and boundary cases. 2. Bind expected outputs from verified references. 3. Prepare test data.
- **tools:** templates/test_case.md, templates/test_data.md
- **outputs:** test_cases.md, test_data_manifest.yaml
- **validation_rules:** Never fabricate expected numerical values.
- **failure_handling:** Mark cases missing expected baseline as NOT TESTED / BLOCKED.
- **limitations:** Cannot claim execution status.
- **related_skills:** tester-design-strategy, tester-eng-numerical

## Example Usage
- **Input:** `Run tester-design-case on target project PROPCON-2.5`
- **Output:** Verified artifact `test_cases.md` linked to an Execution ID and Evidence ID.
