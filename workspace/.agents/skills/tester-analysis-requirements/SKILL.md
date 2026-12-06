---
name: tester-analysis-requirements
description: "Analyze software requirements, specifications, and acceptance criteria to build testable requirement matrices."
---

# tester-analysis-requirements

- **name:** `tester-analysis-requirements`
- **description:** Analyze software requirements, specifications, and acceptance criteria to build testable requirement matrices.
- **purpose:** Transform raw user requirements or specs into verifiable Requirement IDs.
- **activation_conditions:** Stage 04 of Hybrid Testing Workflow or when analyzing spec.md / SRS.
- **prerequisites:** Target specification, README, or user prompt.
- **inputs:** spec_files, target_domain.
- **workflow:** 1. Extract functional and non-functional requirements. 2. Assign REQ-xxx IDs. 3. Define acceptance thresholds from specs (never invent tolerances).
- **tools:** read_file, search_web
- **outputs:** requirements_matrix.md
- **validation_rules:** Distinguish verified specs from assumptions. Flag missing tolerances.
- **failure_handling:** Mark ambiguous requirements as CLARIFICATION_NEEDED.
- **limitations:** Read-only analysis (L0); does not execute tests.
- **related_skills:** tester-analysis-source, tester-design-strategy

## Example Usage
- **Input:** `Run tester-analysis-requirements on target project PROPCON-2.5`
- **Output:** Verified artifact `requirements_matrix.md` linked to an Execution ID and Evidence ID.
