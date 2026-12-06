---
name: tester-design-strategy
description: "Design risk-based test strategy, test plan, coverage targets, and requirement-to-test traceability."
---

# tester-design-strategy

- **name:** `tester-design-strategy`
- **description:** Design risk-based test strategy, test plan, coverage targets, and requirement-to-test traceability.
- **purpose:** Produce actionable Test Strategy and Test Plan artifacts.
- **activation_conditions:** Stage 06 after requirements and risk analysis.
- **prerequisites:** requirements_matrix.md, risk_register.md.
- **inputs:** requirements, risk_register, available_adapters.
- **workflow:** 1. Select test levels and adapters. 2. Define entry/exit criteria. 3. Map REQ-IDs to planned TC-IDs.
- **tools:** templates/test_strategy.md, templates/test_plan.md
- **outputs:** test_plan.md, traceability_matrix.json
- **validation_rules:** Include version-aware regression scope for PROPCON 2.5.
- **failure_handling:** Flag uncovered high-risk areas as coverage gaps.
- **limitations:** Requires accurate tool_availability check.
- **related_skills:** tester-design-case, tester-core-orchestrator

## Example Usage
- **Input:** `Run tester-design-strategy on target project PROPCON-2.5`
- **Output:** Verified artifact `test_plan.md` linked to an Execution ID and Evidence ID.
