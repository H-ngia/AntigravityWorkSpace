---
name: tester-core-orchestrator
description: "Route testing requests, initialize project profiles (PROPCON 2.5 priority), manage 14-stage workflow checkpoints, collect evidence, and enforce L0-L4 permissions & Quality Gates."
---

# tester-core-orchestrator

- **name:** `tester-core-orchestrator`
- **description:** Route testing requests, initialize project profiles (PROPCON 2.5 priority), manage 14-stage workflow checkpoints, collect evidence, and enforce L0-L4 permissions & Quality Gates.
- **purpose:** Act as the Layer 0 central control plane for AI-Tester-Workbench.
- **activation_conditions:** Triggered when user asks to test/check PROPCON, website, desktop app, API, CAD, or CFD.
- **prerequisites:** AI-Tester-Workbench core modules and project profile directory.
- **inputs:** user_query, target_project_path, optional start_stage.
- **workflow:** 1. Route via core/router.py. 2. Load/init project profile. 3. Check L0-L4 permissions. 4. Execute stages 01-14 with checkpointing. 5. Enforce PASS/FAIL/BLOCKED/NOT TESTED/INCONCLUSIVE.
- **tools:** core/router.py, core/orchestrator.py, core/permissions.py, core/quality_gates.py
- **outputs:** workflow_checkpoint.json, traceability_matrix.json, quality_audit.md
- **validation_rules:** Never mark PASS without execution evidence_id. Never modify target source code at L0-L2.
- **failure_handling:** Halt at BLOCKED/INCONCLUSIVE and request missing user input or L3/L4 confirmation.
- **limitations:** Cannot execute L3/L4 destructive actions without explicit user approval.
- **related_skills:** tester-analysis-requirements, tester-report-final

## Example Usage
- **Input:** `Run tester-core-orchestrator on target project PROPCON-2.5`
- **Output:** Verified artifact `workflow_checkpoint.json` linked to an Execution ID and Evidence ID.
