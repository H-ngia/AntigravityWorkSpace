---
name: tester-report-bug-analysis
description: "Reproduce failures, isolate root-cause modules, cluster duplicate bugs, propose fixes (without unauthorized edits), and verify fixes."
---

# tester-report-bug-analysis

- **name:** `tester-report-bug-analysis`
- **description:** Reproduce failures, isolate root-cause modules, cluster duplicate bugs, propose fixes (without unauthorized edits), and verify fixes.
- **purpose:** Structured defect lifecycle management from reproduction to fix verification.
- **activation_conditions:** Stage 10-11 when any test case fails.
- **prerequisites:** Failure log, input conditions, and traceback.
- **inputs:** failed_execution_record.
- **workflow:** 1. Reproduce failure reliably. 2. Identify responsible module. 3. Document root cause & propose fix. 4. Wait for approval (L3) before re-verifying.
- **tools:** templates/bug_report.md, templates/defect_analysis.md
- **outputs:** bug_reports.md, fix_verification.md
- **validation_rules:** Follow Source Code Integrity: never silently patch target app during testing.
- **failure_handling:** Mark as INCONCLUSIVE if bug cannot be reproduced deterministically.
- **limitations:** Cannot apply source fixes without user authorization.
- **related_skills:** tester-core-orchestrator, tester-report-final

## Example Usage
- **Input:** `Run tester-report-bug-analysis on target project PROPCON-2.5`
- **Output:** Verified artifact `bug_reports.md` linked to an Execution ID and Evidence ID.
